"""Order cards in the admin bot. The numbers come from the order, never from the customer's message."""

import contextlib

from django.db import IntegrityError, transaction
from django.utils import timezone

from apps.accounts.models import Operator, SiteSettings
from apps.catalog.models import Tier
from apps.orders import subscriptions
from apps.orders.models import Actor, OperatorCard, Order, Payment, Status
from apps.orders.services import WORK_KIND, money

from .client import Blocked, admin_bot

ICON = {Status.AWAITING_PAYMENT: "🆕", Status.QUEUED: "✅", Status.GENERATING: "⚙️", Status.PREVIEW: "👁", Status.DONE: "📎", Status.FAILED: "⚠️", Status.REJECTED: "❌",
        Status.EXPIRED: "⌛️", Status.REFUNDED: "↩️", Status.CANCELLED: "↩️", Status.REVIEW: "📘", Status.OUTLINE_READY: "✏️"}
REASONS = {"none": "Pul tushmagan", "less": "Summa kam", "receipt": "Noto‘g‘ri chek"}


def b(text: str, data: str) -> dict:
    return {"text": text, "callback_data": data}


def local(dt) -> str:
    return f"{timezone.localtime(dt):%d.%m.%Y %H:%M}"


def price_text(o: Order) -> str:
    if o.subscription_id:
        return "obunadan"
    return "Bepul" if o.price == 0 else f"{money(o.price or 0)} so‘m"


def text(o: Order) -> str:
    u, premium = o.user, " (premium)" if o.theme and o.theme.tier == Tier.PREMIUM else ""
    who = f"{u.first_name or 'Mijoz'}{f' (@{u.username})' if u.username else ''}"
    lines = [f"{ICON.get(o.status, '•')} {o.code} · {price_text(o)}", f"Mijoz: {who}",
             f"{WORK_KIND[o.work['kind']]}: {o.slides_count} bet, {o.output_format.upper()}" if o.is_work else f"Slayd: {o.slides_count} ta, {o.output_format.upper()}, {o.theme.name if o.theme else ''}{premium}", f"Fan: {o.subject}", f"Mavzu: {o.topic}", f"Yaratildi: {local(o.created_at)}"]
    if o.status == Status.AWAITING_PAYMENT and o.preview_pages:
        lines += ["", "Slaydlar tayyor, mijoz ko‘rgan. Tasdiqlansa, fayl darrov ochiladi."]
    if o.status != Status.AWAITING_PAYMENT:
        lines += ["", f"Holat: {Status(o.status).label}"]
    last = o.log.filter(actor_type=Actor.OPERATOR).last()
    if last:
        name = Operator.objects.filter(telegram_id=last.actor_id).values_list("name", flat=True).first() or "operator"
        lines.append(f"{Status(last.to_status).label}: {name}, {local(last.created_at)}" + (f". {last.reason}" if last.reason else ""))
    return "\n".join(lines)


def buttons(o: Order) -> list[list[dict]]:
    k, more = o.pk, [b("Mijoz profili", f"p:{o.pk}"), b("Rejani ko‘rish", f"o:{o.pk}")]
    back = [b("Pul qaytarildi", f"m:{k}")] if o.price else [b("Slaydlarni qaytarish", f"z:{k}")] if o.subscription_id else []
    return {
        Status.AWAITING_PAYMENT: [[b("Tasdiqlash", f"c:{k}"), b("Rad etish", f"r:{k}")], more],
        Status.REJECTED: [[b("To‘lovni qayta ochish", f"s:{k}")], more], Status.EXPIRED: [[b("To‘lovni qayta ochish", f"s:{k}")], more],
        Status.REVIEW: [[b("Yuborish", f"vy:{k}")], [b("Qaytadan yozdirish", f"x:{k}"), b("Yaroqsiz", f"vn:{k}")], more],
        Status.FAILED: [[b("Qayta ishga tushirish", f"x:{k}"), *back], more],
        Status.DONE: [[b("Bepul qayta tayyorlash", f"x:{k}"), *back], more],
    }.get(o.status, [more])


def show(o: Order, chat: int) -> None:
    m = admin_bot().send(chat, text(o), buttons(o))
    if m:
        with contextlib.suppress(IntegrityError), transaction.atomic():
            OperatorCard.objects.create(order=o, chat_id=chat, message_id=m["message_id"])


def sub_text(sub) -> str:
    u, now = sub.user, subscriptions.current(sub.user)
    icon = {"pending": "⭐", "rejected": "❌", "refunded": "↩️"}.get(sub.status, "✅" if sub.status in ("active", "scheduled") else "•")
    lines = [f"{icon} {sub.code} · {sub.name} · {money(sub.price)} so‘m", f"Mijoz: {u.first_name or 'Mijoz'}{f' (@{u.username})' if u.username else ''}", f"{sub.days} kun, {sub.slide_limit} ta slayd"]
    if sub.status == "pending":
        lines += [f"Turi: uzaytirish, {local(now.ends_at)} dan", f"Joriy davr: {now.name}, {now.remaining}/{now.limit} qoldi"] if now else ["Turi: yangi obuna"]
    else:
        lines += ["", f"Holat: {sub.get_status_display()}"]
        if sub.starts_at:
            lines += [f"{local(sub.starts_at)} – {local(sub.ends_at)}", f"Qoldi: {sub.remaining}/{sub.limit}"]
        if sub.operator:
            lines.append(f"{sub.operator.name}, {local(sub.decided_at)}" + (f". {sub.reject_reason}" if sub.reject_reason else ""))
    return "\n".join(lines)


def sub_buttons(sub) -> list[list[dict]]:
    if sub.status == "pending":
        return [[b("Tasdiqlash", f"uc:{sub.pk}"), b("Rad etish", f"ur:{sub.pk}")]]
    return [[b("Pulni balansga qaytarish", f"uz:{sub.pk}")]] if subscriptions.refundable(sub) else []


def post_sub(sub, head: str = "") -> None:
    if sub.status != "pending":
        return
    for chat in chats():
        with contextlib.suppress(Blocked):
            admin_bot().send(chat, head + sub_text(sub), sub_buttons(sub))


def topup_text(top) -> str:
    u = top.user
    icon = {"pending": "💰", "confirmed": "✅", "rejected": "❌"}.get(top.status, "•")
    lines = [f"{icon} {top.code} · {money(top.amount)} so‘m", "Balans to‘ldirish", f"Mijoz: {u.first_name or 'Mijoz'}{f' (@{u.username})' if u.username else ''}", f"Balansida: {money(u.balance)} so‘m", f"Yaratildi: {local(top.created_at)}"]
    if top.status != "pending":
        lines += ["", f"{top.get_status_display()}" + (f": {top.operator.name}, {local(top.decided_at)}" if top.operator else "") + (f". {top.reject_reason}" if top.reject_reason else "")]
    return "\n".join(lines)


def topup_buttons(top) -> list[list[dict]]:
    if top.status == "pending":
        return [[b("Tasdiqlash", f"tc:{top.pk}"), b("Rad etish", f"tr:{top.pk}")]]
    return [[b("Balansni mijozga qaytarish", f"tw:{top.pk}")]] if top.user.balance else []


def post_topup(top, head: str = "") -> None:
    if top.status != "pending":
        return
    for chat in chats():
        with contextlib.suppress(Blocked):
            admin_bot().send(chat, head + topup_text(top), topup_buttons(top))


def chats() -> list[int]:
    group = SiteSettings.load().operator_chat_id
    return [group] if group else list(Operator.objects.filter(is_active=True, telegram_id__gt=0).values_list("telegram_id", flat=True))


def post(o: Order) -> None:
    if o.status != Status.AWAITING_PAYMENT and not (o.status == Status.FAILED and o.price == 0):
        return
    done = set(o.cards.values_list("chat_id", flat=True))
    refresh(o)
    for chat in chats():
        if chat in done and o.payments.count() <= 1 and not (o.preview_pages and o.log.filter(to_status=Status.FAILED).exists()):
            continue  # this task ran before
        with contextlib.suppress(Blocked):
            show(o, chat)


def post_review(o: Order) -> None:
    """The finished coursework with its card: the operator reads it and presses "Yuborish"."""
    from apps.orders import storage

    file = storage.current_file(o, "docx")
    if o.status != Status.REVIEW or not file:
        return
    for chat in chats():
        with contextlib.suppress(Blocked):
            admin_bot().call("sendDocument", files={"document": (storage.filename(o, "docx"), storage.read(file))}, chat_id=chat, caption=f"{o.code}: yuborishdan oldin ko‘rib chiqing")
            show(o, chat)


def refresh(o: Order) -> None:
    for c in o.cards.all():
        with contextlib.suppress(Blocked):
            admin_bot().edit(c.chat_id, c.message_id, text(o), buttons(o))


def remind(o: Order) -> None:
    for chat in chats():
        with contextlib.suppress(Blocked):
            admin_bot().send(chat, f"⏰ {o.code} 15 daqiqadan beri to‘lov tasdig‘ini kutmoqda ({money(o.price)} so‘m).", [[b("Kartani ochish", f"k:{o.pk}")]])


def paid_count(customer) -> int:
    return Payment.objects.filter(order__user=customer, status__in=[Payment.State.CONFIRMED, Payment.State.REFUNDED]).count()
