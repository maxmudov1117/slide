"""The first presentation is made for free, up to 10 slides, simple theme, once per Telegram account: it can be looked at, the file opens after a payment."""

import threading
from datetime import timedelta

import pytest
from django.db import connection
from django.test import Client
from django.utils import timezone

from apps.accounts.errors import ApiError
from apps.accounts.models import Customer, SiteSettings
from apps.accounts.services import sign_in
from apps.decks.ai import AiError
from apps.orders import generation, services, storage, tasks
from apps.orders.models import AiCall, FreeDeck, Order, Payment
from apps.panel import stats
from tests.kit import client, customer, operator, ready

pytestmark = [pytest.mark.django_db(transaction=True), pytest.mark.usefixtures("quick", "no_convert")]
V = "/api/v1/"


@pytest.fixture
def me():
    return customer(free=True, can_write=True)


@pytest.fixture
def api(me):
    return client(me)


def price(api, n, theme=None):
    return api.post(V + "price/", {"slides_count": n, "theme": theme}, format="json").data["amount"]


def look(api, **form) -> Order:
    o = ready(api, **form)
    api.post(f"{V}orders/{o.public_id}/checkout/")
    o.refresh_from_db()
    return o


def test_free_order_is_shown_not_given(telegram, api):
    operator()
    o = ready(api, slides_count=10)
    q = api.get(f"{V}orders/{o.public_id}/outline/").data
    assert api.get(V + "me/").data["has_free"] and (q["mode"], q["amount"], q["full"]) == ("free", 0, 7000)
    r = api.post(f"{V}orders/{o.public_id}/checkout/")
    assert r.data["amount"] == 0 and r.data["payment"] is None and r.data["number"].startswith("SL-")
    assert api.post(f"{V}orders/{o.public_id}/checkout/").data["number"] == r.data["number"]
    o.refresh_from_db()
    d = api.get(f"{V}orders/{o.public_id}/").data
    assert o.status == "preview" and not o.delivered and o.jobs.count() == 1 and not Payment.objects.exists() and not telegram.of("admin", "sendMessage")
    assert (d["amount"], d["mode"], d["preview_pages"], d["has_file"]) == (7000, "pay", 2, False)
    assert not telegram.of("customer", "sendDocument") and "to‘lovdan keyin ochiladi" in telegram.of("customer", "sendMessage")[-1]["text"]
    assert not api.get(V + "me/").data["has_free"] and price(api, 10) == 7000


def test_no_way_to_the_file_before_the_payment(telegram, api):
    o, stranger, outside = look(api), client(customer(99)), Client()
    url = f"{V}orders/{o.public_id}/"
    file = storage.current_file(o)
    assert file  # it exists on the server, so every door has to be shut
    for state in ("preview", "awaiting_payment", "rejected"):
        Order.objects.filter(pk=o.pk).update(status=state)
        assert api.get(url + "file/").status_code == api.get(url + "file/?fmt=pptx").status_code == 409
        tasks.send_file(o.pk)
    assert not telegram.of("customer", "sendDocument")
    Order.objects.filter(pk=o.pk).update(status="preview")
    pages = api.get(url + "preview/").data["pages"]
    assert len(pages) == 2 and outside.get(pages[0]).content == b"RIFF one"
    token = pages[0].split("/")[-2]
    assert outside.get(f"/files/{token}/").status_code == 404  # a picture's address does not open the file
    assert outside.get(f"/files/preview/{storage.link(file)}/").status_code == outside.get("/files/preview/x/").status_code == 404
    assert stranger.get(url + "preview/").status_code == stranger.post(url + "unlock/").status_code == 404
    assert api.post(url + "pay-balance/").status_code == api.post(url + "rewrite/", {"sections": ["a"], "comment": "aaaaaa"}, format="json").status_code == 409


def test_payment_opens_the_same_file_at_once(telegram, api):
    op, o = operator(), look(api)
    before, url = storage.read(storage.current_file(o)), f"{V}orders/{o.public_id}/"
    picture = api.get(url + "preview/").data["pages"][0]
    assert api.post(url + "unlock/").data["status"] == api.post(url + "unlock/").data["status"] == "awaiting_payment"
    pay = api.post(url + "checkout/").data
    assert pay["amount"] == 4200 and pay["number"] == o.code and "4 200" in pay["payment"]["message"] and Payment.objects.count() == 1
    card = telegram.of("admin", "sendMessage")[-1]["text"]
    assert o.code in card and "darrov ochiladi" in card
    services.confirm(o.pk, op)
    o.refresh_from_db()
    assert o.status == "done" and o.delivered and o.jobs.count() == 1 and o.preview_pages == 0 and storage.read(storage.current_file(o)) == before
    assert len(telegram.of("customer", "sendDocument")) == 1 and api.get(url + "file/").status_code == 200
    assert Client().get(picture).status_code == 404
    today = timezone.localdate()
    assert stats.money(today, today)["total"]["income"] == 4200
    with pytest.raises(ApiError):
        services.confirm(o.pk, op)


def test_balance_opens_it_without_the_operator(telegram, api, me):
    o = look(api)
    api.post(f"{V}orders/{o.public_id}/unlock/")
    assert api.post(f"{V}orders/{o.public_id}/pay-balance/").data["code"] == "low_balance"
    Customer.objects.filter(pk=me.pk).update(balance=5000)
    assert api.post(f"{V}orders/{o.public_id}/pay-balance/").data["status"] == "done"
    me.refresh_from_db()
    assert me.balance == 800


def test_changing_ones_mind_and_time_running_out_keep_the_look(telegram, api):
    o = look(api)
    url = f"{V}orders/{o.public_id}/"
    api.post(url + "unlock/")
    d = api.post(url + "reopen/").data
    assert (d["status"], d["amount"], d["preview_pages"]) == ("preview", 4200, 2)
    api.post(url + "unlock/")
    Order.objects.update(awaiting_since=timezone.now() - timedelta(hours=49))
    services.expire_due()
    o.refresh_from_db()
    assert o.status == "preview" and o.price == 0 and set(Payment.objects.values_list("status", flat=True)) == {"void"}


def test_a_month_later_the_file_is_built_from_the_same_slides(telegram, api, monkeypatch):
    op, o = operator(), look(api)
    deck = o.jobs.get().deck
    o.files.update(expires_at=timezone.now() - timedelta(days=1))
    tasks.delete_old_files()
    assert api.get(f"{V}orders/{o.public_id}/").data["preview_pages"] == 0
    monkeypatch.setattr(generation, "make_slides", lambda *a, **k: pytest.fail("the AI was asked again"))
    api.post(f"{V}orders/{o.public_id}/unlock/")
    services.confirm(o.pk, op)
    o.refresh_from_db()
    assert o.status == "done" and o.jobs.last().deck == deck and storage.current_file(o)


def test_deleting_the_account_removes_the_pictures(telegram, api, tmp_path):
    look(api)
    assert list(tmp_path.rglob("previews/*/*.webp"))
    assert api.delete(V + "me/").status_code == 204 and not list(tmp_path.rglob("*.webp"))


@pytest.mark.parametrize("n,theme,amount", [(10, "tabiat_01", 0), (10, None, 0), (11, "tabiat_01", 7700), (5, "tech_01", 3500)])
def test_what_is_free(telegram, api, n, theme, amount):
    assert price(api, n, theme) == amount


def test_editing_past_ten_slides_makes_it_paid(telegram, api):
    o = ready(api, slides_count=10)
    items = api.get(f"{V}orders/{o.public_id}/outline/").data["items"]
    more = [*items[:-1], {"id": "n", "title": "Yana", "body": ""}, items[-1]]
    assert api.patch(f"{V}orders/{o.public_id}/outline/", {"items": more}, format="json").data["amount"] == 7700
    assert api.post(f"{V}orders/{o.public_id}/checkout/").data["status"] == "awaiting_payment" and not FreeDeck.objects.exists()


def test_two_orders_at_the_same_moment_use_one_free(telegram, api, monkeypatch):
    monkeypatch.setattr("apps.orders.tasks.generate_deck.delay", lambda *a: None)
    ids, gate = [ready(api).pk for _ in range(2)], threading.Barrier(2)

    def press(pk):
        gate.wait()
        services.checkout(pk)
        connection.close()

    ts = [threading.Thread(target=press, args=(pk,)) for pk in ids]
    [t.start() for t in ts]
    [t.join() for t in ts]
    assert sorted(Order.objects.values_list("price", "status")) == [(0, "queued"), (4200, "awaiting_payment")]


def test_deleting_the_account_does_not_give_a_second_free_one(telegram, api, me):
    o = ready(api)
    api.post(f"{V}orders/{o.public_id}/checkout/")
    assert api.delete(V + "me/").status_code == 204
    again = sign_in({"id": 77, "first_name": "Aziza"})
    assert again.pk != me.pk and not services.has_free(again) and Customer.objects.count() == 2


def test_failed_free_order_can_be_repeated_by_the_customer(telegram, api, monkeypatch):
    operator()
    real = generation.get_provider

    def broken():
        raise AiError("invalid")

    o = ready(api)
    monkeypatch.setattr(generation, "get_provider", broken)
    api.post(f"{V}orders/{o.public_id}/checkout/")
    o.refresh_from_db()
    card = telegram.of("admin", "sendMessage")[-1]
    assert o.status == "failed" and "Bepul" in card["text"] and "Pul qaytarildi" not in str(card["reply_markup"])
    assert "bepul qayta" in telegram.of("customer", "sendMessage")[-1]["text"]
    with pytest.raises(ApiError):
        services.refund(o.pk, operator(901))
    monkeypatch.setattr(generation, "get_provider", real)
    assert api.post(f"{V}orders/{o.public_id}/reopen/").status_code == 200
    o.refresh_from_db()
    assert o.status == "preview" and o.run == 2
    Order.objects.update(status="failed", run=3)
    assert api.post(f"{V}orders/{o.public_id}/reopen/").status_code == 409


def test_a_paid_failure_is_not_the_customers_to_repeat(telegram, api):
    o = ready(api)
    Order.objects.update(status="failed", price=4200, run=1)
    assert api.post(f"{V}orders/{o.public_id}/reopen/").status_code == 409


def test_free_orders_wait_when_the_daily_limit_is_spent(telegram, api):
    o = ready(api)
    SiteSettings.load()
    SiteSettings.objects.update(daily_ai_limit_usd=1)
    AiCall.objects.create(task="content", model="m", tokens_in=1, tokens_out=1, cost=1)
    assert api.post(f"{V}orders/{o.public_id}/checkout/").data["code"] == "ai_unavailable" and services.has_free(o.user)
