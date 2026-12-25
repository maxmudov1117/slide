"""Background generation and receipt delivery. The database is the queue."""

import logging
import threading
import time
from datetime import timedelta

from sqlalchemy import func, select, update

from . import billing, telegram
from .ai import AiError, Slide, get_provider
from .config import get_settings
from .db import SessionLocal
from .models import Event, Order, Project, User, now
from .sources import find_references

log = logging.getLogger("yopdim.worker")
NO_SOURCES = {"uz": "Tekshirilgan manba topilmadi. Oʻzingiz foydalangan adabiyotlarni qoʻshing.",
              "ru": "Проверенные источники не найдены. Добавьте литературу, которую использовали.",
              "en": "No verified sources were found. Add the literature you used."}


def as_dict(p: Project) -> dict:
    return {"id": p.id, "kind": p.kind, "topic": p.topic, "lang": p.lang, "slides_count": p.slides_count,
            "style": p.style, "extra": p.extra, "source_text": p.source_text, "outline": p.outline,
            "slides": p.slides, "paid": p.charge != "free"}


def tidy(slide: Slide) -> dict:
    """Hard limits, whatever the model returned."""
    d = slide.model_dump()
    d["title"] = d["title"].strip()[:150]
    d["bullets"] = [b.strip()[:260] for b in d["bullets"] if b.strip()][:8]
    d["columns"] = [{"heading": c["heading"][:60], "items": [i[:200] for i in c["items"] if i.strip()][:5]}
                    for c in d["columns"][:2]]
    d["table"] = [[c[:80] for c in r[:4]] for r in d["table"][:7] if r]
    return d


def generate(data: dict) -> dict:
    ai = get_provider()
    deck = ai.deck(data)
    slides = [tidy(s) for s in deck.slides]
    if len(slides) != len(data["outline"]):
        raise AiError("ai_bad_output")
    refs = find_references(deck.source_queries) if deck.source_queries else []
    for s in slides:
        if s["layout"] == "references":
            s["bullets"] = refs or [NO_SOURCES[data["lang"]]]
    out = {"slides": slides, "speech": [], "qa": []}
    if data["kind"] == "defense":
        extra = ai.defense(data, slides)
        out["speech"] = [x.model_dump() for x in extra.speech]
        out["qa"] = [x.model_dump() for x in extra.qa][:10]
    return out


def run_one() -> bool:
    """Claim and finish one project. Returns False when the queue is empty."""
    with SessionLocal() as db:
        pid = db.scalar(select(Project.id).where(Project.status == "queued").order_by(Project.started_at).limit(1))
        if not pid:
            return False
        got = db.execute(update(Project).where(Project.id == pid, Project.status == "queued")
                         .values(status="generating", started_at=now()))
        db.commit()
        if got.rowcount != 1:
            return True
        p = db.get(Project, pid)
        data, attempt = as_dict(p), p.attempt
    error, result = None, None
    try:
        result = generate(data)
    except AiError as e:
        error = e.code
    except Exception:
        log.exception("generation crashed for %s", pid)
        error = "internal"
    finish(pid, attempt, result, error)
    return True


def finish(pid: str, attempt: int, result: dict | None, error: str | None) -> None:
    inviter = None
    with SessionLocal() as db:
        done = db.execute(
            update(Project).where(Project.id == pid, Project.status == "generating", Project.attempt == attempt)
            .values(status="failed" if error else "ready", error=error))
        p = db.get(Project, pid, populate_existing=True)
        if done.rowcount != 1:
            db.commit()
            return
        user = db.get(User, p.user_id)
        if error:
            billing.refund(db, p)
        else:
            p.slides, p.speech, p.qa = result["slides"], result["speech"], result["qa"]
            inviter = billing.reward_referral(db, user)
        db.add(Event(user_id=user.id, name="failed" if error else "ready", data={"project": pid, "error": error}))
        db.commit()
        inviter = db.get(User, inviter) if inviter else None
        if error:
            telegram.notify(user, "failed", button=True)
        else:
            telegram.notify(user, "ready", button=True, topic=p.topic)
        if inviter:
            telegram.notify(inviter, "referral", button=True)


def rescue_stuck() -> None:
    """A crashed worker must not keep a student's credit."""
    with SessionLocal() as db:
        stuck = db.execute(select(Project.id, Project.attempt).where(
            Project.status == "generating", Project.started_at < now() - timedelta(minutes=20))).all()
    for pid, attempt in stuck:
        finish(pid, attempt, None, "internal")


def deliver_receipts() -> None:
    s = get_settings()
    if not (s.bot_token and s.admin_ids):
        return
    with SessionLocal() as db:
        ids = db.scalars(select(Order.id).where(Order.status == "review", Order.admin_notified.is_(False)).limit(10)).all()
    for oid in ids:
        with SessionLocal() as db:
            order = db.get(Order, oid)
            user = db.get(User, order.user_id)
            before = db.scalar(select(func.count()).select_from(Order).where(
                Order.user_id == user.id, Order.status == "approved"))
        if telegram.send_receipt(order, user, before):
            with SessionLocal() as db:
                db.execute(update(Order).where(Order.id == oid).values(admin_notified=True))
                db.commit()


def clean_files() -> None:
    """Generated files are rebuilt on demand, so old ones only cost disk space."""
    folder = get_settings().data_dir / "files"
    limit = time.time() - 90 * 86400
    for f in folder.glob("*") if folder.exists() else []:
        if f.stat().st_mtime < limit:
            f.unlink(missing_ok=True)


def loop(stop: threading.Event | None = None) -> None:
    last = 0.0
    while not (stop and stop.is_set()):
        try:
            if time.time() - last > 30:
                last = time.time()
                rescue_stuck()
                deliver_receipts()
                clean_files()
            if not run_one():
                time.sleep(1)
        except Exception:
            log.exception("worker loop error")
            time.sleep(3)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    logging.getLogger("httpx").setLevel(logging.WARNING)
    from .db import Base, engine

    Base.metadata.create_all(engine)
    threads = [threading.Thread(target=loop, daemon=True) for _ in range(4)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
