"""Money kept with us. The only module that changes Customer.balance; every change leaves a BalanceEntry."""

from urllib.parse import quote

from django.db import transaction
from django.utils import timezone

from apps.accounts.errors import ApiError
from apps.accounts.models import Customer, Operator, SiteSettings

from .models import BalanceEntry, Order, TopUp

MIN_TOPUP, MAX_TOPUP = 5_000, 1_000_000
Kind = BalanceEntry.Kind


def change(user_id: int, amount: int, kind: str, **links) -> None:
    """Add or take money under a row lock; must run inside the transaction of what the money is for."""
    user = Customer.objects.select_for_update().get(pk=user_id)
    if user.balance + amount < 0:
        raise ApiError("low_balance")
    user.balance += amount
    user.save(update_fields=["balance"])
    BalanceEntry.objects.create(user=user, amount=amount, kind=kind, **links)


@transaction.atomic
def request_topup(user: Customer, amount: int) -> TopUp:
    """One open request at a time: another amount replaces it, the same amount returns it."""
    from .tasks import notify_topup

    Customer.objects.select_for_update().get(pk=user.pk)
    old = TopUp.objects.select_for_update().filter(user=user, status=TopUp.State.PENDING).first()
    if old and old.amount == amount:
        return old
    if old:
        old.status, old.decided_at = TopUp.State.VOID, timezone.now()
        old.save()
    top = TopUp.objects.create(user=user, amount=amount)
    transaction.on_commit(lambda: notify_topup.delay(top.pk), robust=True)
    return top


def _decide(pk: int, op: Operator, status: str, reason: str = "") -> TopUp:
    from .tasks import tell_topup

    top = TopUp.objects.select_for_update(of=("self",)).select_related("user").get(pk=pk)
    if top.status != TopUp.State.PENDING:
        raise ApiError("invalid_transition")
    top.status, top.operator, top.decided_at, top.reject_reason = status, op, timezone.now(), reason[:300]
    top.save()
    transaction.on_commit(lambda: tell_topup.delay(pk), robust=True)
    return top


@transaction.atomic
def confirm_topup(pk: int, op: Operator) -> TopUp:
    top = _decide(pk, op, TopUp.State.CONFIRMED)
    change(top.user_id, top.amount, Kind.TOPUP, topup=top, operator=op)
    return top


@transaction.atomic
def reject_topup(pk: int, op: Operator, reason: str) -> TopUp:
    return _decide(pk, op, TopUp.State.REJECTED, reason)


@transaction.atomic
def pay_out(user_id: int, expected: int, op: Operator) -> None:
    """The operator has sent the whole balance back by bank. `expected` is the sum they saw and sent."""
    if not expected or Customer.objects.select_for_update().get(pk=user_id).balance != expected:
        raise ApiError("invalid_transition")
    change(user_id, -expected, Kind.PAYOUT, operator=op)


def paid_from_balance(order: Order) -> bool:
    return order.payments.filter(provider="balance", status__in=["confirmed", "refunded"]).exists()


def topup_payment(top: TopUp) -> dict:
    from .services import money

    admin = SiteSettings.load().admin_username
    text = f"Assalomu alaykum!\nBalansimni to'ldirmoqchiman: {money(top.amount)} so'm.\n\n🆔 So'rov: {top.code}"
    return {"number": top.code, "amount": top.amount, "admin_username": admin, "message": text, "url": f"https://t.me/{admin}?text={quote(text, safe='')}" if admin else ""}
