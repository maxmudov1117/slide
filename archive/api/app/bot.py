"""Telegram bot: opens the Mini App, reviews receipts, accepts Stars."""

import asyncio
import logging

from aiogram import Bot, Dispatcher, F
from aiogram.filters import Command, CommandObject, CommandStart
from aiogram.types import (
    CallbackQuery,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    MenuButtonWebApp,
    Message,
    PreCheckoutQuery,
    WebAppInfo,
)
from sqlalchemy import func, select

from . import billing, telegram
from .config import get_settings
from .db import Base, SessionLocal, engine
from .models import Order, User, now
from .users import upsert_user

log = logging.getLogger("yopdim.bot")
dp = Dispatcher()

TEXT = {
    "uz": {
        "start": "Salom, {name}! 👋\n\nMavzuni yozing, professional taqdimotni bir necha daqiqada tayyorlaymiz.\n\n"
                 "🎁 Birinchi taqdimot bepul.",
        "help": "1. Ilovani oching va mavzuni yozing.\n2. Rejani ko‘rib chiqing.\n3. Dizaynni tanlang.\n"
                "4. Tayyor faylni oling.\n\nSavolingiz bo‘lsa: /paysupport",
        "support": "To‘lov bo‘yicha savolingizni shu yerga bitta xabarda yozing. Buyurtma raqamini ham qo‘shing. "
                   "3 ish kuni ichida javob beramiz.",
    },
    "ru": {
        "start": "Здравствуйте, {name}! 👋\n\nНапишите тему, и мы подготовим презентацию за несколько минут.\n\n"
                 "🎁 Первая презентация бесплатно.",
        "help": "1. Откройте приложение и напишите тему.\n2. Проверьте план.\n3. Выберите дизайн.\n"
                "4. Получите готовый файл.\n\nВопросы: /paysupport",
        "support": "Напишите ваш вопрос об оплате одним сообщением и укажите номер заказа. "
                   "Ответим в течение 3 рабочих дней.",
    },
}
REASONS = {"not_received": "Pul tushmagan", "wrong_amount": "Summa noto‘g‘ri", "unreadable": "Chek o‘qilmaydi", "other": "Boshqa"}
waiting_support: set[int] = set()


def open_button(lang: str) -> InlineKeyboardMarkup | None:
    url = get_settings().webapp_url
    if not url.startswith("https://"):
        return None  # Telegram only opens Mini Apps over https
    return InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text=telegram.T[lang]["open"], web_app=WebAppInfo(url=url))]])


def is_admin(uid: int) -> bool:
    return uid in get_settings().admin_ids


def _start(tg_user, param: str | None) -> str:
    with SessionLocal() as db:
        user = upsert_user(db, tg_user.id, tg_user.full_name, tg_user.username, tg_user.language_code, param)
        db.commit()
        return user.lang


@dp.message(CommandStart())
async def start(m: Message, command: CommandObject):
    lang = await asyncio.to_thread(_start, m.from_user, command.args)
    await m.answer(TEXT[lang]["start"].format(name=m.from_user.first_name), reply_markup=open_button(lang))


async def lang_of(m: Message) -> str:
    return await asyncio.to_thread(_start, m.from_user, None)


@dp.message(Command("help"))
async def help_(m: Message):
    lang = await lang_of(m)
    await m.answer(TEXT[lang]["help"], reply_markup=open_button(lang))


@dp.message(Command("paysupport"))
async def paysupport(m: Message):
    waiting_support.add(m.from_user.id)
    await m.answer(TEXT[await lang_of(m)]["support"])


def _summary() -> str:
    day = now().replace(hour=0, minute=0, second=0, microsecond=0)
    with SessionLocal() as db:
        wait = db.scalar(select(func.count()).select_from(Order).where(Order.status == "review"))
        paid = db.execute(select(func.count(), func.coalesce(func.sum(Order.amount), 0)).where(
            Order.status == "approved", Order.method == "card", Order.reviewed_at >= day)).one()
        new = db.scalar(select(func.count()).select_from(User).where(User.created_at >= day))
    return f"Kutayotgan cheklar: {wait}\nBugungi to‘lovlar: {paid[0]} ta, {paid[1]} so‘m\nYangi foydalanuvchilar: {new}"


@dp.message(Command("admin"))
async def admin(m: Message):
    if is_admin(m.from_user.id):
        await m.answer(await asyncio.to_thread(_summary), reply_markup=open_button("uz"))


@dp.callback_query(F.data.regexp(r"^(ok|no|back):\d+$|^why:\d+:\w+$"))
async def review(q: CallbackQuery):
    if not is_admin(q.from_user.id):
        await q.answer("Ruxsat yo‘q", show_alert=True)
        return
    action, oid, *rest = q.data.split(":")
    oid = int(oid)
    if action == "no":
        rows = [[InlineKeyboardButton(text=v, callback_data=f"why:{oid}:{k}")] for k, v in REASONS.items()]
        rows.append([InlineKeyboardButton(text="← Orqaga", callback_data=f"back:{oid}")])
        await q.message.edit_reply_markup(reply_markup=InlineKeyboardMarkup(inline_keyboard=rows))
        await q.answer()
        return
    if action == "back":
        await q.message.edit_reply_markup(reply_markup=InlineKeyboardMarkup(inline_keyboard=[[
            InlineKeyboardButton(text="✅ Tasdiqlash", callback_data=f"ok:{oid}"),
            InlineKeyboardButton(text="❌ Rad etish", callback_data=f"no:{oid}")]]))
        await q.answer()
        return
    reason = rest[0] if rest else None
    ok = await asyncio.to_thread(decide, oid, q.from_user.id, reason)
    label = "Avval ko‘rib chiqilgan" if not ok else "✅ Tasdiqlandi" if action == "ok" else f"❌ Rad etildi: {REASONS.get(reason, '')}"
    await q.message.edit_caption(caption=f"{q.message.caption or ''}\n\n{label}")
    await q.answer(label)


def decide(order_id: int, reviewer: int, reason: str | None) -> bool:
    with SessionLocal() as db:
        order = billing.reject(db, order_id, reviewer, reason) if reason else billing.approve(db, order_id, reviewer)
        db.commit()
        if not order:
            return False
        user = db.get(User, order.user_id)
    if reason:
        telegram.notify(user, "rejected", button=True, reason=reason)
    else:
        telegram.notify(user, "approved", button=True, n=order.credits)
    return True


def _order_open(payload: str, uid: int, stars: int) -> bool:
    with SessionLocal() as db:
        order = db.get(Order, int(payload.removeprefix("order:"))) if payload.removeprefix("order:").isdigit() else None
        user = db.get(User, order.user_id) if order else None
        return bool(order and order.status == "created" and order.amount == stars and user.telegram_id == uid)


@dp.pre_checkout_query()
async def pre_checkout(q: PreCheckoutQuery):
    ok = await asyncio.to_thread(_order_open, q.invoice_payload, q.from_user.id, q.total_amount)
    await q.answer(ok=ok, error_message=None if ok else "Buyurtma yopilgan. Yangi buyurtma yarating.")


def _stars_paid(payload: str, uid: int, stars: int, charge: str) -> None:
    with SessionLocal() as db:
        order = billing.complete_stars(db, int(payload.removeprefix("order:")), uid, stars, charge)
        db.commit()
        if order:
            telegram.notify(db.get(User, order.user_id), "approved", button=True, n=order.credits)
        else:
            log.error("Stars payment without a matching open order: %s", payload)


@dp.message(F.successful_payment)
async def paid(m: Message):
    p = m.successful_payment
    await asyncio.to_thread(_stars_paid, p.invoice_payload, m.from_user.id, p.total_amount, p.telegram_payment_charge_id)


@dp.message()
async def other(m: Message):
    lang = await lang_of(m)
    if m.from_user.id in waiting_support and m.text:
        waiting_support.discard(m.from_user.id)
        for a in get_settings().admin_ids:
            await m.forward(a)
        await m.answer("✅")
        return
    await m.answer(TEXT[lang]["help"], reply_markup=open_button(lang))


async def main() -> None:
    logging.basicConfig(level=logging.INFO)
    logging.getLogger("httpx").setLevel(logging.WARNING)
    Base.metadata.create_all(engine)
    s = get_settings()
    bot = Bot(s.bot_token)
    if s.webapp_url.startswith("https://"):
        await bot.set_chat_menu_button(menu_button=MenuButtonWebApp(text="Yopdim", web_app=WebAppInfo(url=s.webapp_url)))
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
