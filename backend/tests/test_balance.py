"""Money kept on the balance: added by an operator, spent on orders, never below zero, never counted twice."""

import threading

import pytest
from django.db import connection
from django.db.models import Sum

from apps.accounts.errors import ApiError
from apps.bots import admin_bot
from apps.orders import balance, services
from apps.orders.models import BalanceEntry, Payment, TopUp
from tests.kit import client, customer, operator, says, tap, waiting

pytestmark = [pytest.mark.django_db(transaction=True), pytest.mark.usefixtures("quick", "no_convert")]
V = "/api/v1/"


@pytest.fixture
def me():
    return customer(can_write=True)


@pytest.fixture
def api(me):
    return client(me)


@pytest.fixture
def op():
    return operator()


@pytest.fixture(autouse=True)
def books_agree():
    yield
    from apps.accounts.models import Customer

    for c in Customer.objects.all():
        assert c.balance == (c.entries.aggregate(s=Sum("amount"))["s"] or 0)


def fill(me, op, amount=20000):
    balance.confirm_topup(balance.request_topup(me, amount).pk, op)


def test_topup_through_the_admin_bot(telegram, api, me, op):
    r = api.post(V + "balance/", {"amount": 20000}, format="json").data
    assert r["balance"] == 0 and r["pending"]["amount"] == 20000 and "20 000 so'm" in r["pending"]["message"]
    top = TopUp.objects.get()
    assert telegram.of("admin", "sendMessage")[-1]["text"].startswith(f"💰 {top.code} · 20 000 so‘m")
    admin_bot.handle(tap(op.telegram_id, f"tc:{top.pk}"))
    assert api.get(V + "me/").data["balance"] == 0
    admin_bot.handle(tap(op.telegram_id, f"ty:{top.pk}"))
    admin_bot.handle(tap(op.telegram_id, f"ty:{top.pk}"))
    assert telegram.of("admin", "answerCallbackQuery")[-1]["text"] == "Allaqachon tasdiqlangan"
    r = api.get(V + "balance/").data
    assert r["balance"] == 20000 and r["pending"] is None and [e["amount"] for e in r["entries"]] == [20000]
    assert telegram.of("customer", "sendMessage")[-1]["text"] == "Balansingizga 20 000 so‘m qo‘shildi. Hozir 20 000 so‘m bor."
    admin_bot.handle(says(op.telegram_id, "/bugun"))
    assert "Balansga tushdi: 20 000 so‘m" in telegram.of("admin", "sendMessage")[-1]["text"]


@pytest.mark.parametrize("amount", [0, -5000, 4999, 1000001, "x"])
def test_bad_amounts(telegram, api, amount):
    assert api.post(V + "balance/", {"amount": amount}, format="json").data["code"] == "validation_error" and not TopUp.objects.exists()


def test_one_open_request(telegram, api):
    for a in (10000, 10000, 20000):
        api.post(V + "balance/", {"amount": a}, format="json")
    assert list(TopUp.objects.order_by("pk").values_list("amount", "status")) == [(10000, "void"), (20000, "pending")]


def test_rejected_topup_adds_nothing(telegram, api, me, op):
    top = balance.request_topup(me, 10000)
    admin_bot.handle(tap(op.telegram_id, f"tn:{top.pk}:none"))
    r = api.get(V + "balance/").data
    assert (r["balance"], r["last_reject"]) == (0, "Pul tushmagan") and not BalanceEntry.objects.exists()


def test_stranger_cannot_confirm(telegram, me, op):
    top = balance.request_topup(me, 10000)
    admin_bot.handle(tap(555, f"ty:{top.pk}"))
    top.refresh_from_db()
    assert top.status == "pending"


def test_customer_cannot_write_the_balance(telegram, api, me):
    api.patch(V + "me/", {"balance": 999999}, format="json")
    assert api.get(V + "me/").data["balance"] == 0


def test_paying_from_the_balance(telegram, api, me, op):
    fill(me, op)
    o = waiting(api)
    r = api.post(f"{V}orders/{o.public_id}/pay-balance/")
    assert r.status_code == 200 and r.data["from_balance"]
    o.refresh_from_db()
    assert o.status == "done" and api.get(V + "me/").data["balance"] == 20000 - 4200
    assert list(Payment.objects.order_by("pk").values_list("provider", "status")) == [("manual_admin", "void"), ("balance", "confirmed")]
    assert api.post(f"{V}orders/{o.public_id}/pay-balance/").status_code == 409
    other = client(customer(88))
    assert other.post(f"{V}orders/{o.public_id}/pay-balance/").status_code == 404


def test_not_enough_money(telegram, api, me):
    o = waiting(api)
    r = api.post(f"{V}orders/{o.public_id}/pay-balance/")
    o.refresh_from_db()
    assert (r.status_code, r.data["code"], o.status) == (409, "low_balance", "awaiting_payment") and Payment.objects.get().status == "pending"


def test_two_orders_cannot_spend_the_same_money(telegram, api, me, op):
    fill(me, op, 5000)
    ids, gate, out = [waiting(api).pk for _ in range(2)], threading.Barrier(2), []

    def press(pk):
        gate.wait()
        try:
            services.pay_from_balance(pk)
            out.append("ok")
        except ApiError as e:
            out.append(e.code)
        finally:
            connection.close()

    ts = [threading.Thread(target=press, args=(pk,)) for pk in ids]
    [t.start() for t in ts]
    [t.join() for t in ts]
    me.refresh_from_db()
    assert sorted(out) == ["low_balance", "ok"] and me.balance == 800


def test_refund_goes_back_to_the_balance(telegram, api, me, op):
    fill(me, op)
    o = waiting(api)
    services.pay_from_balance(o.pk)
    admin_bot.handle(tap(op.telegram_id, f"m:{o.pk}"))
    assert "mijoz balansiga" in telegram.of("admin", "editMessageText")[-1]["text"]
    admin_bot.handle(tap(op.telegram_id, f"my:{o.pk}"))
    admin_bot.handle(tap(op.telegram_id, f"my:{o.pk}"))
    me.refresh_from_db()
    assert me.balance == 20000 and "balansingizga" in telegram.of("customer", "sendMessage")[-1]["text"]


def test_bank_refund_does_not_touch_the_balance(telegram, api, me, op):
    o = waiting(api)
    services.confirm(o.pk, op)
    services.refund(o.pk, op)
    me.refresh_from_db()
    assert me.balance == 0


def test_account_with_money_is_not_deleted_until_paid_out(telegram, api, me, op):
    fill(me, op)
    assert api.delete(V + "me/").data["code"] == "balance_left"
    top = TopUp.objects.get()
    admin_bot.handle(tap(op.telegram_id, f"tw:{top.pk}"))
    admin_bot.handle(tap(op.telegram_id, f"tp:{top.pk}:15000"))  # not the sum on the account
    me.refresh_from_db()
    assert me.balance == 20000
    for _ in range(2):
        admin_bot.handle(tap(op.telegram_id, f"tp:{top.pk}:20000"))
    me.refresh_from_db()
    assert me.balance == 0 and api.delete(V + "me/").status_code == 204
