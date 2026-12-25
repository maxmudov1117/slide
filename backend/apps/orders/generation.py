"""From an approved outline to a stored file. Every step can run again without doubling the result."""

import logging
from datetime import timedelta
from decimal import Decimal
from pathlib import Path

from django.conf import settings
from django.core.files.storage import default_storage
from django.db import transaction
from django.db.models import Max, Sum
from django.utils import timezone

from apps.accounts.models import SiteSettings
from apps.decks.ai import AiError, Brief, get_provider, make_outline, make_slides, shortener
from apps.decks.ai.base import Outline as Plan
from apps.decks.ai.base import Usage, balance_layouts
from apps.decks.renderer.checks import inspect
from apps.decks.renderer.convert import ConvertError, to_pdf
from apps.decks.renderer.pptx import Overflow
from apps.decks.renderer.preview import pictures
from apps.decks.schema import Deck
from apps.decks.services import render_deck
from apps.works import ai as work_ai
from apps.works import render as work_render
from apps.works import services as works
from apps.works.materials import Unreadable, extract, together

from . import services, subscriptions
from .models import AiCall, GeneratedFile, GenerationJob, Material, Order, Revision, Status
from .storage import put, save_preview, save_result
from .transitions import SYSTEM, lock, move

log = logging.getLogger(__name__)
ATTEMPTS = 3
DELAYS = (30, 120)
JOB_LIMIT = timedelta(minutes=6)  # a job older than this has lost its worker
WORK_LIMIT = timedelta(minutes=17)
FINAL = {"ai_invalid", "ai_refused", "layout"}  # trying again would give the same answer
J = GenerationJob.State


def recorder(order: Order, task: str, job: GenerationJob | None = None):
    def record(u: Usage) -> None:
        a, b = settings.AI_PRICES.get(u.model, (5.0, 25.0))
        cost = Decimal(str((u.input_tokens * a + u.output_tokens * b) / 1e6)).quantize(Decimal("0.000001"))
        AiCall.objects.create(order=order, task=task, model=u.model, tokens_in=u.input_tokens, tokens_out=u.output_tokens, cost=cost)
        if job:
            job.tokens_in, job.tokens_out, job.cost = job.tokens_in + u.input_tokens, job.tokens_out + u.output_tokens, job.cost + cost
            job.save(update_fields=["tokens_in", "tokens_out", "cost"])
    return record


def job_limit(order: Order) -> timedelta:
    return WORK_LIMIT if order.is_work else JOB_LIMIT


def _used_by_classmates(order: Order) -> tuple[str, ...]:
    """Titles and captions of other works on the same topic in the same group, so that two students do not hand in twins."""
    title, out = order.work["title"], []
    twins = Order.objects.filter(product=order.product, topic__iexact=order.topic, work__title__university__iexact=title["university"], work__title__group__iexact=title["group"]).exclude(pk=order.pk)
    for o in twins.exclude(user=order.user).select_related("outline")[:3]:
        out += [x["title"] for x in o.outline.items if x["layout"] == "section"]
        job = o.jobs.filter(status=J.DONE, deck__isnull=False).last()
        out += [b["caption"] for k, part in (job.deck if job else {}).items() if k[0] == "s" and k[1:].isdigit() for b in part["blocks"] if "caption" in b]
    return tuple(out[:40])


def work_brief(order: Order) -> work_ai.WorkBrief:
    """The student's field is sent, their name, university and group are not."""
    w = order.work
    return work_ai.WorkBrief(order.subject, order.topic, order.slides_count, order.language, w["kind"], w["direction"], order.extra, w["glossary"], w["appendix"] or "", w.get("sources", ""),
                             together([m.text for m in order.materials.filter(status="ready")]), _used_by_classmates(order))


def brief(order: Order) -> Brief:
    """What the AI may see: no name, university or Telegram data (TZ 12)."""
    return Brief(subject=order.subject, topic=order.topic, slides=order.slides_count, language=order.language, extra=order.extra)


def build_outline(order_id: int, request_id: str) -> None:
    order = Order.objects.select_related("outline").filter(pk=order_id).first()
    if not order or str(order.outline.request_id) != request_id:
        return
    try:
        if order.is_work:
            b = work_brief(order)
            rows = works.plan_items(b, work_ai.make_plan(get_provider(), b, recorder(order, "outline")))
        else:
            rows = [x.model_dump() for x in make_outline(get_provider(), brief(order), recorder(order, "outline")).items]
    except AiError as e:
        log.warning("outline for order %s: %s", order_id, e.kind)
        services.outline_arrived(order_id, request_id, None, refused=e.kind == "refused")
        return
    services.outline_arrived(order_id, request_id, [{"id": f"{request_id[:8]}-{i}", **x} for i, x in enumerate(rows)])


def look_for_sources(order_id: int, request_id: str) -> None:
    order = Order.objects.select_related("outline").filter(pk=order_id).first()
    if not order or str(order.outline.request_id) != request_id or order.outline.sources_state != "pending":
        return
    b = work_brief(order)
    try:
        items = works.find_sources(get_provider(), b, works.sections_of(order.outline.items), recorder(order, "sources")).model_dump()["items"]
    except AiError as e:  # the plan is still good; the search is repeated when the work is written
        log.warning("sources for order %s: %s", order_id, e.kind)
        items = []
    services.sources_found(order_id, request_id, items)


def read_material(pk: int) -> None:
    m = Material.objects.filter(pk=pk, status="pending").first()
    if not m:
        return
    try:
        with default_storage.open(m.key) as f:
            text, state = extract(f.read()), "ready"
    except (Unreadable, OSError):
        text, state = "", "failed"
    default_storage.delete(m.key)
    Material.objects.filter(pk=pk).update(text=text, status=state, key="")


@transaction.atomic
def claim(order_id: int) -> GenerationJob | None:
    """Start an attempt, or return None when another worker has it or nothing is left to do."""
    order = lock(pk=order_id)
    if order.status == Status.QUEUED:
        move(order, Status.GENERATING, SYSTEM)
    elif order.status != Status.GENERATING:
        return None
    now = timezone.now()
    active = order.jobs.filter(run=order.run, status__in=[J.RUNNING, J.CONVERTING]).first()
    if active:
        if now - active.started_at < job_limit(order):
            return None
        close(active, "worker_lost")
    if order.jobs.filter(run=order.run).count() >= ATTEMPTS:
        fail(order)
        return None
    last = order.jobs.aggregate(m=Max("attempt"))["m"] or 0
    earlier = order.jobs.filter(run=order.run, deck__isnull=False).order_by("-attempt").first()
    deck, revision = earlier.deck if earlier else None, order.revisions.filter(run=order.run).first()
    if deck is None and revision:
        deck = {k: v for k, v in _last_deck(order).items() if k not in {f"s{i}" for i in revision.sections}}
    if deck is None and order.log.filter(to_status=Status.QUEUED).order_by("-pk").values_list("reason", flat=True).first() == services.SAME_DECK:
        deck = _last_deck(order)  # the customer pays for the slides they have seen
    return GenerationJob.objects.create(order=order, attempt=last + 1, run=order.run, started_at=now, deck=deck)


def _last_deck(order: Order) -> dict:
    """The parts of the file the customer has now."""
    return order.jobs.filter(status=J.DONE, deck__isnull=False).order_by("-attempt").first().deck


def close(job: GenerationJob, error: str = "") -> None:
    job.status, job.error_code, job.finished_at = J.FAILED if error else J.DONE, error[:40], timezone.now()
    job.save(update_fields=["status", "error_code", "finished_at"])


def fail(order: Order) -> None:
    from .tasks import notify_operators

    revision = order.revisions.filter(run=order.run).first()
    if revision:  # the customer keeps the file they had, and the free sections come back
        Revision.objects.filter(pk=revision.pk).update(status="failed")
        move(order, Status.DONE, SYSTEM, "qayta yozib bo'lmadi, oldingi fayl qoldi")
        services._tell(order, "rewrite_failed")
        return
    move(order, Status.FAILED, SYSTEM, order.jobs.order_by("-attempt").values_list("error_code", flat=True).first() or "")
    services._tell(order, "failed" if order.price else "plan_failed" if order.subscription_id else "free_failed")
    if not order.price:  # operators have no card of this order yet
        pk = order.pk
        transaction.on_commit(lambda: notify_operators.delay(pk), robust=True)
    services.event("deck_failed", order)


def attempt_failed(job_id: int, error: str) -> int | None:
    """Close the attempt. Returns the delay before the next one, or None when the order has failed for good."""
    with transaction.atomic():
        job = GenerationJob.objects.get(pk=job_id)
        order = lock(pk=job.order_id)
        job.refresh_from_db()
        if job.status not in (J.RUNNING, J.CONVERTING) or order.status != Status.GENERATING:
            return None
        close(job, error)
        used = order.jobs.filter(run=order.run).count()
        if error in FINAL or used >= ATTEMPTS:
            fail(order)
            return None
        return DELAYS[used - 1]


def make_pptx(job: GenerationJob) -> None:
    """AI text and PPTX. Raises AiError, Overflow or anything unexpected; the task decides what to do."""
    order = Order.objects.select_related("user__profile", "theme", "outline").get(pk=job.order_id)
    record, b = recorder(order, "content", job), brief(order)
    ai = get_provider() if job.deck is None else None
    if job.deck is None:
        items = [{k: x[k] for k in ("title", "body", "layout")} for x in order.outline.items]
        deck = make_slides(ai, b, Plan.model_validate({"items": balance_layouts(items)}), record)
        job.deck = deck.model_dump()
        job.save(update_fields=["deck"])
    profile = getattr(order.user, "profile", None)
    deck = Deck.model_validate({**job.deck, "author": " · ".join(x for x in (profile.full_name, profile.group) if x)[:80] if profile else "",
                                "organization": profile.university if profile else ""})
    shorten = shortener(ai or get_provider(), b, record)
    result = render_deck(services.catalog.package(order.theme, order.theme_version), deck, Path("/nonexistent"), pdf=False, shorten=shorten, watermark="" if order.subscription_id else "Yopdim")
    job.pptx_key = put(f"jobs/{job.pk}.pptx", result.pptx)
    job.status = J.CONVERTING
    job.save(update_fields=["pptx_key", "status"])


def make_work(job: GenerationJob) -> None:
    """Coursework text and .docx; finished parts are kept in job.deck for the next attempt."""
    order = Order.objects.select_related("outline").get(pk=job.order_id)
    record, b = recorder(order, "content", job), work_brief(order)

    def save(done: dict) -> None:
        job.deck = done
        job.save(update_fields=["deck"])

    items, done = order.outline.items, dict(job.deck or {})
    chosen = [x for x in order.outline.sources if not x.get("off")]
    if "sources" not in done and chosen:
        done["sources"] = {"items": chosen}
    revision, remarks = order.revisions.filter(run=order.run).first(), {}
    if revision:
        old = _last_deck(order)
        remarks = {i: {"comment": revision.comment, "was": " ".join(x["text"] for x in old[f"s{i}"]["blocks"] if x["type"] == "p")[:6000]} for i in revision.sections}
    works.write(get_provider(), b, items, done, save, record, remarks)
    result = works.build(get_provider, b, items, done, order.work["title"], save, record, revision.sections if revision else None)
    job.pptx_key = put(f"jobs/{job.pk}.docx", result.docx)
    job.status = J.CONVERTING
    job.save(update_fields=["pptx_key", "status"])


def _needs_review() -> bool:
    """The first courseworks are looked through by an operator (docs/TZ-KURS-ISHI.docx, 7)."""
    sent = Order.objects.filter(product="coursework", log__to_status=Status.DONE).distinct().count()
    return sent < SiteSettings.load().review_works


def finish(job_id: int) -> None:
    """Convert, inspect and store. Raises ConvertError or ValueError when the file is not good enough to send."""
    job = GenerationJob.objects.select_related("order").get(pk=job_id)
    if job.status != J.CONVERTING or job.order.status != Status.GENERATING or job.run != job.order.run:
        return  # the work was finished by another attempt
    with default_storage.open(job.pptx_key) as f:
        pptx = f.read()
    work = job.order.is_work
    pdf = to_pdf(pptx, attempts=1, suffix="docx" if work else "pptx")
    problems = work_render.inspect(pptx, pdf) if work else inspect(pptx, pdf)
    if problems:
        log.error("order %s, attempt %s: %s", job.order_id, job.attempt, problems[:3])
        raise ValueError("file_check")
    shown = [] if work or job.order.price or job.order.subscription_id else pictures(pdf)  # the free first deck
    with transaction.atomic():
        order = lock(pk=job.order_id)
        job.refresh_from_db()
        if order.status != Status.GENERATING or job.run != order.run or job.status != J.CONVERTING or GeneratedFile.objects.filter(order=order, run=order.run).exists():
            return
        save_result(order, pdf if order.output_format == "pdf" else pptx)
        if work and order.output_format == "pdf":
            save_result(order, pptx, "docx")  # a coursework has to be edited, so the Word file always comes along
        close(job)
        revision = order.revisions.filter(run=order.run).update(status="done")
        if work and not revision and _needs_review():
            from .tasks import notify_review

            move(order, Status.REVIEW, SYSTEM)
            transaction.on_commit(lambda: notify_review.delay(order.pk), robust=True)
            return
        if shown:
            save_preview(order, shown)
        else:
            services._hide_preview(order)
        move(order, Status.PREVIEW if shown else Status.DONE, SYSTEM)
        subscriptions.commit(order)
        services.event("deck_done", order, cost=float(order.jobs.filter(run=order.run).aggregate(s=Sum("cost"))["s"] or 0), attempts=job.attempt)
        from .tasks import refresh_cards, send_file

        pk = order.pk
        if shown:
            services._tell(order, "preview")
        else:
            transaction.on_commit(lambda: send_file.delay(pk), robust=True)
            transaction.on_commit(lambda: refresh_cards.delay(pk), robust=True)
    default_storage.delete(job.pptx_key)
    GenerationJob.objects.filter(pk=job.pk).update(pptx_key="")


__all__ = ["AiError", "ConvertError", "Overflow", "attempt_failed", "build_outline", "claim", "finish", "job_limit", "look_for_sources", "make_pptx", "make_work", "read_material"]
