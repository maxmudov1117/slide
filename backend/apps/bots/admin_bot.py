"""The operator's whole working day. Every tap checks the operator list again."""

import re
from datetime import timedelta

from django.core.cache import cache
from django.db.models import Count, Q, Sum
from django.utils import timezone

from apps.accounts.errors import ApiError
from apps.accounts.models import Operator, SiteSettings
from apps.orders import balance, services, subscriptions
from apps.orders.models import Actor, Order, Payment, Status, StatusLog, Subscription, TopUp
from apps.orders.services import money
from apps.orders.transitions import By

from . import cards
from .cards import REASONS, b
from .client import admin_bot

NUMBER = re.compile(r"^(?:(?:SL|KI)-?)?(\d{3,9})$", re.I)
SUB = re.compile(r"^OB-?(\d{4,9})$", re.I)
ASK = 600  # seconds an operator has to type a reason


def operator(user: dict) -> Operator | None:
    return Operator.objects.filter(telegram_id=user.get("id"), is_active=True).first()


def allowed_chat(chat: dict) -> bool:
    return chat["type"] == "private" or chat["id"] == SiteSettings.load().operator_chat_id


def handle(update: dict) -> None:
    if q := update.get("callback_query"):
        op, chat = operator(q["from"]), q.get("message", {}).get("chat")
        if not op or not chat or not allowed_chat(chat):
            admin_bot().answer(q["id"], "Ruxsat yo‘q", alert=True)
            return
        tap(q, op)
    elif (m := update.get("message")) and m.get("text") and "from" in m:
        op = operator(m["from"])
        if op and allowed_chat(m["chat"]):
            message(m, op)


def message(m: dict, op: Operator) -> None:
    chat, words = m["chat"]["id"], m["text"].strip()
    ask = cache.get(f"reason:{chat}:{op.telegram_id}")
    if ask and not words.startswith("/"):
        cache.delete(f"reason:{chat}:{op.telegram_id}")
        try:
            admin_bot().send(chat, f"{services.reject(ask, op, words).code} rad etildi.")
        except ApiError:
            admin_bot().send(chat, late(ask))
        return
    command = words.split("@")[0].split()[0].lower()
    if command == "/kutilmoqda":
        for top in TopUp.objects.select_related("user").filter(status="pending").order_by("id")[:10]:
            admin_bot().send(chat, cards.topup_text(top), cards.topup_buttons(top))
        for sub in Subscription.objects.select_related("user").filter(status="pending").order_by("id")[:10]:
            admin_bot().send(chat, cards.sub_text(sub), cards.sub_buttons(sub))
        listing(chat, Order.objects.filter(status=Status.AWAITING_PAYMENT).order_by("awaiting_since"), "To‘lov kutayotgan buyurtma yo‘q.")
    elif command == "/xatolar":
        listing(chat, Order.objects.filter(status=Status.FAILED).order_by("updated_at"), "Xato buyurtma yo‘q.")
    elif command == "/tekshiruv":
        listing(chat, Order.objects.filter(status=Status.REVIEW).order_by("updated_at"), "Tekshiruvni kutayotgan kurs ishi yo‘q.")
    elif command == "/obunalar":
        admin_bot().send(chat, plans_now())
    elif n := SUB.match(words):
        sub = Subscription.objects.select_related("user", "operator").filter(pk=int(n[1]) - 1000).first()
        admin_bot().send(chat, cards.sub_text(sub), cards.sub_buttons(sub)) if sub else admin_bot().send(chat, f"OB-{n[1]} topilmadi.")
    elif command == "/bugun":
        admin_bot().send(chat, today())
    elif n := NUMBER.match(words):
        o = Order.objects.select_related("user", "theme").filter(number=int(n[1])).first()
        cards.show(o, chat) if o else admin_bot().send(chat, f"{n[1]} raqamli buyurtma topilmadi.")
    elif m["chat"]["type"] == "private":
        admin_bot().send(chat, "/kutilmoqda — to‘lov kutayotganlar\n/xatolar — tayyor bo‘lmaganlar\n/tekshiruv — ko‘rilishi kerak kurs ishlari\n/obunalar — obunalar\n/bugun — bugungi hisob\n\nBuyurtmani ochish uchun raqamini yozing: SL-1042")


def listing(chat: int, orders, nothing: str) -> None:
    total = orders.count()
    if not total:
        admin_bot().send(chat, nothing)
    for o in orders.select_related("user", "theme")[:10]:
        cards.show(o, chat)
    if total > 10:
        admin_bot().send(chat, f"Yana {total - 10} ta bor. Yuqoridagilarni tugatib, buyruqni qayta yuboring.")


def today() -> str:
    start = timezone.localtime().replace(hour=0, minute=0, second=0, microsecond=0)
    p = Payment.objects.filter(decided_at__gte=start, operator__isnull=False).exclude(provider="balance").aggregate(
        n=Count("pk", filter=Q(status__in=["confirmed", "refunded"])), s=Sum("amount", filter=Q(status="confirmed")), back=Count("pk", filter=Q(status="refunded")))
    added = TopUp.objects.filter(status="confirmed", decided_at__gte=start).aggregate(s=Sum("amount"))["s"] or 0
    plans = Subscription.objects.filter(decided_at__gte=start, operator__isnull=False, status__in=["active", "scheduled", "ended"]).aggregate(s=Sum("price"))["s"] or 0
    log = StatusLog.objects.filter(created_at__gte=start)
    return (f"Bugun, {timezone.localtime():%d.%m.%Y}\n\nBuyurtmalar: {log.filter(from_status=Status.OUTLINE_READY, to_status=Status.AWAITING_PAYMENT).count()}\nTasdiqlangan: {p['n']}\n"
            f"Tushum: {money(p['s'] or 0)} so‘m\nBalansga tushdi: {money(added)} so‘m\nObuna: {money(plans)} so‘m\nTayyor: {log.filter(to_status=Status.DONE).count()}\nXato: {log.filter(to_status=Status.FAILED).count()}\nQaytarilgan: {p['back']}")


def late(pk: int) -> str:
    o = Order.objects.get(pk=pk)
    last = o.log.filter(actor_type=Actor.OPERATOR).last()
    if last and last.to_status in (Status.QUEUED, Status.DONE):
        return "Allaqachon tasdiqlangan"
    return f"Bu amal endi mumkin emas. Holat: {Status(o.status).label}"


def plans_now() -> str:
    subs, now = Subscription.objects.select_related("user"), timezone.now()
    active, soon = subs.filter(status="active", ends_at__gt=now), subs.filter(status="active", ends_at__gt=now, ends_at__lte=now + timedelta(days=3)).order_by("ends_at")
    lines = [f"Faol: {active.count()}", f"Tasdiq kutmoqda: {subs.filter(status='pending').count()}", f"3 kunda tugaydi: {soon.count()}"]
    return "\n".join(lines + [f"• {s.code}, {s.user.first_name or 'Mijoz'}, {cards.local(s.ends_at)}, {s.remaining}/{s.limit}" for s in soon[:20]])


def tap_sub(q: dict, op: Operator, action: str, pk: str, arg: str) -> None:
    bot, chat, msg = admin_bot(), q["message"]["chat"]["id"], q["message"]["message_id"]
    rows = Subscription.objects.select_related("user", "operator")
    sub = rows.filter(pk=int(pk)).first() if pk.isdigit() else None
    if not sub:
        bot.answer(q["id"], "Obuna topilmadi", alert=True)
        return
    text, back, note, alert = cards.sub_text(sub), b("← Orqaga", f"ub:{sub.pk}"), "", False
    try:
        if action == "uc":
            bot.edit(chat, msg, f"{text}\n\n{money(sub.price)} so‘m hisobga tushdimi?", [[b("Ha, tushdi", f"uy:{sub.pk}"), back]])
        elif action == "ur":
            bot.edit(chat, msg, f"{text}\n\nSababini tanlang:", [[b(v, f"un:{sub.pk}:{k}")] for k, v in REASONS.items()] + [[back]])
        elif action == "uz":
            bot.edit(chat, msg, f"{text}\n\n{money(sub.price)} so‘m mijoz balansiga qaytarilsinmi?", [[b("Ha, qaytarilsin", f"uq:{sub.pk}"), back]])
        elif action == "uy":
            subscriptions.confirm(sub.pk, op)
            note = "Obuna yoqildi"
        elif action == "un" and arg in REASONS:
            subscriptions.reject(sub.pk, op, REASONS[arg])
            note = "Rad etildi"
        elif action == "uq":
            subscriptions.refund(sub.pk, op)
            note = "Balansga qaytarildi"
    except ApiError:
        sub.refresh_from_db()
        note, alert = "Allaqachon tasdiqlangan" if action == "uy" and sub.status in ("active", "scheduled", "ended") else "Bu amal endi mumkin emas", True
    if note or action == "ub":
        sub = rows.get(pk=sub.pk)
        bot.edit(chat, msg, cards.sub_text(sub), cards.sub_buttons(sub))
    bot.answer(q["id"], note, alert=alert)


def tap_topup(q: dict, op: Operator, action: str, pk: str, arg: str) -> None:
    bot, chat, msg = admin_bot(), q["message"]["chat"]["id"], q["message"]["message_id"]
    top = TopUp.objects.select_related("user", "operator").filter(pk=int(pk)).first() if pk.isdigit() else None
    if not top:
        bot.answer(q["id"], "So‘rov topilmadi", alert=True)
        return
    text, back, have = cards.topup_text(top), b("← Orqaga", f"tb:{top.pk}"), top.user.balance
    note, alert = "", False
    try:
        if action == "tc":
            bot.edit(chat, msg, f"{text}\n\n{money(top.amount)} so‘m hisobga tushdimi?", [[b("Ha, tushdi", f"ty:{top.pk}"), back]])
        elif action == "tr":
            bot.edit(chat, msg, f"{text}\n\nSababini tanlang:", [[b(v, f"tn:{top.pk}:{k}")] for k, v in REASONS.items()] + [[back]])
        elif action == "tw":
            bot.edit(chat, msg, f"{text}\n\nMijozga {money(have)} so‘mni bankda qaytardingizmi?", [[b("Ha, qaytardim", f"tp:{top.pk}:{have}"), back]])
        elif action == "ty":
            balance.confirm_topup(top.pk, op)
            note = "Balans to‘ldirildi"
        elif action == "tn" and arg in REASONS:
            balance.reject_topup(top.pk, op, REASONS[arg])
            note = "Rad etildi"
        elif action == "tp" and arg.isdigit():
            balance.pay_out(top.user_id, int(arg), op)
            note = "Balans nolga tushirildi"
    except ApiError:
        top.refresh_from_db()
        note, alert = "Allaqachon tasdiqlangan" if action == "ty" and top.status == "confirmed" else "Bu amal endi mumkin emas, kartani qayta ko‘ring", True
    if note or action == "tb":
        top = TopUp.objects.select_related("user", "operator").get(pk=top.pk)
        bot.edit(chat, msg, cards.topup_text(top), cards.topup_buttons(top))
    bot.answer(q["id"], note, alert=alert)


def tap(q: dict, op: Operator) -> None:
    action, _, rest = q["data"].partition(":")
    pk, _, arg = rest.partition(":")
    if action.startswith("t"):
        tap_topup(q, op, action, pk, arg)
        return
    if action.startswith("u"):
        tap_sub(q, op, action, pk, arg)
        return
    chat, msg = q["message"]["chat"]["id"], q["message"]["message_id"]
    o = Order.objects.select_related("user", "theme", "outline").filter(pk=int(pk)).first() if pk.isdigit() else None
    if not o:
        admin_bot().answer(q["id"], "Buyurtma topilmadi", alert=True)
        return
    bot, back = admin_bot(), b("← Orqaga", f"b:{o.pk}")
    note = ""
    try:
        if action == "c":
            bot.edit(chat, msg, f"{cards.text(o)}\n\n{money(o.price)} so‘m hisobga tushdimi?", [[b("Ha, tushdi", f"cy:{o.pk}"), back]])
        elif action == "cy":
            services.confirm(o.pk, op)
            note = "Tasdiqlandi"
        elif action == "r":
            bot.edit(chat, msg, f"{cards.text(o)}\n\nSababini tanlang:", [[b(v, f"rr:{o.pk}:{k}")] for k, v in REASONS.items()] + [[b("Boshqa sabab", f"ro:{o.pk}")], [back]])
        elif action == "rr" and arg in REASONS:
            services.reject(o.pk, op, REASONS[arg])
            note = "Rad etildi"
        elif action == "ro":
            cache.set(f"reason:{chat}:{op.telegram_id}", o.pk, ASK)
            bot.send(chat, f"{o.code}: rad etish sababini bitta xabarda yozing. Uni mijoz ko‘radi.")
        elif action == "x":
            services.rerun(o.pk, op)
            note = "Navbatga qo‘yildi"
        elif action == "m":
            bot.edit(chat, msg, f"{cards.text(o)}\n\n" + (f"{money(o.price)} so‘m mijoz balansiga qaytarilsinmi?" if balance.paid_from_balance(o) else f"{money(o.price)} so‘mni bankda qaytardingizmi?"), [[b("Ha, qaytarildi", f"my:{o.pk}"), back]])
        elif action == "my":
            services.refund(o.pk, op)
            note = "Belgilandi"
        elif action == "vy":
            services.approve(o.pk, op)
            note = "Mijozga yuborildi"
        elif action == "vn":
            services.unfit(o.pk, op)
            note = "Yaroqsiz deb belgilandi"
        elif action == "z":
            bot.edit(chat, msg, f"{cards.text(o)}\n\n{o.slides_count} ta slayd mijozga qaytarilsinmi? Buyurtma bekor bo‘ladi.", [[b("Ha, qaytarilsin", f"zy:{o.pk}"), back]])
        elif action == "zy":
            services.cancel(o.pk, services.by_operator(op), "operator slaydlarni qaytardi")
            note = "Slaydlar qaytdi"
        elif action == "s":
            services.reopen(o.pk, By(Actor.OPERATOR, op.telegram_id))
            note = "To‘lov qayta ochildi"
        elif action == "k":
            cards.show(o, chat)
        elif action == "p":
            u = o.user
            bot.send(chat, f"Mijoz: {u.first_name}{f' (@{u.username})' if u.username else ''}\nTelegram ID: {u.telegram_id or 'o‘chirilgan'}\nBuyurtmalari: {u.orders.exclude(number=None).count()}\nTo‘langan: {cards.paid_count(u)}\nBalansi: {money(u.balance)} so‘m\nBirinchi kirgan: {cards.local(u.created_at)}")
        elif action == "o":
            rows = "\n".join(f"{i}. {x['title']}" + (f"\n    {x['body']}" if x.get("body") else "") for i, x in enumerate(o.outline.items, 1))
            bot.send(chat, f"{o.code} rejasi\n\n{rows}")
    except ApiError:
        o.refresh_from_db()
        bot.edit(chat, msg, cards.text(o), cards.buttons(o))
        bot.answer(q["id"], late(o.pk), alert=True)
        return
    if note or action == "b":
        o.refresh_from_db()
        bot.edit(chat, msg, cards.text(o), cards.buttons(o))
    bot.answer(q["id"], note)
