import json
from datetime import timedelta

import pytest
from django.test import Client
from django.utils import timezone

from apps.accounts.models import Customer, Operator, SiteSettings
from apps.bots import admin_bot, cards
from apps.bots import customer as customer_bot
from apps.bots.client import Bot, RetryLater
from apps.bots.cyrl import to_cyrillic
from apps.orders import monitor, services, tasks
from apps.orders.models import GenerationJob, Order, Payment
from tests.kit import client, customer, operator, says, tap, waiting

pytestmark = [pytest.mark.django_db(transaction=True), pytest.mark.usefixtures("quick", "no_convert")]


@pytest.fixture
def op():
    return operator()


@pytest.fixture
def api():
    return client(customer(can_write=True))


def last(telegram, bot, method):
    return telegram.of(bot, method)[-1]


def test_new_order_card(telegram, op, api):
    o = waiting(api, theme="tech_01")
    card = last(telegram, "admin", "sendMessage")
    assert card["text"].startswith(f"🆕 SL-{o.number} · 4 200 so‘m\nMijoz: Aziza (@aziza)\nSlayd: 6 ta, PPTX, Kod (premium)\nFan: Biologiya\nMavzu: Fotosintez jarayoni\nYaratildi: ")
    assert [[b["text"] for b in r] for r in card["reply_markup"]["inline_keyboard"]] == [["Tasdiqlash", "Rad etish"], ["Mijoz profili", "Rejani ko‘rish"]]


def test_confirm_takes_two_steps(telegram, op, api):
    o = waiting(api)
    admin_bot.handle(tap(op.telegram_id, f"c:{o.pk}"))
    o.refresh_from_db()
    ask = last(telegram, "admin", "editMessageText")
    assert o.status == "awaiting_payment" and ask["text"].endswith("4 200 so‘m hisobga tushdimi?")
    admin_bot.handle(tap(op.telegram_id, f"cy:{o.pk}"))
    o.refresh_from_db()
    p = Payment.objects.get()
    assert o.status == "done" and p.status == "confirmed" and p.operator == op and p.decided_at
    assert "Bek" in last(telegram, "admin", "editMessageText")["text"]


def test_t4_amount_comes_from_the_order(telegram, op, api):
    o = waiting(api)
    api.patch(f"/api/v1/orders/{o.public_id}/", {"price": 1, "amount": 1, "status": "done"}, format="json")
    admin_bot.handle(says(op.telegram_id, f"SL-{o.number}"))
    assert "4 200 so‘m" in last(telegram, "admin", "sendMessage")["text"]
    assert Payment.objects.get().amount == 4200


def test_strangers_and_removed_operators_get_nothing(telegram, op, api):
    o = waiting(api)
    admin_bot.handle(tap(555, f"cy:{o.pk}"))
    Operator.objects.update(is_active=False)
    admin_bot.handle(tap(op.telegram_id, f"cy:{o.pk}"))
    n = len(telegram.calls)
    admin_bot.handle(says(op.telegram_id, "/bugun"))
    o.refresh_from_db()
    assert o.status == "awaiting_payment" and len(telegram.calls) == n and last(telegram, "admin", "answerCallbackQuery")["text"] == "Ruxsat yo‘q"


def test_reject_with_a_reason_and_customer_can_come_back(telegram, op, api):
    o = waiting(api)
    admin_bot.handle(tap(op.telegram_id, f"rr:{o.pk}:less"))
    assert last(telegram, "customer", "sendMessage")["text"] == f"SL-{o.number}: to‘lov tasdiqlanmadi. Sabab: Summa kam"
    r = api.get(f"/api/v1/orders/{o.public_id}/").data
    assert (r["status"], r["reason"]) == ("rejected", "Summa kam")
    assert api.post(f"/api/v1/orders/{o.public_id}/reopen/").data["status"] == "awaiting_payment"
    admin_bot.handle(tap(op.telegram_id, f"ro:{o.pk}"))
    admin_bot.handle(says(op.telegram_id, "Chekda sana eski"))
    o.refresh_from_db()
    assert o.status == "rejected" and Payment.objects.last().reject_reason == "Chekda sana eski"


def test_second_operator_is_told(telegram, op, api):
    second, o = operator(901, "Ali"), waiting(api)
    admin_bot.handle(tap(op.telegram_id, f"cy:{o.pk}"))
    admin_bot.handle(tap(second.telegram_id, f"cy:{o.pk}"))
    said = last(telegram, "admin", "answerCallbackQuery")
    assert said["text"] == "Allaqachon tasdiqlangan" and said["show_alert"] and o.jobs.count() == 1


def test_commands(telegram, op, api):
    a, b = waiting(api), waiting(api)
    Order.objects.filter(pk=b.pk).update(awaiting_since=timezone.now() - timedelta(hours=2))
    admin_bot.handle(says(op.telegram_id, "/kutilmoqda"))
    texts = [c["text"] for c in telegram.of("admin", "sendMessage")][-2:]
    assert f"SL-{b.number}" in texts[0] and f"SL-{a.number}" in texts[1]
    services.confirm(a.pk, op)
    admin_bot.handle(says(op.telegram_id, "/xatolar"))
    assert last(telegram, "admin", "sendMessage")["text"] == "Xato buyurtma yo‘q."
    admin_bot.handle(says(op.telegram_id, "/bugun"))
    report = last(telegram, "admin", "sendMessage")["text"]
    assert "Buyurtmalar: 2\nTasdiqlangan: 1\nTushum: 4 200 so‘m\nBalansga tushdi: 0 so‘m\nObuna: 0 so‘m\nTayyor: 1\nXato: 0\nQaytarilgan: 0" in report
    admin_bot.handle(says(op.telegram_id, "SL-99999"))
    assert "topilmadi" in last(telegram, "admin", "sendMessage")["text"]
    admin_bot.handle(tap(op.telegram_id, f"o:{a.pk}"))
    assert "1. Fotosintez jarayoni" in last(telegram, "admin", "sendMessage")["text"]
    admin_bot.handle(tap(op.telegram_id, f"p:{a.pk}"))
    assert "To‘langan: 1" in last(telegram, "admin", "sendMessage")["text"]


def test_refund_is_marked_in_two_steps(telegram, op, api):
    o = waiting(api)
    services.confirm(o.pk, op)
    admin_bot.handle(tap(op.telegram_id, f"m:{o.pk}"))
    admin_bot.handle(tap(op.telegram_id, f"my:{o.pk}"))
    o.refresh_from_db()
    assert o.status == "refunded" and Payment.objects.get().status == "refunded"


def test_reminders_come_once(telegram, op, api, monkeypatch):
    o = waiting(api)
    Order.objects.update(awaiting_since=timezone.now() - timedelta(minutes=16))
    SiteSettings.load()
    now = timezone.localtime()
    SiteSettings.objects.update(work_start=(now + timedelta(hours=1)).time(), work_end=(now + timedelta(hours=2)).time())
    n = len(telegram.calls)
    tasks.remind_pending()
    assert len(telegram.calls) == n  # outside working hours
    SiteSettings.objects.update(work_start=(now - timedelta(hours=1)).time(), work_end=(now + timedelta(hours=1)).time())
    tasks.remind_pending()
    tasks.remind_pending()
    assert len(telegram.calls) == n + 1 and "⏰" in telegram.calls[-1][2]["text"]
    Order.objects.update(awaiting_since=timezone.now() - timedelta(hours=25))
    tasks.remind_pending()
    tasks.remind_pending()
    assert [c["text"] for c in telegram.of("customer", "sendMessage")] == [f"SL-{o.number} sizni kutmoqda, yana 24 soat saqlanadi."]


def test_group_gets_one_card(telegram, op, api):
    operator(901)
    SiteSettings.load()
    SiteSettings.objects.update(operator_chat_id=-100)
    o = waiting(api)
    assert [c["chat_id"] for c in telegram.of("admin", "sendMessage")] == [-100]
    cards.post(Order.objects.get(pk=o.pk))
    assert len(telegram.of("admin", "sendMessage")) == 1


def test_customer_start(telegram, settings):
    settings.MINIAPP_URL = "https://example.uz/app"
    customer_bot.handle({"message": {"text": "/start", "from": {"id": 5, "first_name": "Али", "language_code": "ru"}, "chat": {"id": 5, "type": "private"}}})
    m = last(telegram, "customer", "sendMessage")
    assert Customer.objects.get().can_write and m["text"].startswith("Напишите тему") and m["reply_markup"]["inline_keyboard"][0][0]["web_app"]["url"] == "https://example.uz/app"
    customer_bot.handle({"my_chat_member": {"chat": {"id": 5, "type": "private"}, "new_chat_member": {"status": "kicked"}}})
    assert not Customer.objects.get().can_write


def test_webhook_secret(settings, telegram, op):
    settings.WEBHOOK_SECRET = "s" * 30
    body = json.dumps({"update_id": 1, **says(op.telegram_id, "/bugun")})
    web = Client()
    assert web.post("/tg/admin/", body, "application/json").status_code == 404
    assert web.post("/tg/admin/", body, "application/json", headers={"X-Telegram-Bot-Api-Secret-Token": "x"}).status_code == 404
    for _ in range(2):  # Telegram may repeat an update
        assert web.post("/tg/admin/", body, "application/json", headers={"X-Telegram-Bot-Api-Secret-Token": "s" * 30}).status_code == 200
    assert len(telegram.calls) == 1


def test_token_never_reaches_the_log(caplog):
    bot = Bot("123:SECRET", "customer")
    bot.http = type("H", (), {"post": lambda *a, **k: (_ for _ in ()).throw(__import__("httpx").ConnectError("https://api.telegram.org/bot123:SECRET/x"))})()
    with pytest.raises(RetryLater) as e:
        bot.send(1, "a")
    assert "SECRET" not in caplog.text + str(e.value) and e.value.__cause__ is None


def test_alerts(telegram, op, api):
    SiteSettings.load()
    SiteSettings.objects.update(alert_chat_id=1, last_backup_at=timezone.now(), daily_ai_limit_usd=1)
    o = waiting(api)
    assert monitor.problems() == {}
    Order.objects.update(status="queued", queued_at=timezone.now() - timedelta(minutes=11))
    for i in range(3):
        GenerationJob.objects.create(order=o, attempt=i + 1, run=1, status="failed", started_at=timezone.now(), finished_at=timezone.now())
    monitor.AiCall.objects.create(task="content", model="m", tokens_in=1, tokens_out=1, cost="0.85")
    SiteSettings.objects.update(last_backup_at=timezone.now() - timedelta(hours=27))
    assert set(monitor.problems()) == {"queue", "errors", "budget_80", "backup"}
    n = len(telegram.calls)
    monitor.alert()
    monitor.alert()
    assert len(telegram.calls) == n + 4


@pytest.mark.parametrize("latin,cyrillic", [("Yopdim: o‘zbek tili, yo‘q, sho‘rva", "Yopdim: ўзбек тили, йўқ, шўрва"), ("SL-1042 tayyor. PPTX yoki PDF", "SL-1042 тайёр. PPTX ёки PDF"),
                                             ("Ekran, poema, G‘oya, e’lon", "Экран, поэма, Ғоя, эълон"), ("{n}: to‘lov qabul qilindi", "{n}: тўлов қабул қилинди")])
def test_cyrillic(latin, cyrillic):
    assert to_cyrillic(latin) == cyrillic


def test_key_check_never_prints_a_key(settings, monkeypatch, capsys):
    from django.core.management import call_command

    from apps.bots.client import Bot, RetryLater, admin_bot, customer_bot

    settings.CUSTOMER_BOT_TOKEN, settings.ADMIN_BOT_TOKEN = "1:maxfiy-a", "2:maxfiy-b"
    customer_bot.cache_clear()
    admin_bot.cache_clear()

    def call(self, method, **_):
        if self.name == "admin":
            raise RetryLater(5)
        return {"username": "yopdimbot"}

    monkeypatch.setattr(Bot, "call", call)
    call_command("check_keys")
    out = capsys.readouterr().out
    assert "✓ Mijozlar boti: @yopdimbot" in out and "✗ Admin boti: RetryLater" in out and "maxfiy" not in out
