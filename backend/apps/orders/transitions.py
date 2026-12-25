"""The status table from TZ 7, plus moves for the free first presentation and the balance. No other code in the project assigns Order.status."""

from dataclasses import dataclass

from django.db import transaction

from apps.accounts.errors import ApiError

from .models import Actor, Order, Status, StatusLog

S, C, O, Y = Status, Actor.CUSTOMER, Actor.OPERATOR, Actor.SYSTEM
TABLE: dict[tuple[str, str], set[str]] = {
    (S.DRAFT, S.OUTLINE_READY): {Y},
    (S.OUTLINE_READY, S.DRAFT): {C},
    (S.OUTLINE_READY, S.AWAITING_PAYMENT): {C},
    (S.OUTLINE_READY, S.QUEUED): {C},  # free order only, see services.checkout
    (S.AWAITING_PAYMENT, S.OUTLINE_READY): {C},
    (S.AWAITING_PAYMENT, S.QUEUED): {O, C},  # the customer only from the balance, see services.pay_from_balance
    (S.AWAITING_PAYMENT, S.REJECTED): {O},
    (S.AWAITING_PAYMENT, S.EXPIRED): {Y},
    (S.REJECTED, S.AWAITING_PAYMENT): {C, O},
    (S.EXPIRED, S.AWAITING_PAYMENT): {C, O},
    (S.QUEUED, S.GENERATING): {Y},
    (S.GENERATING, S.DONE): {Y},
    (S.GENERATING, S.PREVIEW): {Y},  # the free first deck is shown, not given
    (S.PREVIEW, S.AWAITING_PAYMENT): {C},
    (S.PREVIEW, S.QUEUED): {C},  # opened by a plan: the file is built again without the small mark
    (S.AWAITING_PAYMENT, S.PREVIEW): {C, Y},  # changed their mind, or 48 hours have passed
    (S.AWAITING_PAYMENT, S.DONE): {O, C},  # the file was ready already; the customer only from the balance
    (S.GENERATING, S.FAILED): {Y},
    (S.FAILED, S.QUEUED): {O, C},  # the customer only for a free order, see services.reopen
    (S.FAILED, S.REFUNDED): {O},
    (S.DONE, S.REFUNDED): {O},
    (S.DONE, S.QUEUED): {O, C},  # the customer only for a coursework, see services.rewrite
    (S.GENERATING, S.REVIEW): {Y},  # the first courseworks are looked at by an operator
    (S.REVIEW, S.DONE): {O},
    (S.REVIEW, S.QUEUED): {O},
    (S.REVIEW, S.FAILED): {O},
    (S.FAILED, S.CANCELLED): {O, Y},  # orders paid by a plan: the slides go back
    (S.DONE, S.CANCELLED): {O},
}


@dataclass(frozen=True)
class By:
    kind: str
    id: int | None = None


SYSTEM = By(Actor.SYSTEM)


def lock(**where) -> Order:
    """Row lock; must run inside a transaction. The related rows are not locked."""
    return Order.objects.select_for_update(of=("self",)).select_related("user", "theme", "outline").get(**where)


def move(order: Order, to: str, by: By, reason: str = "") -> None:
    """Change the status of a locked order and write the journal, or raise invalid_transition."""
    if not transaction.get_connection().in_atomic_block:
        raise RuntimeError("move() needs a transaction and a locked order")
    if by.kind not in TABLE.get((order.status, to), ()):
        raise ApiError("invalid_transition")
    StatusLog.objects.create(order=order, from_status=order.status, to_status=to, actor_type=by.kind, actor_id=by.id, reason=reason[:300])
    order.status = to
    order.save()
