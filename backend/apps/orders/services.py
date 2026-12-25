"""Order rules. Views, bots and tasks call these functions; prices and statuses change nowhere else."""

import hashlib
import hmac
import uuid
from dataclasses import dataclass
from datetime import timedelta
from urllib.parse import quote

from django.conf import settings
from django.db import connection, transaction
from django.utils import timezone

from apps.accounts.errors import ApiError
from apps.accounts.models import Customer, Operator, SiteSettings
from apps.catalog import services as catalog
from apps.catalog.models import MAX_SLIDES, MIN_SLIDES, PriceTier, Tier
from apps.decks.renderer.theme import Theme as Package
from apps.works.ai import sections

from . import balance, subscriptions
from .models import Actor, DeckLanguage, Event, FreeDeck, Material, Order, Outline, Payment, Revision, Status
from .transitions import SYSTEM, By, lock, move

PAYMENT_WINDOW = timedelta(hours=48)
MAX_PENDING = 3
OUTLINES_PER_DAY = 5
REGENERATIONS = 3
FREE_SLIDES = 10  # the first presentation, simple themes only
SAME_DECK = "ko'rilgan slaydlardan fayl yig'ilmoqda"  # a queue reason: the AI is not asked again
FREE_RUNS = 3  # how many times a failed free order may start
REWRITES = 3  # sections
REWRITE_WINDOW = timedelta(days=7)
MAX_MATERIALS = 3
OUTLINE_TIMEOUT = timedelta(seconds=60)
STALE_FIELDS = {"subject", "topic", "slides_count", "language", "extra"}  # changing these makes the outline outdated
WORK_STALE = ("kind", "direction", "glossary")  # the rest of the title page may change until the payment


def event(name: str, order: Order | None = None, user: Customer | None = None, **data) -> None:
    Event.objects.create(name=name, order=order, user=user or (order.user if order else None), data=data)


def by_customer(order: Order) -> By:
    return By(Actor.CUSTOMER, order.user_id)


def by_operator(op: Operator) -> By:
    return By(Actor.OPERATOR, op.telegram_id)


def _person(user: Customer) -> str:
    return hmac.new(settings.SECRET_KEY.encode(), f"free:{user.telegram_id}".encode(), hashlib.sha256).hexdigest()


def has_free(user: Customer) -> bool:
    return user.telegram_id is not None and not FreeDeck.objects.filter(person=_person(user)).exists()


@dataclass(frozen=True)
class Quote:
    """How this customer would pay now. First the plan, then the free look, then money."""

    mode: str  # free | plan | pay
    amount: int
    left: int | None = None  # slides in the plan at this moment
    why: str = ""  # why the plan does not cover it: limit | theme
    full: int = 0  # free: what the file will cost after the look

    def body(self) -> dict:
        return {"mode": self.mode, "amount": self.amount, "left": self.left, "why": self.why, "full": self.full}


def quote_for(user: Customer, slides: int, tier: str, free: bool = True) -> Quote:
    full, c = catalog.price(slides, tier), subscriptions.cover(user, slides, tier)
    if free and not (c and c.fits) and tier == Tier.SIMPLE and slides <= FREE_SLIDES and has_free(user):
        return Quote("free", 0, full=full)
    if not c:
        return Quote("pay", full)
    return Quote("plan", 0, c.sub.remaining) if c.fits else Quote("pay", full, c.sub.remaining, c.why)


def order_quote(order: Order) -> Quote:
    if order.status == Status.PREVIEW:  # what opening the file costs
        return quote_for(order.user, order.slides_count, order.theme.tier, free=False)
    if order.price is not None:
        return Quote("plan" if order.subscription_id else "pay" if order.price else "free", order.price)
    return quote_for(order.user, order.slides_count, PriceTier.WORK if order.is_work else order.theme.tier if order.theme else Tier.SIMPLE)


# ── before payment ───────────────────────────────────────────────────────

@transaction.atomic
def create(user: Customer, data: dict) -> Order:
    order = Order.objects.create(user=user, **data)
    Outline.objects.create(order=order)
    event("form_done", order)
    return order


@transaction.atomic
def edit(order_id: int, data: dict) -> Order:
    order = lock(pk=order_id)
    if order.status not in (Status.DRAFT, Status.OUTLINE_READY):
        raise ApiError("invalid_transition")
    changed = {k for k, v in data.items() if getattr(order, k) != v}
    stale = changed & (STALE_FIELDS - {"slides_count"} if order.is_work else STALE_FIELDS)  # see below for a coursework
    if "work" in changed and any(order.work.get(k) != data["work"].get(k) for k in WORK_STALE) | (bool(order.work.get("appendix")) != bool(data["work"].get("appendix"))):
        stale.add("work")
    if order.is_work and sections(order.slides_count) != sections(data.get("slides_count", order.slides_count)):
        stale.add("slides_count")  # a much longer work has more sections
    search = order.is_work and not stale and "work" in changed and order.work.get("sources") != data["work"].get("sources")
    for k in changed:
        setattr(order, k, data[k])
    if stale:
        order.outline.status, order.outline.request_id = Outline.State.EMPTY, None
        order.outline.save()
        if order.status == Status.OUTLINE_READY:
            move(order, Status.DRAFT, by_customer(order), "ma'lumotlar o'zgardi")
    order.save()
    if search and order.status == Status.OUTLINE_READY:
        look_for_sources(order)
    return order


@transaction.atomic
def delete_draft(order_id: int) -> None:
    order = lock(pk=order_id)
    if order.status not in (Status.DRAFT, Status.OUTLINE_READY) or order.number:
        raise ApiError("invalid_transition")
    order.delete()


# ── outline ──────────────────────────────────────────────────────────────

def _outlines_today(user: Customer) -> int:
    start = timezone.localtime().replace(hour=0, minute=0, second=0, microsecond=0)
    mine = Event.objects.filter(user=user, created_at__gte=start)
    return mine.filter(name="outline_requested").count() - mine.filter(name="outline_failed").count()


@transaction.atomic
def request_outline(order_id: int) -> Order:
    from .monitor import ai_budget_left
    from .tasks import generate_outline

    order = lock(pk=order_id)
    Customer.objects.select_for_update().get(pk=order.user_id)  # two orders must not pass the daily limit together
    if order.status not in (Status.DRAFT, Status.OUTLINE_READY):
        raise ApiError("invalid_transition")
    o = order.outline
    if o.status == Outline.State.PENDING and not timed_out(o):
        return order  # a repeated tap
    if o.items and o.regenerations >= REGENERATIONS:
        raise ApiError("regenerate_limit")
    plan = subscriptions.current(order.user)
    if _outlines_today(order.user) >= (subscriptions.OUTLINES_PER_DAY if plan else OUTLINES_PER_DAY):
        raise ApiError("outline_limit")
    if not plan and not ai_budget_left():  # a plan is paid for, so the daily limit does not stop it
        raise ApiError("ai_unavailable")
    if order.status == Status.OUTLINE_READY:
        move(order, Status.DRAFT, by_customer(order), "reja qayta tuzilmoqda")
    o.regenerations += bool(o.items)
    o.status, o.request_id, o.requested_at = Outline.State.PENDING, uuid.uuid4(), timezone.now()
    o.save()
    event("outline_requested", order)
    rid = str(o.request_id)
    transaction.on_commit(lambda: generate_outline.delay(order.pk, rid), robust=True)
    return order


def timed_out(o: Outline) -> bool:
    return o.status == Outline.State.PENDING and timezone.now() - o.requested_at > OUTLINE_TIMEOUT


@transaction.atomic
def outline_arrived(order_id: int, request_id: str, items: list[dict] | None, refused: bool = False) -> bool:
    """Store the answer unless the customer has already asked again or changed the form."""
    try:
        order = lock(pk=order_id)
    except Order.DoesNotExist:
        return False
    o = order.outline
    if o.status != Outline.State.PENDING or str(o.request_id) != request_id or order.status != Status.DRAFT:
        return False
    if items is None:
        o.status = Outline.State.REFUSED if refused else Outline.State.FAILED
        if not refused:
            event("outline_failed", order)  # a failure on our side does not use up the limit
        o.save()
        return True
    o.items, o.status = items, Outline.State.READY
    o.save()
    if order.is_work:
        look_for_sources(order)
    if not order.is_work:
        order.slides_count = len(items)
    move(order, Status.OUTLINE_READY, SYSTEM)
    event("outline_ready", order)
    return True


@transaction.atomic
def edit_outline(order_id: int, rows: list[dict]) -> Order:
    order = lock(pk=order_id)
    if order.status != Status.OUTLINE_READY:
        raise ApiError("invalid_transition")
    old = {x["id"]: x for x in order.outline.items}
    first, last = order.outline.items[0]["id"], order.outline.items[-1]["id"]
    ids = [r["id"] for r in rows]
    if order.is_work:
        order.outline.items = _edited_work(order.outline.items, rows)
        order.outline.save()
        return order
    if not MIN_SLIDES <= len(rows) <= MAX_SLIDES or len(set(ids)) != len(ids) or ids[0] != first or ids[-1] != last:
        raise ApiError("invalid_transition")
    order.outline.items = [{"id": r["id"], "title": r["title"], "body": r["body"], "layout": old.get(r["id"], {}).get("layout", "text")} for r in rows]
    order.outline.save()
    order.slides_count = len(rows)
    order.save()
    return order


def _edited_work(old: list[dict], rows: list[dict]) -> list[dict]:
    """A coursework keeps its structure: titles change, and sections change places inside their own chapter."""
    was, chapter, home = {x["id"]: x for x in old}, None, {}
    for x in old:
        chapter = x["id"] if x["layout"] == "chapter" else chapter if x["layout"] == "section" else None
        home[x["id"]] = chapter
    if sorted(r["id"] for r in rows) != sorted(was):
        raise ApiError("invalid_transition")
    out = []
    for x, r in zip(old, rows):
        me = was[r["id"]]
        if me["layout"] != x["layout"] or home[me["id"]] != home[x["id"]]:
            raise ApiError("invalid_transition")
        free = me["layout"] in ("chapter", "section")
        out.append({**me, "title": r["title"] if free else me["title"], "body": r["body"] if me["layout"] == "section" else ""})
    return out


# ── coursework: sources, uploads, rewriting ──────────────────────────────

def look_for_sources(order: Order) -> None:
    """Before the payment, so that a topic with too few sources is known for free."""
    from .tasks import find_sources

    o = order.outline
    o.sources, o.sources_state = [], "pending"
    o.save()
    pk, rid = order.pk, str(o.request_id)
    transaction.on_commit(lambda: find_sources.delay(pk, rid), robust=True)


@transaction.atomic
def sources_found(order_id: int, request_id: str, items: list[dict]) -> None:
    order = lock(pk=order_id)
    if str(order.outline.request_id) == request_id and order.status == Status.OUTLINE_READY:
        order.outline.sources, order.outline.sources_state = items, "ready"
        order.outline.save()


@transaction.atomic
def pick_sources(order_id: int, off: list[int]) -> Order:
    order = lock(pk=order_id)
    o = order.outline
    if order.status != Status.OUTLINE_READY or o.sources_state != "ready" or any(not 0 <= i < len(o.sources) for i in off):
        raise ApiError("invalid_transition")
    o.sources = [{**x, "off": i in off} for i, x in enumerate(o.sources)]
    o.save()
    return order


@transaction.atomic
def add_material(order_id: int, name: str, data: bytes) -> Material:
    from .storage import put
    from .tasks import read_material

    order = lock(pk=order_id)
    if not order.is_work or order.status not in (Status.DRAFT, Status.OUTLINE_READY) or order.materials.count() >= MAX_MATERIALS:
        raise ApiError("invalid_transition")
    m = Material.objects.create(order=order, name=name[-120:] or "fayl")
    m.key = put(f"materials/{order.public_id}/{m.pk}", data)
    m.save()
    transaction.on_commit(lambda: read_material.delay(m.pk), robust=True)
    return m


@transaction.atomic
def drop_material(order_id: int, pk: int) -> None:
    from django.core.files.storage import default_storage

    order = lock(pk=order_id)
    m = order.materials.filter(pk=pk).first()
    if not m or order.status not in (Status.DRAFT, Status.OUTLINE_READY):
        raise ApiError("not_found")
    if m.key:
        default_storage.delete(m.key)
    m.delete()


def rewrites_left(order: Order) -> int:
    """Sections that may still be rewritten free of charge."""
    if not order.is_work or order.status != Status.DONE:
        return 0
    first = order.log.filter(to_status=Status.DONE).first()
    if not first or timezone.now() - first.created_at > REWRITE_WINDOW:
        return 0
    return max(0, REWRITES - sum(len(r.sections) for r in order.revisions.exclude(status="failed")))


@transaction.atomic
def rewrite(order_id: int, rows: list[str], comment: str) -> Order:
    order = lock(pk=order_id)
    if not order.is_work or order.status != Status.DONE:
        raise ApiError("invalid_transition")
    ids = [x["id"] for x in order.outline.items if x["layout"] == "section"]
    chosen = sorted({ids.index(r) for r in rows if r in ids})
    if not chosen or len(chosen) > rewrites_left(order):
        raise ApiError("rewrite_limit")
    if not order.jobs.filter(status="done", deck__isnull=False).exists():
        raise ApiError("invalid_transition")
    _queue(order, by_customer(order), "band qayta yoziladi")
    Revision.objects.create(order=order, run=order.run, sections=chosen, comment=comment[:600])
    event("rewrite", order, sections=len(chosen))
    return order


@transaction.atomic
def approve(order_id: int, op: Operator) -> Order:
    """The operator has looked through the coursework: now it goes to the customer."""
    from .tasks import refresh_cards, send_file

    order = lock(pk=order_id)
    if order.status != Status.REVIEW:
        raise ApiError("invalid_transition")
    move(order, Status.DONE, by_operator(op))
    pk = order.pk
    transaction.on_commit(lambda: send_file.delay(pk), robust=True)
    transaction.on_commit(lambda: refresh_cards.delay(pk), robust=True)
    return order


@transaction.atomic
def unfit(order_id: int, op: Operator) -> Order:
    order = lock(pk=order_id)
    if order.status != Status.REVIEW:
        raise ApiError("invalid_transition")
    move(order, Status.FAILED, by_operator(op), "sifat yetarli emas")
    _tell(order, "failed")
    return order


# ── payment ──────────────────────────────────────────────────────────────

def _open_payment(order: Order, by: By) -> None:
    from .tasks import notify_operators

    order.awaiting_since, order.operator_reminded, order.customer_reminded = timezone.now(), False, False
    move(order, Status.AWAITING_PAYMENT, by)
    Payment.objects.create(order=order, amount=order.price)
    pk = order.pk
    transaction.on_commit(lambda: notify_operators.delay(pk), robust=True)


@transaction.atomic
def checkout(order_id: int) -> Order:
    """Approve the outline and freeze the price. A repeated call returns the same order.
    The free first presentation (to look at, see unlock) and a deck covered by a plan go straight to the queue."""
    from .monitor import ai_budget_left

    order = lock(pk=order_id)
    if order.status == Status.AWAITING_PAYMENT or order.price == 0:
        return order
    if order.status != Status.OUTLINE_READY or not (order.theme or order.is_work):
        raise ApiError("invalid_transition")
    Customer.objects.select_for_update().get(pk=order.user_id)
    order.price = None
    q = order_quote(order)
    order.price, order.theme_version = q.amount, order.theme.version if order.theme else None
    if q.mode == "free" and not ai_budget_left():
        raise ApiError("ai_unavailable")
    if order.price and Order.objects.filter(user=order.user_id, status=Status.AWAITING_PAYMENT).count() >= MAX_PENDING:
        raise ApiError("too_many_pending")
    if not order.number:
        with connection.cursor() as c:
            c.execute("SELECT nextval('order_number_seq')")
            order.number = c.fetchone()[0]
    order.outline.approved_at = timezone.now()
    order.outline.save()
    if q.mode == "plan":
        subscriptions.reserve(order)
        _queue(order, by_customer(order), "obunadan")
        event("plan_used", order)
        return order
    if q.mode == "free":
        FreeDeck.objects.create(person=_person(order.user), order=order)
        _queue(order, by_customer(order), "birinchi taqdimot bepul")
        event("free_started", order)
        return order
    _open_payment(order, by_customer(order))
    event("outline_approved", order)
    return order


def is_trial(order: Order) -> bool:
    return FreeDeck.objects.filter(order=order).exists()


@transaction.atomic
def unlock(order_id: int) -> Order:
    """The customer liked the free look and wants the file: from the plan at once, otherwise for money."""
    order = lock(pk=order_id)
    if order.status == Status.AWAITING_PAYMENT:
        return order  # a repeated tap
    if order.status != Status.PREVIEW:
        raise ApiError("invalid_transition")
    Customer.objects.select_for_update().get(pk=order.user_id)
    q = order_quote(order)
    if q.mode == "plan":
        subscriptions.reserve(order)
        _queue(order, by_customer(order), SAME_DECK)
        event("plan_used", order)
        return order
    if Order.objects.filter(user=order.user_id, status=Status.AWAITING_PAYMENT).count() >= MAX_PENDING:
        raise ApiError("too_many_pending")
    order.price = q.amount
    _open_payment(order, by_customer(order))
    event("unlock_asked", order)
    return order


def _is_ready(order: Order) -> bool:
    from . import storage

    return is_trial(order) and storage.current_file(order) is not None


def _hide_preview(order: Order) -> None:
    """The marked pictures have done their work. Called before move(), which saves the order."""
    from . import storage

    if order.preview_pages:
        old = Order(public_id=order.public_id, preview_pages=order.preview_pages)
        order.preview_pages = 0
        transaction.on_commit(lambda: storage.drop_preview(old), robust=True)


def _paid(order: Order, by: By, reason: str = "") -> None:
    """The money is there. A deck that is ready already opens at once; anything else goes to the queue."""
    from . import storage
    from .tasks import refresh_cards, send_file

    if not _is_ready(order):  # a trial looked at a month ago has lost its file: it is built from the same slides
        _queue(order, by, SAME_DECK if is_trial(order) else reason)
        return
    _hide_preview(order)
    order.files.update(expires_at=timezone.now() + storage.KEEP)
    order.delivered = False
    move(order, Status.DONE, by, reason or "fayl ochildi")
    pk = order.pk
    transaction.on_commit(lambda: send_file.delay(pk), robust=True)
    transaction.on_commit(lambda: refresh_cards.delay(pk), robust=True)


def _back_to_look(order: Order, by: By, reason: str) -> None:
    order.price, order.awaiting_since = 0, None
    move(order, Status.PREVIEW, by, reason)


def _void(order: Order) -> None:
    order.payments.filter(status=Payment.State.PENDING).update(status=Payment.State.VOID, decided_at=timezone.now())


@transaction.atomic
def reopen(order_id: int, by: By | None = None) -> Order:
    """Before payment: back to the outline. After a rejection or expiry: wait for the payment again at the same price."""
    order = lock(pk=order_id)
    by = by or by_customer(order)
    if order.status == Status.AWAITING_PAYMENT and by.kind == Actor.CUSTOMER:
        _void(order)
        if is_trial(order):
            _back_to_look(order, by, "ko'rishga qaytdi")
        else:
            order.price = order.awaiting_since = None
            move(order, Status.OUTLINE_READY, by, "rejaga qaytdi")
            order.outline.approved_at = None
            order.outline.save()
        pk = order.pk
        from .tasks import refresh_cards

        transaction.on_commit(lambda: refresh_cards.delay(pk), robust=True)
    elif order.status in (Status.REJECTED, Status.EXPIRED):
        _open_payment(order, by)
    elif order.status == Status.FAILED and order.price == 0 and order.run < FREE_RUNS:
        _queue(order, by, "mijoz qayta boshladi")
    else:
        raise ApiError("invalid_transition")
    return order


def _queue(order: Order, by: By, reason: str = "") -> None:
    from .tasks import start_generation

    order.run += 1
    order.queued_at, order.delivered = timezone.now(), False
    move(order, Status.QUEUED, by, reason)
    pk = order.pk
    transaction.on_commit(lambda: start_generation(pk), robust=True)


def _tell(order: Order, what: str) -> None:
    from .tasks import notify_customer, refresh_cards

    pk = order.pk
    transaction.on_commit(lambda: notify_customer.delay(pk, what), robust=True)
    transaction.on_commit(lambda: refresh_cards.delay(pk), robust=True)


@transaction.atomic
def confirm(order_id: int, op: Operator) -> Order:
    """The money is on the bank account. Exactly one operator gets through; the next one meets invalid_transition."""
    order = lock(pk=order_id)
    if order.status != Status.AWAITING_PAYMENT:  # done -> queued exists too, but only for rerun()
        raise ApiError("invalid_transition")
    _tell(order, "none" if _is_ready(order) else "paid")  # a ready file speaks for itself
    _paid(order, by_operator(op))
    order.payments.filter(status=Payment.State.PENDING).update(status=Payment.State.CONFIRMED, operator=op, decided_at=timezone.now())
    event("payment_confirmed", order, minutes=round((timezone.now() - order.awaiting_since).total_seconds() / 60, 1))
    return order


@transaction.atomic
def pay_from_balance(order_id: int) -> Order:
    """The operator has already confirmed this money, so nobody is asked again."""
    order = lock(pk=order_id)
    if order.status != Status.AWAITING_PAYMENT:
        raise ApiError("invalid_transition")
    balance.change(order.user_id, -order.price, balance.Kind.ORDER, order=order)
    _void(order)
    Payment.objects.create(order=order, amount=order.price, provider="balance", status=Payment.State.CONFIRMED, decided_at=timezone.now())
    _tell(order, "none")
    _paid(order, by_customer(order), "balansdan to'landi")
    event("balance_paid", order)
    return order


@transaction.atomic
def reject(order_id: int, op: Operator, reason: str) -> Order:
    reason = reason.strip()[:300]
    if not reason:
        raise ValueError("a rejection needs a reason")
    order = lock(pk=order_id)
    move(order, Status.REJECTED, by_operator(op), reason)
    order.payments.filter(status=Payment.State.PENDING).update(status=Payment.State.REJECTED, operator=op, decided_at=timezone.now(), reject_reason=reason)
    _tell(order, "rejected")
    return order


@transaction.atomic
def rerun(order_id: int, op: Operator, reason: str = "") -> Order:
    """After a failure, or free of charge after a quality complaint."""
    order = lock(pk=order_id)
    if order.status not in (Status.FAILED, Status.DONE, Status.REVIEW):
        raise ApiError("invalid_transition")
    _tell(order, "again")
    _queue(order, by_operator(op), reason or ("qayta ishga tushirildi" if order.status == Status.FAILED else "sifat shikoyati"))
    return order


@transaction.atomic
def refund(order_id: int, op: Operator) -> Order:
    order = lock(pk=order_id)
    if not order.price:
        raise ApiError("invalid_transition")  # nothing was paid
    back = balance.paid_from_balance(order)
    move(order, Status.REFUNDED, by_operator(op), "pul balansga qaytarildi" if back else "pul bankda qaytarildi")
    if back:
        balance.change(order.user_id, order.price, balance.Kind.REFUND, order=order, operator=op)
    order.payments.filter(status=Payment.State.CONFIRMED).update(status=Payment.State.REFUNDED, operator=op, decided_at=timezone.now())
    _tell(order, "refunded_balance" if back else "refunded")
    return order


@transaction.atomic
def cancel(order_id: int, by: By, reason: str) -> Order:
    """An order paid by a plan is given up: it failed for good, or the ready file was not good enough."""
    order = lock(pk=order_id)
    if not order.subscription_id:
        raise ApiError("invalid_transition")
    move(order, Status.CANCELLED, by, reason)
    _tell(order, "cancelled_money" if subscriptions.give_back(order) else "cancelled")
    return order


def cancel_forgotten() -> None:
    """A failed plan order must not hold the slides for ever."""
    limit = timezone.now() - subscriptions.FAILED_WINDOW
    for order in Order.objects.filter(status=Status.FAILED, subscription__isnull=False):
        if order.log.filter(to_status=Status.FAILED).last().created_at <= limit:
            cancel(order.pk, SYSTEM, "24 soatda hal bo'lmadi")


def expire_due() -> int:
    due = Order.objects.filter(status=Status.AWAITING_PAYMENT, awaiting_since__lte=timezone.now() - PAYMENT_WINDOW).values_list("pk", flat=True)
    n = 0
    for pk in list(due):
        with transaction.atomic():
            order = lock(pk=pk)
            if order.status != Status.AWAITING_PAYMENT or order.awaiting_since > timezone.now() - PAYMENT_WINDOW:
                continue
            _void(order)
            if is_trial(order):
                _back_to_look(order, SYSTEM, "48 soat to'lanmadi")
            else:
                move(order, Status.EXPIRED, SYSTEM, "48 soat to'lanmadi")
            _tell(order, "none")
            n += 1
    return n


# ── text for the admin chat ──────────────────────────────────────────────

def money(n: int) -> str:
    return f"{n:,}".replace(",", " ")


def cut(text: str, n: int) -> str:
    return text if len(text) <= n else text[:n].rstrip() + "..."


def payment_message(order: Order) -> str:
    if order.is_work:
        return work_message(order)
    premium = "💎 Premium " if order.theme.tier == Tier.PREMIUM else ""
    lines = ["Assalomu alaykum!", f"Menga {premium}taqdimot kerak: {order.slides_count} ta slayd ({money(order.price)} so'm).", "",
             f"🆔 Buyurtma: {order.code}", f"📚 Fan: {order.subject}", f"📝 Mavzu: {cut(order.topic, 150)}",
             f"🌐 Til: {DeckLanguage(order.language).label}", f"🎨 Theme: {order.theme.name}", f"📄 Format: {order.output_format.upper()}"]
    if order.extra:
        lines.append(f"ℹ️ Qo'shimcha ma'lumot: {cut(order.extra, 300)}")
    return "\n".join(lines)


WORK_KIND = {"kurs": "Kurs ishi", "mustaqil": "Mustaqil ish", "loyiha": "Loyiha ishi"}


def work_message(order: Order) -> str:
    """The title page is not repeated here: the admin does not need the student's name or university."""
    kind = WORK_KIND[order.work["kind"]]
    lines = ["Assalomu alaykum!", f"Menga {kind.lower()} kerak: {order.slides_count} bet ({money(order.price)} so'm).", "", f"🆔 Buyurtma: {order.code}", f"📚 Fan: {order.subject}",
             f"📝 Mavzu: {cut(order.topic, 150)}", f"🌐 Til: {DeckLanguage(order.language).label}", f"📄 Format: {order.output_format.upper()}"]
    if order.extra:
        lines.append(f"ℹ️ Qo'shimcha ma'lumot: {cut(order.extra, 300)}")
    return "\n".join(lines)


def payment_info(order: Order) -> dict:
    admin, text = SiteSettings.load().admin_username, payment_message(order)
    return {"provider": "manual_admin", "admin_username": admin, "message": text, "url": f"https://t.me/{admin}?text={quote(text, safe='')}" if admin else ""}


# ── deleting personal data ───────────────────────────────────────────────

def forget_orders(user: Customer) -> None:
    from .storage import remove_files

    user.topups.filter(status="pending").update(status="void", decided_at=timezone.now())
    for order in Order.objects.select_for_update().filter(user=user):
        if order.status in (Status.QUEUED, Status.GENERATING, Status.REVIEW):
            raise ApiError("invalid_transition")  # paid work is running
        remove_files(order)
        if not order.payments.exists():  # drafts and the free one
            order.delete()
            continue
        _void(order)
        order.jobs.update(deck=None)
        order.revisions.all().delete()
        Outline.objects.filter(order=order).update(items=[], sources=[])
        order.subject, order.topic, order.extra, order.work = "o'chirilgan", "o'chirilgan", "", {"kind": order.work.get("kind")} if order.work else {}
        order.save()
        if order.status == Status.AWAITING_PAYMENT:
            move(order, Status.OUTLINE_READY, By(Actor.CUSTOMER, user.pk), "mijoz ma'lumotini o'chirdi")


def package_of(order: Order) -> Package:
    return Package.load(catalog.package(order.theme, order.theme_version or order.theme.version))


