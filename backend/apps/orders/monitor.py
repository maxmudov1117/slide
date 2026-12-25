"""Spending limit and alerts for the superadmin (TZ 12)."""

from datetime import timedelta

from django.core.cache import cache
from django.db.models import Sum
from django.utils import timezone

from apps.accounts.models import SiteSettings
from apps.bots.client import admin_bot

from . import subscriptions
from .models import AiCall, GenerationJob, Order, Status


def spent_today() -> float:
    start = timezone.localtime().replace(hour=0, minute=0, second=0, microsecond=0)
    return float(AiCall.objects.filter(created_at__gte=start).aggregate(s=Sum("cost"))["s"] or 0)


def ai_budget_left() -> bool:
    """At 100% new outlines stop; paid orders never ask this question."""
    return spent_today() < float(SiteSettings.load().daily_ai_limit_usd)


def problems() -> dict[str, str]:
    now, s, found = timezone.now(), SiteSettings.load(), {}
    waiting = Order.objects.filter(status=Status.QUEUED, queued_at__lt=now - timedelta(minutes=10)).count()
    if waiting:
        found["queue"] = f"⏳ {waiting} ta buyurtma navbatda 10 daqiqadan ortiq kutmoqda."
    broken = GenerationJob.objects.filter(status=GenerationJob.State.FAILED, finished_at__gt=now - timedelta(hours=1)).count()
    if broken >= 3:
        found["errors"] = f"⚠️ Oxirgi bir soatda {broken} ta generatsiya xato bilan tugadi."
    spent, limit = spent_today(), float(s.daily_ai_limit_usd)
    if spent >= limit:
        found["budget_100"] = f"🛑 Kunlik AI chegarasi tugadi: ${spent:.2f} / ${limit:.2f}. Yangi rejalar to‘xtadi, to‘langan buyurtmalar davom etadi."
    elif spent >= limit * 0.8:
        found["budget_80"] = f"⚠️ AI xarajati chegaraning 80% idan oshdi: ${spent:.2f} / ${limit:.2f}."
    old = Order.objects.filter(status=Status.REVIEW, updated_at__lt=now - timedelta(hours=12)).count()
    if old:
        found["review"] = f"📘 {old} ta kurs ishi 12 soatdan beri tekshiruvni kutmoqda: /tekshiruv"
    if wrong := subscriptions.mismatches():
        found["plans"] = f"⚠️ Obuna limiti jurnalga to‘g‘ri kelmayapti: {', '.join(wrong[:5])}"
    if not s.last_backup_at or now - s.last_backup_at > timedelta(hours=26):
        found["backup"] = "⚠️ Oxirgi 26 soatda bazadan zaxira nusxa olinmadi."
    return found


def alert() -> None:
    chat = SiteSettings.load().alert_chat_id
    if not chat:
        return
    for key, text in problems().items():
        if cache.add(f"alert:{key}", 1, 6 * 3600 if key != "queue" else 1800):
            admin_bot().send(chat, text)
