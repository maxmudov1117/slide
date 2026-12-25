"""Numbers of the panel. Only real money counts as income: an order or a plan paid from the balance was already counted at the top-up."""

from collections import defaultdict
from datetime import date, datetime, timedelta
from decimal import Decimal

from django.conf import settings
from django.db.models import Count, F, Q, Sum
from django.db.models.functions import TruncDate
from django.utils import timezone

from apps.accounts.models import Customer, Operator, SiteSettings
from apps.orders.models import Actor, AiCall, BalanceEntry, Order, Payment, Status, StatusLog, Subscription, TopUp
from apps.orders.monitor import problems

PAID_PLANS = ("active", "scheduled", "ended", "refunded")


def midnight(day: date) -> datetime:
    return timezone.make_aware(datetime.combine(day, datetime.min.time()))


def _by_day(rows, when: str, value: str) -> dict:
    return {r["day"]: r["s"] or 0 for r in rows.annotate(day=TruncDate(when)).values("day").order_by("day").annotate(s=Sum(value))}


def money(first: date, last: date) -> dict:
    """Per day and in total, both days included. The confirmation is read from the journal, because a refund rewrites the payment's date."""
    span = (midnight(first), midnight(last + timedelta(days=1)))

    def within(field):
        return {f"{field}__gte": span[0], f"{field}__lt": span[1]}

    parts = {
        "orders": _by_day(StatusLog.objects.filter(from_status=Status.AWAITING_PAYMENT, to_status__in=[Status.QUEUED, Status.DONE], actor_type=Actor.OPERATOR, **within("created_at")), "created_at", "order__price"),
        "topups": _by_day(TopUp.objects.filter(status="confirmed", **within("decided_at")), "decided_at", "amount"),
        "plans": _by_day(Subscription.objects.filter(status__in=PAID_PLANS, from_balance=False, operator__isnull=False, **within("decided_at")), "decided_at", "price"),
        "refunds": _by_day(Payment.objects.filter(status="refunded", **within("decided_at")).exclude(provider="balance"), "decided_at", "amount"),
        "payouts": _by_day(BalanceEntry.objects.filter(kind="payout", **within("created_at")).annotate(out=-F("amount")), "created_at", "out"),
        "ai": _by_day(AiCall.objects.filter(**within("created_at")), "created_at", "cost"),
    }
    rows = []
    for n in range((last - first).days + 1):
        day = first + timedelta(days=n)
        r = {k: v.get(day, 0) for k, v in parts.items()}
        rows.append({"day": day, **r, "income": r["orders"] + r["topups"] + r["plans"], "back": r["refunds"] + r["payouts"]})
    total = defaultdict(int)
    for r in rows:
        for k, v in r.items():
            if k != "day":
                total[k] += v
    total["net"] = total["income"] - total["back"]
    rate = SiteSettings.load().usd_rate
    total["ai_sum"] = round(total["ai"] * Decimal(rate)) if rate else None
    total["left"] = total["net"] - total["ai_sum"] if rate else None
    return {"rows": rows, "total": dict(total)}


def today() -> dict:
    day = timezone.localdate()
    start = midnight(day)
    log = StatusLog.objects.filter(created_at__gte=start)
    new = Customer.objects.filter(created_at__gte=start)
    paid = Q(orders__payments__status="confirmed") | Q(topups__status="confirmed") | Q(subscriptions__status__in=PAID_PLANS)
    return {
        "money": money(day, day)["total"],
        "orders": log.filter(from_status=Status.OUTLINE_READY, to_status__in=[Status.AWAITING_PAYMENT, Status.QUEUED]).values("order").distinct().count(),
        "done": log.filter(to_status=Status.DONE).values("order").distinct().count(),
        "limit": SiteSettings.load().daily_ai_limit_usd,
        "customers": new.count(),
        "paying": new.filter(paid).distinct().count(),
        "waiting": waiting(),
        "notes": notes(),
        "last": Order.objects.exclude(number=None).select_related("user", "theme").order_by("-number")[:8],
    }


def waiting() -> list[dict]:
    n = {r["status"]: r["n"] for r in Order.objects.order_by().values("status").annotate(n=Count("pk"))}
    orders = "admin:orders_order_changelist"
    rows = [
        ("clock", "To‘lov tasdig‘i", n.get(Status.AWAITING_PAYMENT, 0), orders, Status.AWAITING_PAYMENT, "wait"),
        ("wallet", "Balans to‘ldirish so‘rovi", TopUp.objects.filter(status="pending").count(), "admin:orders_topup_changelist", "pending", "wait"),
        ("star", "Obuna so‘rovi", Subscription.objects.filter(status="pending").count(), "admin:orders_subscription_changelist", "pending", "wait"),
        ("eye", "Ko‘riladigan kurs ishi", n.get(Status.REVIEW, 0), orders, Status.REVIEW, "wait"),
        ("alert", "Tayyor bo‘lmagan buyurtma", n.get(Status.FAILED, 0), orders, Status.FAILED, "bad"),
    ]
    return [{"icon": i, "label": t, "n": c, "url": u, "status": str(s), "tone": tone} for i, t, c, u, s, tone in rows if c]


def notes() -> list[str]:
    """What is broken now and what is not set up yet."""
    s = SiteSettings.load()
    found = [text.split(" ", 1)[1] for key, text in problems().items() if key != "review"]  # without the emoji; the list above already has the reviews
    if settings.AI_PROVIDER == "demo":
        found.append("AI hali ulanmagan: matnlar namuna.")
    if not settings.CUSTOMER_BOT_TOKEN or not settings.ADMIN_BOT_TOKEN:
        found.append("Bot tokenlari kiritilmagan: xabar va kartalar yuborilmaydi.")
    if not Operator.objects.filter(is_active=True, telegram_id__gt=0).exists():
        found.append("Operator qo‘shilmagan: to‘lovni tasdiqlaydigan odam yo‘q.")
    if not s.admin_username:
        found.append("To‘lov qabul qiladigan admin username’i yozilmagan.")
    return found
