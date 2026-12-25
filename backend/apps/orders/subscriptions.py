"""Thirty-day plans (docs/TZ-OBUNA.docx with the owner's corrections of 2026-12-25).
Lock order everywhere: order, then customer, then subscription."""

import math
from dataclasses import dataclass
from datetime import timedelta
from urllib.parse import quote as url_quote

from django.conf import settings
from django.db import transaction
from django.db.models import F, Q, Sum
from django.utils import timezone

from apps.accounts.errors import ApiError
from apps.accounts.models import Customer, Operator, SiteSettings
from apps.catalog.models import Tier

from . import balance
from .models import Actor, Order, Plan, Status, Subscription, SubscriptionLog, UsageEntry
from .transitions import SYSTEM, By

S, K = Subscription.State, UsageEntry.Kind
C, OP, Y = Actor.CUSTOMER, Actor.OPERATOR, Actor.SYSTEM
TABLE = {
    (S.PENDING, S.ACTIVE): {OP, C}, (S.PENDING, S.SCHEDULED): {OP, C}, (S.PENDING, S.REJECTED): {OP}, (S.PENDING, S.EXPIRED): {Y}, (S.PENDING, S.CANCELLED): {C},
    (S.SCHEDULED, S.ACTIVE): {Y, C}, (S.SCHEDULED, S.REFUNDED): {C, OP},
    (S.ACTIVE, S.ENDED): {Y, C}, (S.ACTIVE, S.REFUNDED): {C, OP},
}
REQUEST_WINDOW = timedelta(hours=48)
REFUND_WINDOW = timedelta(hours=24)
FAILED_WINDOW = timedelta(hours=24)  # after this a failed order gives its slides back by itself
IN_QUEUE = 3
OUTLINES_PER_DAY = 15  # five for everybody else


def enabled() -> bool:
    return settings.TEST_MODE or SiteSettings.load().subscriptions_enabled


def move(sub: Subscription, to: str, by: By, reason: str = "") -> None:
    if by.kind not in TABLE.get((sub.status, to), ()):
        raise ApiError("invalid_transition")
    SubscriptionLog.objects.create(subscription=sub, from_status=sub.status, to_status=to, actor_type=by.kind, actor_id=by.id, reason=reason[:300])
    sub.status = to
    sub.save()


def _lock(user_id: int) -> Customer:
    return Customer.objects.select_for_update().get(pk=user_id)


def _of(user_id: int, status: str) -> Subscription | None:
    return Subscription.objects.select_for_update().filter(user_id=user_id, status=status).first()


# ── periods ──────────────────────────────────────────────────────────────

def _start(sub: Subscription, at, by: By, reason: str = "") -> None:
    sub.starts_at, sub.ends_at = at, at + timedelta(days=sub.days)
    move(sub, S.ACTIVE, by, reason)


def _sync(user_id: int) -> Subscription | None:
    """Close what has run out and start the paid next period at that very minute. The customer row is locked."""
    now, sub = timezone.now(), _of(user_id, S.ACTIVE)
    while sub and sub.ends_at <= now:
        move(sub, S.ENDED, SYSTEM)
        following = _of(user_id, S.SCHEDULED)
        if following:
            _start(following, sub.ends_at, SYSTEM)
        sub = following
    return sub


def current(user: Customer) -> Subscription | None:
    """The period in force right now. Never relies on the background task having run."""
    sub = Subscription.objects.filter(user=user, status=S.ACTIVE).first()
    if sub and sub.ends_at <= timezone.now():
        with transaction.atomic():
            _lock(user.pk)
            return _sync(user.pk)
    return sub


def rotate() -> None:
    for user_id in Subscription.objects.filter(status=S.ACTIVE, ends_at__lte=timezone.now()).values_list("user_id", flat=True):
        with transaction.atomic():
            _lock(user_id)
            _sync(user_id)


# ── buying ───────────────────────────────────────────────────────────────

def _begin(sub: Subscription, by: By) -> None:
    active = _sync(sub.user_id)
    if active:
        sub.starts_at, sub.ends_at = active.ends_at, active.ends_at + timedelta(days=sub.days)
        move(sub, S.SCHEDULED, by)
    else:
        _start(sub, timezone.now(), by)
    tell(sub, "sub_next" if active else "sub_on")


def tell(sub: Subscription, what: str) -> None:
    from .tasks import tell_subscription

    pk = sub.pk
    transaction.on_commit(lambda: tell_subscription.delay(pk, what), robust=True)


@transaction.atomic
def buy(user: Customer, plan: Plan, from_balance: bool) -> Subscription:
    """From the balance it starts at once; otherwise it waits for the operator. Another choice replaces the open request."""
    from .tasks import notify_subscription

    if not enabled() or not plan.is_active:
        raise ApiError("not_found")
    _lock(user.pk)
    _sync(user.pk)
    if _of(user.pk, S.SCHEDULED):
        raise ApiError("period_already_scheduled")
    by, old = By(C, user.pk), _of(user.pk, S.PENDING)
    if old and not from_balance and (old.plan_id, old.price) == (plan.pk, plan.price):
        return old
    if old:
        move(old, S.CANCELLED, by, "boshqa tanlov")
    sub = Subscription.objects.create(user=user, plan=plan, name=plan.name, price=plan.price, days=plan.days, slide_limit=plan.slide_limit, includes_premium=plan.includes_premium, from_balance=from_balance)
    if from_balance:
        balance.change(user.pk, -sub.price, balance.Kind.PLAN, subscription=sub)
        sub.decided_at = timezone.now()
        _begin(sub, by)
    else:
        transaction.on_commit(lambda: notify_subscription.delay(sub.pk), robust=True)
    return sub


def _locked(pk: int) -> Subscription:
    user_id = Subscription.objects.values_list("user_id", flat=True).get(pk=pk)
    _lock(user_id)
    return Subscription.objects.select_for_update(of=("self",)).select_related("user").get(pk=pk)


@transaction.atomic
def confirm(pk: int, op: Operator) -> Subscription:
    sub = _locked(pk)
    if sub.status != S.PENDING:
        raise ApiError("invalid_transition")
    sub.operator, sub.decided_at = op, timezone.now()
    _begin(sub, By(OP, op.telegram_id))
    return sub


@transaction.atomic
def reject(pk: int, op: Operator, reason: str) -> Subscription:
    sub = _locked(pk)
    sub.operator, sub.decided_at, sub.reject_reason = op, timezone.now(), reason[:300]
    move(sub, S.REJECTED, By(OP, op.telegram_id), reason)
    tell(sub, "sub_no")
    return sub


@transaction.atomic
def cancel_request(pk: int) -> None:
    sub = _locked(pk)
    move(sub, S.CANCELLED, By(C, sub.user_id))


@transaction.atomic
def start_now(pk: int) -> Subscription:
    """The rest of the old period is lost; the app says so before asking."""
    sub, by = _locked(pk), None
    by = By(C, sub.user_id)
    if sub.status != S.SCHEDULED:
        raise ApiError("invalid_transition")
    active = _sync(sub.user_id)
    if active and active.pk != sub.pk:
        active.ends_at = timezone.now()
        move(active, S.ENDED, by, "yangi davr hozir boshlandi")
    sub.refresh_from_db()
    if sub.status == S.SCHEDULED:
        _start(sub, timezone.now(), by)
    tell(sub, "sub_on")
    return sub


def refundable(sub: Subscription) -> bool:
    return sub.status == S.SCHEDULED or (sub.status == S.ACTIVE and not sub.reserved and not sub.committed and timezone.now() - sub.starts_at <= REFUND_WINDOW)


@transaction.atomic
def refund(pk: int, op: Operator | None = None) -> Subscription:
    """Nothing used within a day, or not started yet: the whole price goes back to the balance."""
    sub = _locked(pk)
    if not refundable(sub):
        raise ApiError("invalid_transition")
    was_active = sub.status == S.ACTIVE
    move(sub, S.REFUNDED, By(OP, op.telegram_id) if op else By(C, sub.user_id))
    balance.change(sub.user_id, sub.price, balance.Kind.REFUND, subscription=sub, operator=op)
    if was_active and (following := _of(sub.user_id, S.SCHEDULED)):
        _start(following, timezone.now(), SYSTEM)
    tell(sub, "sub_back")
    return sub


@transaction.atomic
def adjust(pk: int, slides: int, days: int, reason: str) -> Subscription:
    """Superadmin only, always with a reason."""
    sub = _locked(pk)
    if sub.status != S.ACTIVE or not reason.strip():
        raise ApiError("invalid_transition")
    if slides:
        sub.granted += slides
        UsageEntry.objects.create(subscription=sub, kind=K.GRANT, amount=slides, reason=reason)
    if days:
        sub.ends_at += timedelta(days=days)
        Subscription.objects.filter(user=sub.user_id, status=S.SCHEDULED).update(starts_at=sub.ends_at, ends_at=F("ends_at") + timedelta(days=days))
        SubscriptionLog.objects.create(subscription=sub, from_status=sub.status, to_status=sub.status, actor_type=OP, reason=f"+{days} kun: {reason}"[:300])
    sub.save()
    return sub


def expire_requests() -> None:
    for pk in Subscription.objects.filter(status=S.PENDING, created_at__lte=timezone.now() - REQUEST_WINDOW).values_list("pk", flat=True):
        with transaction.atomic():
            sub = _locked(pk)
            if sub.status == S.PENDING:
                move(sub, S.EXPIRED, SYSTEM, "48 soat to'lanmadi")


# ── slides ───────────────────────────────────────────────────────────────

@dataclass(frozen=True)
class Cover:
    """Whether a deck fits the plan: `why` is empty, "limit" or "theme"."""

    sub: Subscription
    why: str

    @property
    def fits(self) -> bool:
        return not self.why


def cover(user: Customer, slides: int, tier: str) -> Cover | None:
    if tier not in Tier.values:
        return None  # a coursework is never part of a plan
    sub = current(user)
    if not sub:
        return None
    return Cover(sub, "theme" if tier == Tier.PREMIUM and not sub.includes_premium else "limit" if slides > sub.remaining else "")


def reserve(order: Order) -> None:
    """Inside the checkout transaction, with the order and the customer locked."""
    sub = _of(order.user_id, S.ACTIVE)
    if not sub or sub.remaining < order.slides_count:
        raise ApiError("limit_exceeded")
    if Order.objects.filter(user=order.user_id, subscription__isnull=False, status__in=[Status.QUEUED, Status.GENERATING]).count() >= IN_QUEUE:
        raise ApiError("too_many_queued")
    sub.reserved += order.slides_count
    sub.save()
    UsageEntry.objects.create(subscription=sub, order=order, kind=K.RESERVE, amount=order.slides_count)
    order.subscription = sub


def commit(order: Order) -> None:
    """The file is ready. A free repeat of the same order costs nothing more."""
    if not order.subscription_id or order.usage.filter(kind=K.COMMIT).exists():
        return
    _lock(order.user_id)
    sub = Subscription.objects.select_for_update().get(pk=order.subscription_id)
    sub.reserved, sub.committed = sub.reserved - order.slides_count, sub.committed + order.slides_count
    sub.save()
    UsageEntry.objects.create(subscription=sub, order=order, kind=K.COMMIT, amount=order.slides_count)


def give_back(order: Order) -> bool:
    """Undo a reservation, or a commit when the ready file was not good enough. If that period is already over,
    the slides would be useless, so their price goes to the balance. Returns True in that case."""
    n = order.slides_count
    _lock(order.user_id)
    _sync(order.user_id)
    sub = Subscription.objects.select_for_update().get(pk=order.subscription_id)
    if order.usage.filter(kind=K.COMMIT).exists():
        sub.committed, kind = sub.committed - n, K.RETURN
    else:
        sub.reserved, kind = sub.reserved - n, K.RELEASE
    sub.save()
    UsageEntry.objects.create(subscription=sub, order=order, kind=kind, amount=n)
    if sub.status == S.ACTIVE:
        return False
    balance.change(order.user_id, math.ceil(sub.price * n / sub.slide_limit), balance.Kind.REFUND, order=order)
    return True


def mismatches() -> list[str]:
    """The stored counters against the sum of the journal."""
    def total(kind):
        return Sum("entries__amount", filter=Q(entries__kind=kind), default=0)

    rows = Subscription.objects.annotate(r=total("reserve"), c=total("commit"), x=total("release"), b=total("return"), g=total("grant"))
    return [s.code for s in rows if (s.reserved, s.committed, s.granted) != (s.r - s.c - s.x, s.c - s.b, s.g)]


# ── what the customer sees ───────────────────────────────────────────────

def forget(user: Customer) -> None:
    """The account is being deleted; the customer is locked. A period that has not begun is money, so it is handed back first."""
    _sync(user.pk)
    if _of(user.pk, S.SCHEDULED):
        raise ApiError("balance_left")
    if old := _of(user.pk, S.PENDING):
        move(old, S.CANCELLED, By(C, user.pk))
    if sub := _of(user.pk, S.ACTIVE):
        move(sub, S.ENDED, By(C, user.pk), "hisob o'chirildi")


def payment(sub: Subscription) -> dict:
    from .services import money

    admin = SiteSettings.load().admin_username
    text = f"Assalomu alaykum!\nMenga ⭐ {sub.name} obuna kerak: {sub.days} kun, {sub.slide_limit} ta slayd ({money(sub.price)} so'm).\n\n🆔 So'rov: {sub.code}"
    return {"admin_username": admin, "message": text, "url": f"https://t.me/{admin}?text={url_quote(text, safe='')}" if admin else ""}


# ── reminders ────────────────────────────────────────────────────────────

def due_reminders() -> list[tuple[Subscription, str]]:
    """Each one once in a period. The caller sends them only between 9:00 and 21:00."""
    now, out = timezone.now(), []
    paid_ahead = set(Subscription.objects.filter(status=S.SCHEDULED).values_list("user_id", flat=True))
    for sub in Subscription.objects.select_related("user").filter(Q(status=S.ACTIVE) | Q(status=S.ENDED, ends_at__gt=now - timedelta(days=2))):
        left, what = sub.ends_at - now, None
        if sub.status == S.ENDED:
            goes_on = Subscription.objects.filter(user=sub.user_id, status__in=[S.ACTIVE, S.SCHEDULED]).exists()
            what = None if goes_on or not sub.user.chat_id else "sub_ended"
        elif sub.remaining == 0:
            what = "sub_empty"
        elif sub.user_id not in paid_ahead and left <= timedelta(days=1):
            what = "sub_1"
        elif sub.user_id not in paid_ahead and left <= timedelta(days=3) and "sub_1" not in sub.told:
            what = "sub_3"
        elif sub.remaining <= sub.limit * 0.2:
            what = "sub_80"
        if what and what not in sub.told and sub.user.usage_reminders:
            out.append((sub, what))
    return out
