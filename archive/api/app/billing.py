"""Credits, orders and receipt review. Every money rule lives here."""

import hashlib
import secrets
from datetime import timedelta

from sqlalchemy import func, select, update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from .config import get_settings
from .models import Event, Ledger, Order, Project, User, now

PACKAGES = {
    "one": {"kind": "deck", "credits": 1, "price": 5_000, "stars": 35},
    "five": {"kind": "deck", "credits": 5, "price": 19_000, "stars": 125},
    "defense": {"kind": "defense", "credits": 1, "price": 15_000, "stars": 100},
}
REJECT_REASONS = ("not_received", "wrong_amount", "unreadable", "other")
ORDER_TTL = timedelta(hours=24)
REFERRAL_MONTHLY_CAP = 5


class BillingError(Exception):
    def __init__(self, code: str):
        self.code = code
        super().__init__(code)


def balances(db: Session, user_id: str) -> dict[str, int]:
    rows = db.execute(
        select(Ledger.kind, func.sum(Ledger.delta)).where(Ledger.user_id == user_id).group_by(Ledger.kind)
    ).all()
    return {"free": 0, "deck": 0, "defense": 0} | {k: int(v) for k, v in rows}


def add_credit(db: Session, user_id: str, kind: str, delta: int, ref: str) -> bool:
    """Idempotent by ref: returns False when this entry was already written."""
    if db.scalar(select(Ledger.id).where(Ledger.ref == ref)):
        return False
    try:
        with db.begin_nested():
            db.add(Ledger(user_id=user_id, kind=kind, delta=delta, ref=ref))
        return True
    except IntegrityError:
        return False


def reserve(db: Session, user: User, project: Project) -> str:
    """Take one credit for a generation. Caller commits."""
    db.execute(select(User.id).where(User.id == user.id).with_for_update())
    have = balances(db, user.id)
    if project.kind == "defense":
        kind = "defense" if have["defense"] > 0 else None
    elif have["deck"] > 0 and (project.slides_count > 10 or have["free"] <= 0):
        kind = "deck"
    elif have["free"] > 0 and project.slides_count <= 10:
        kind = "free"
    else:
        kind = None
    if kind is None:
        raise BillingError("no_credits")
    project.attempt += 1
    project.charge = kind
    add_credit(db, user.id, kind, -1, f"gen:{project.id}:{project.attempt}")
    return kind


def refund(db: Session, project: Project) -> None:
    if project.charge:
        add_credit(db, project.user_id, project.charge, 1, f"refund:{project.id}:{project.attempt}")


def reward_referral(db: Session, user: User) -> str | None:
    """Pay the inviter once, after the friend's first finished deck."""
    if not user.referred_by:
        return None
    month = now().replace(day=1, hour=0, minute=0, second=0, microsecond=0)
    count = db.scalar(
        select(func.count()).select_from(Ledger).where(
            Ledger.user_id == user.referred_by, Ledger.ref.like("ref:%"), Ledger.created_at >= month
        )
    )
    if count >= REFERRAL_MONTHLY_CAP:
        return None
    return user.referred_by if add_credit(db, user.referred_by, "deck", 1, f"ref:{user.id}") else None


def expire_orders(db: Session) -> None:
    db.execute(
        update(Order)
        .where(Order.status.in_(("created", "rejected")), Order.expires_at < now(), Order.amount_lock.is_not(None))
        .values(status="expired", amount_lock=None)
    )


def create_order(db: Session, user: User, package: str, method: str) -> Order:
    if package not in PACKAGES:
        raise BillingError("unknown_package")
    p = PACKAGES[package]
    base = {"user_id": user.id, "package": package, "kind": p["kind"], "credits": p["credits"], "method": method}
    if method == "stars":
        order = Order(**base, amount=p["stars"], expires_at=now() + ORDER_TTL)
        db.add(order)
        db.flush()
        return order

    if not get_settings().card_number:
        raise BillingError("card_unavailable")
    expire_orders(db)
    existing = db.scalar(
        select(Order).where(
            Order.user_id == user.id, Order.package == package, Order.method == "card", Order.status == "created"
        )
    )
    if existing:
        return existing
    taken = set(db.scalars(select(Order.amount_lock).where(Order.amount_lock.is_not(None))))
    free = [a for a in range(p["price"] + 1, p["price"] + 200) if a not in taken]
    while free:
        amount = free.pop(secrets.randbelow(len(free)))
        order = Order(**base, amount=amount, amount_lock=amount, expires_at=now() + ORDER_TTL)
        try:
            with db.begin_nested():
                db.add(order)
            return order
        except IntegrityError:
            continue
    raise BillingError("busy")


def attach_receipt(db: Session, order: Order, data: bytes, filename: str) -> None:
    if order.status not in ("created", "rejected") or order.expires_at < now():
        raise BillingError("order_closed")
    digest = hashlib.sha256(data).hexdigest()
    seen = db.scalar(select(Order.id).where(Order.receipt_hash == digest, Order.id != order.id).limit(1))
    changed = db.execute(
        update(Order)
        .where(Order.id == order.id, Order.status.in_(("created", "rejected")))
        .values(
            status="review", receipt_file=filename, receipt_hash=digest, receipt_seen_before=bool(seen),
            admin_notified=False, reject_reason=None,
        )
    )
    if changed.rowcount != 1:
        raise BillingError("order_closed")


def approve(db: Session, order_id: int, reviewer: int) -> Order | None:
    """Returns None when somebody already decided: a double tap changes nothing."""
    done = db.execute(
        update(Order)
        .where(Order.id == order_id, Order.status == "review")
        .values(status="approved", amount_lock=None, reviewed_by=reviewer, reviewed_at=now())
    )
    if done.rowcount != 1:
        return None
    order = db.get(Order, order_id, populate_existing=True)
    add_credit(db, order.user_id, order.kind, order.credits, f"order:{order.id}")
    db.add(Event(user_id=order.user_id, name="paid", data={"order": order.id, "amount": order.amount, "by": reviewer}))
    return order


def reject(db: Session, order_id: int, reviewer: int, reason: str) -> Order | None:
    if reason not in REJECT_REASONS:
        raise BillingError("bad_reason")
    done = db.execute(
        update(Order)
        .where(Order.id == order_id, Order.status == "review")
        .values(
            status="rejected", reject_reason=reason, reviewed_by=reviewer, reviewed_at=now(),
            expires_at=now() + ORDER_TTL,
        )
    )
    if done.rowcount != 1:
        return None
    order = db.get(Order, order_id, populate_existing=True)
    db.add(Event(user_id=order.user_id, name="rejected", data={"order": order.id, "reason": reason, "by": reviewer}))
    return order


def complete_stars(db: Session, order_id: int, telegram_id: int, stars: int, charge_id: str) -> Order | None:
    order = db.get(Order, order_id)
    user = db.get(User, order.user_id) if order else None
    if not order or order.method != "stars" or order.amount != stars or user.telegram_id != telegram_id:
        return None
    done = db.execute(
        update(Order).where(Order.id == order_id, Order.status == "created")
        .values(status="approved", external_id=charge_id, reviewed_at=now())
    )
    if done.rowcount != 1:
        return None
    add_credit(db, order.user_id, order.kind, order.credits, f"order:{order.id}")
    db.add(Event(user_id=order.user_id, name="paid", data={"order": order.id, "stars": stars}))
    return order
