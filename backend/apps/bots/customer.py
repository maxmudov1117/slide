"""The customer bot: /start and the six messages from TZ 8, nothing promotional."""

from urllib.parse import quote

from django.conf import settings
from django.utils import timezone

from apps.accounts.errors import ApiError
from apps.accounts.models import Customer, SiteSettings
from apps.accounts.services import sign_in
from apps.orders.models import Order

from .client import customer_bot
from .cyrl import to_cyrillic

UZ = {
    "start": "Mavzuni yozing, slaydni biz tayyorlaymiz.", "open": "Ilovani ochish", "status": "Holatni ko‘rish", "admin": "Adminga yozish", "pay": "To‘lovni davom ettirish",
    "paid": "{n}: to‘lov qabul qilindi, slayd tayyorlanmoqda.", "paid_work": "{n}: to‘lov qabul qilindi, kurs ishi yozilmoqda. Odatda 20 daqiqagacha.",
    "done_work": "{n} tayyor. Bu qoralama: matnni o‘qib chiqing, manbalar va raqamlarni topshirishdan oldin tekshiring.", "rejected": "{n}: to‘lov tasdiqlanmadi. Sabab: {reason}",
    "preview": "{n} tayyor, ilovada ko‘rib chiqing. Fayl to‘lovdan keyin ochiladi.", "look": "Slaydlarni ko‘rish",
    "done": "{n} tayyor. Fakt va raqamlarni topshirishdan oldin tekshiring.", "failed": "{n} tayyorlanmadi, operator xabardor. Pulingiz yo‘qolmaydi.",
    "free_failed": "{n} tayyorlanmadi, operator xabardor. Ilovada bepul qayta tayyorlashingiz mumkin.",
    "unpaid": "{n} sizni kutmoqda, yana 24 soat saqlanadi.", "again": "{n} qayta tayyorlanmoqda.", "refunded": "{n}: pul qaytarildi.", "refunded_balance": "{n}: pul balansingizga qaytarildi.",
    "plan_failed": "{n} tayyorlanmadi, operator xabardor. Ilovada qayta tayyorlashingiz mumkin, 24 soatda hal bo‘lmasa, slaydlar obunangizga qaytadi.",
    "cancelled": "{n} bekor qilindi, slaydlar obunangizga qaytdi.", "cancelled_money": "{n} bekor qilindi. Obuna davri tugagani uchun slaydlar puli balansingizga qaytdi.",
    "rewrite_failed": "{n}: bandni qayta yozib bo‘lmadi. Oldingi faylingiz joyida, bepul urinish qaytdi.",
    "sub_on": "{name} yoqildi: {left} ta slayd, {date} gacha.", "sub_next": "{name} olindi. U {start} da boshlanadi, hozirgi davringiz kuymaydi.", "sub_no": "{code}: obuna tasdiqlanmadi. Sabab: {reason}", "sub_back": "{code}: obuna puli balansingizga qaytdi.",
    "sub_80": "Obunada {left} ta slayd qoldi.", "sub_empty": "Obunadagi slaydlar tugadi. Yangi davr oling yoki har taqdimotni alohida to‘lang.",
    "sub_3": "Obuna {date} da tugaydi, {left} ta slayd qoldi.", "sub_1": "Obuna bir kun ichida tugaydi, {left} ta slayd qoldi.", "sub_ended": "Obuna tugadi. Tayyor fayllaringiz ochiq turadi.", "plan": "Obunam",
    "topup_ok": "Balansingizga {sum} so‘m qo‘shildi. Hozir {total} so‘m bor.", "topup_no": "{n}: balans to‘ldirilmadi. Sabab: {reason}",
}
RU = {
    "start": "Напишите тему, а слайды подготовим мы.", "open": "Открыть приложение", "status": "Посмотреть статус", "admin": "Написать админу", "pay": "Продолжить оплату",
    "paid": "{n}: оплата принята, слайды готовятся.", "paid_work": "{n}: оплата принята, курсовая пишется. Обычно до 20 минут.",
    "done_work": "{n} готова. Это черновик: прочитайте текст, проверьте источники и цифры перед сдачей.", "rejected": "{n}: оплата не подтверждена. Причина: {reason}",
    "preview": "{n} готов, посмотрите его в приложении. Файл откроется после оплаты.", "look": "Посмотреть слайды",
    "done": "{n} готов. Проверьте факты и цифры перед сдачей.", "failed": "{n} не удалось подготовить, оператор уже знает. Деньги не пропадут.",
    "free_failed": "{n} не удалось подготовить, оператор уже знает. В приложении можно бесплатно повторить.",
    "unpaid": "{n} ждёт вас и сохранится ещё 24 часа.", "again": "{n} готовится заново.", "refunded": "{n}: деньги возвращены.", "refunded_balance": "{n}: деньги возвращены на ваш баланс.",
    "plan_failed": "{n} не удалось подготовить, оператор уже знает. В приложении можно повторить, а если за 24 часа не получится, слайды вернутся в подписку.",
    "cancelled": "{n} отменён, слайды вернулись в подписку.", "cancelled_money": "{n} отменён. Срок подписки уже закончился, поэтому стоимость слайдов вернулась на баланс.",
    "rewrite_failed": "{n}: переписать пункт не удалось. Прежний файл на месте, бесплатная попытка вернулась.",
    "sub_on": "{name} включена: слайдов {left}, до {date}.", "sub_next": "{name} куплена. Она начнётся {start}, текущий период не сгорит.", "sub_no": "{code}: подписка не подтверждена. Причина: {reason}", "sub_back": "{code}: деньги за подписку вернулись на баланс.",
    "sub_80": "В подписке осталось слайдов: {left}.", "sub_empty": "Слайды в подписке закончились. Возьмите новый период или платите за каждую презентацию.",
    "sub_3": "Подписка закончится {date}, осталось слайдов: {left}.", "sub_1": "Подписка закончится в течение дня, осталось слайдов: {left}.", "sub_ended": "Подписка закончилась. Готовые файлы остаются доступны.", "plan": "Моя подписка",
    "topup_ok": "Баланс пополнен на {sum} сум. Сейчас на нём {total} сум.", "topup_no": "{n}: баланс не пополнен. Причина: {reason}",
}
TEXT = {"uz": UZ, "ru": RU, "uz-Cyrl": {k: to_cyrillic(v) for k, v in UZ.items()}}
BUTTON = {"preview": "look", "paid": "status", "paid_work": "status", "rejected": "admin", "failed": "admin", "free_failed": "status", "plan_failed": "status", "rewrite_failed": "status", "unpaid": "pay", "again": "status"}


def t(customer: Customer, key: str, **kw) -> str:
    return TEXT.get(customer.language, UZ)[key].format(**kw)


def app_button(customer: Customer, label: str, order: Order | None = None) -> dict | None:
    if not settings.MINIAPP_URL.startswith("https://"):
        return None  # Telegram opens Mini Apps only over https
    return {"text": t(customer, label), "web_app": {"url": settings.MINIAPP_URL + (f"?order={order.public_id}" if order else "")}}


def tell(order: Order, what: str) -> None:
    c = order.user
    if not c.chat_id:
        return
    if what == "paid" and order.is_work:
        what = "paid_work"
    reason = order.payments.order_by("-pk").values_list("reject_reason", flat=True).first() or ""
    label = BUTTON.get(what)
    button = app_button(c, label, order) if label and label != "admin" else None
    if label == "admin" and (admin := SiteSettings.load().admin_username):
        button = {"text": t(c, "admin"), "url": f"https://t.me/{admin}?text={quote(order.code)}"}
    customer_bot().send(c.chat_id, t(c, what, n=order.code, reason=reason), [[button]] if button else None)


def tell_sub(sub, what: str) -> None:
    c = sub.user
    if not c.chat_id:
        return
    text = t(c, what, name=sub.name, code=sub.code, reason=sub.reject_reason, left=sub.remaining,
             start=f"{timezone.localtime(sub.starts_at):%d.%m.%Y}" if sub.starts_at else "", date=f"{timezone.localtime(sub.ends_at):%d.%m.%Y}" if sub.ends_at else "")
    button = app_button(c, "plan")
    if button:
        button["web_app"]["url"] += "?open=plan"
    customer_bot().send(c.chat_id, text, [[button]] if button else None)


def tell_topup(top) -> None:
    from apps.orders.services import money

    c = top.user
    if not c.chat_id:
        return
    if top.status == "confirmed":
        text = t(c, "topup_ok", sum=money(top.amount), total=money(c.balance))
    else:
        text = t(c, "topup_no", n=top.code, reason=top.reject_reason)
    button = app_button(c, "open")
    customer_bot().send(c.chat_id, text, [[button]] if button else None)


def send_deck(order: Order) -> bool:
    from apps.orders import storage

    file = storage.current_file(order)
    if not file or not order.user.chat_id:
        return False
    button = app_button(order.user, "status", order)
    word = storage.current_file(order, "docx") if order.is_work and file.format == "pdf" else None
    if word:
        customer_bot().call("sendDocument", files={"document": (storage.filename(order, "docx"), storage.read(word))}, chat_id=order.user.chat_id)
    return bool(customer_bot().call(
        "sendDocument", files={"document": (storage.filename(order, file.format), storage.read(file))}, chat_id=order.user.chat_id,
        caption=t(order.user, "done_work" if order.is_work else "done", n=order.code), reply_markup={"inline_keyboard": [[button]]} if button else None))


def handle(update: dict) -> None:
    member = update.get("my_chat_member")
    if member and member["chat"]["type"] == "private":
        Customer.objects.filter(telegram_id=member["chat"]["id"]).update(can_write=member["new_chat_member"]["status"] == "member")
        return
    m = update.get("message")
    if not m or m["chat"]["type"] != "private" or "from" not in m:
        return
    try:
        c = sign_in({**m["from"], "allows_write_to_pm": True})
    except ApiError:
        return  # blocked
    button = app_button(c, "open")
    customer_bot().send(c.telegram_id, t(c, "start"), [[button]] if button else None)

