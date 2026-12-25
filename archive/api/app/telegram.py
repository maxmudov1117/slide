"""Outgoing Telegram messages. Failures are logged, never raised into the caller's work."""

import json
import logging

import httpx

from .config import get_settings
from .models import Order, User

log = logging.getLogger("yopdim.telegram")

T = {
    "uz": {
        "ready": "✅ «{topic}» tayyor!",
        "failed": "Taqdimotni yaratishda xatolik bo‘ldi. Kreditingiz qaytarildi, qayta urinib ko‘ring.",
        "review": "Chekingiz qabul qilindi. Tekshirish odatda 15 daqiqa oladi (08:00–23:00).",
        "approved": "✅ To‘lov tasdiqlandi. Balansingizga {n} ta qo‘shildi.",
        "rejected": "Chek tasdiqlanmadi: {reason}. Chekni qayta yuborishingiz mumkin.",
        "referral": "🎁 Do‘stingiz birinchi taqdimotini yaratdi. Sizga 1 ta bepul taqdimot qo‘shildi!",
        "open": "Ilovani ochish",
        "reasons": {"not_received": "pul kartaga tushmagan", "wrong_amount": "summa mos kelmadi",
                    "unreadable": "chek o‘qilmaydi", "other": "yordam uchun /paysupport yozing"},
    },
    "ru": {
        "ready": "✅ «{topic}» готово!",
        "failed": "Не удалось создать презентацию. Кредит возвращён, попробуйте ещё раз.",
        "review": "Чек получен. Проверка обычно занимает 15 минут (08:00–23:00).",
        "approved": "✅ Оплата подтверждена. На баланс добавлено: {n}.",
        "rejected": "Чек не подтверждён: {reason}. Вы можете отправить чек ещё раз.",
        "referral": "🎁 Ваш друг создал первую презентацию. Вам начислена 1 бесплатная презентация!",
        "open": "Открыть приложение",
        "reasons": {"not_received": "деньги не поступили на карту", "wrong_amount": "сумма не совпадает",
                    "unreadable": "чек не читается", "other": "напишите /paysupport"},
    },
}


def call(method: str, data: dict, files: dict | None = None) -> dict | None:
    token = get_settings().bot_token
    if not token:
        return None
    try:
        with httpx.Client(timeout=30) as c:
            r = c.post(f"https://api.telegram.org/bot{token}/{method}", data=data, files=files)
        body = r.json()
        if body.get("ok"):
            return body
        log.warning("%s refused: %s", method, body.get("error_code"))
    except (httpx.HTTPError, ValueError) as e:
        # str(e) may contain the URL with the token, so only the type is logged.
        log.warning("%s failed: %s", method, type(e).__name__)
    return None


def notify(user: User, key: str, button: bool = False, **kw) -> None:
    if not user.telegram_id:
        return
    t = T[user.lang if user.lang in T else "uz"]
    if "reason" in kw:
        kw["reason"] = t["reasons"][kw["reason"]]
    data = {"chat_id": user.telegram_id, "text": t[key].format(**kw)}
    if button and get_settings().webapp_url.startswith("https://"):
        data["reply_markup"] = json.dumps(
            {"inline_keyboard": [[{"text": t["open"], "web_app": {"url": get_settings().webapp_url}}]]})
    call("sendMessage", data)


def send_file(user: User, name: str, data: bytes) -> bool:
    return bool(user.telegram_id and call("sendDocument", {"chat_id": user.telegram_id}, {"document": (name, data)}))


def send_receipt(order: Order, user: User, paid_before: int) -> bool:
    s = get_settings()
    if not (s.bot_token and s.admin_ids):
        return False
    data = (s.data_dir / "receipts" / order.receipt_file).read_bytes()
    who = f"{user.name} (@{user.username})" if user.username else user.name
    names = {"one": "1 ta taqdimot", "five": "5 ta taqdimot", "defense": "Himoya to‘plami"}
    text = (f"💳 Yangi to‘lov #{order.id}\nTalaba: {who}, ID {user.telegram_id}\nPaket: {names[order.package]}\n"
            f"Summa: {order.amount} so‘m\n"
            + f"Oldingi to‘lovlari: {paid_before} ta\n\nBank ilovasida pul tushganini tekshiring, keyin tasdiqlang.")
    if order.receipt_seen_before:
        text = "⚠️ BU CHEK FAYLI BOSHQA BUYURTMADA HAM ISHLATILGAN\n\n" + text
    markup = json.dumps({"inline_keyboard": [[
        {"text": "✅ Tasdiqlash", "callback_data": f"ok:{order.id}"},
        {"text": "❌ Rad etish", "callback_data": f"no:{order.id}"}]]})
    sent = False
    for admin in s.admin_ids:
        res = call("sendDocument", {"chat_id": admin, "caption": text, "reply_markup": markup},
                   {"document": (order.receipt_file, data)})
        sent = sent or bool(res)
    return sent


def stars_link(order: Order, title: str) -> str | None:
    res = call("createInvoiceLink", {
        "title": title, "description": title, "payload": f"order:{order.id}", "currency": "XTR",
        "prices": json.dumps([{"label": title, "amount": order.amount}])})
    return res["result"] if res else None
