import json
from datetime import timedelta

import pytest
from django.utils import timezone
from rest_framework.test import APIClient

from apps.accounts.models import Customer, Profile, SiteSettings
from apps.catalog.models import PriceRule
from apps.decks.ai import AiError
from apps.orders import services
from apps.orders.models import AiCall, Event, Order, Outline, Payment
from tests.kit import FORM, TOKEN, client, customer, init_data, ready, waiting

pytestmark = [pytest.mark.django_db(transaction=True), pytest.mark.usefixtures("telegram", "quick", "no_convert")]
V = "/api/v1/"


@pytest.fixture
def me():
    return customer()


@pytest.fixture
def api(me):
    return client(me)


def url(o, tail=""):
    return f"{V}orders/{o.public_id}/{tail}"


# ── sign-in (T6) ─────────────────────────────────────────────────────────

def test_telegram_sign_in(settings):
    settings.CUSTOMER_BOT_TOKEN = TOKEN
    r = APIClient().post(V + "auth/telegram/", {"init_data": init_data({"id": 5, "first_name": "Ali", "language_code": "ru"})}, format="json")
    assert r.status_code == 200
    a = APIClient()
    a.credentials(HTTP_AUTHORIZATION="Bearer " + r.data["token"])
    assert a.get(V + "me/").data["language"] == "ru"


@pytest.mark.parametrize("raw", [
    init_data({"id": 5}, age=3700), init_data({"id": 5}, token="999:other"), init_data({"id": 5}).replace("%22id%22%3A+5", "%22id%22%3A+6"), "", "hash=1", "user=x&hash=y&auth_date=z"])
def test_t6_forged_or_old_init_data(settings, raw):
    settings.CUSTOMER_BOT_TOKEN = TOKEN
    r = APIClient().post(V + "auth/telegram/", {"init_data": raw}, format="json")
    assert (r.status_code, r.data["code"]) == (401, "auth_invalid") and not Customer.objects.exists()


def test_sign_in_without_a_bot_token_is_impossible():
    assert APIClient().post(V + "auth/telegram/", {"init_data": init_data({"id": 5}, token="")}, format="json").status_code == 401


def test_tokens_and_blocking(me, api):
    assert APIClient().get(V + "orders/").data["code"] == "auth_invalid"
    bad = APIClient()
    bad.credentials(HTTP_AUTHORIZATION="Bearer x.y.z")
    assert bad.get(V + "orders/").status_code == 401
    Customer.objects.update(is_blocked=True)
    r = api.get(V + "orders/")
    assert (r.status_code, r.data["code"]) == (403, "user_blocked")


def test_rate_limit(api):
    codes = [api.get(V + "me/").status_code for _ in range(61)]
    assert codes[59] == 200 and codes[60] == 429


def test_errors_have_one_shape(api):
    r = api.post(V + "orders/", {"subject": "A", "topic": "abc", "slides_count": 81, "language": "de"}, format="json")
    assert r.status_code == 400 and r.data["code"] == "validation_error" and set(r.data["fields"]) == {"subject", "topic", "slides_count", "language"}
    assert api.post(V + "orders/", "{", content_type="application/json").data["code"] == "validation_error"


# ── form, outline, limits ────────────────────────────────────────────────

def test_order_to_outline(api):
    o = ready(api)
    r = api.get(url(o, "outline/")).data
    assert o.status == "outline_ready" and r["status"] == "ready" and len(r["items"]) == 6 and r["amount"] == 4200 and r["regenerations_left"] == 3
    assert r["items"][0]["title"] == FORM["topic"] and set(r["items"][0]) == {"id", "title", "body"}


def test_edit_outline_changes_count_and_price(api):
    o = ready(api)
    items = api.get(url(o, "outline/")).data["items"]
    more = [*items[:2], {"id": "new-1", "title": "Yangi slayd", "body": "Mazmun"}, *items[2:]]
    r = api.patch(url(o, "outline/"), {"items": more}, format="json")
    assert r.status_code == 200 and r.data["slides_count"] == 7 and r.data["amount"] == 4900
    for broken in (more[1:], more[:-1], [more[0], *more[2:4], more[-1]], more + [more[2]]):  # title moved, summary removed, four slides, repeated id
        assert api.patch(url(o, "outline/"), {"items": broken}, format="json").status_code in (400, 409)
    long = [*more[:2], {**more[2], "title": "x" * 61}, *more[3:]]
    assert api.patch(url(o, "outline/"), {"items": long}, format="json").data["code"] == "validation_error"


def test_changed_form_makes_the_outline_old(api):
    o = ready(api)
    assert api.patch(url(o), {"theme": "tech_01"}, format="json").data["status"] == "outline_ready"
    assert api.patch(url(o), {"topic": "Boshqa mavzu haqida"}, format="json").data["status"] == "draft"
    assert api.get(url(o, "outline/")).data["status"] == "empty"
    assert api.post(url(o, "checkout/")).status_code == 409


def test_three_regenerations_then_a_clear_error(api):
    o = ready(api)
    assert [api.post(url(o, "outline/generate/")).status_code for _ in range(4)] == [202, 202, 202, 429]
    assert api.post(url(o, "outline/generate/")).data["code"] == "regenerate_limit"


def test_five_outlines_a_day(api):
    for _ in range(5):
        ready(api)
    r = api.post(V + "orders/", FORM, format="json")
    assert api.post(f"{V}orders/{r.data['id']}/outline/generate/").data["code"] == "outline_limit"


@pytest.mark.parametrize("kind,state,counted", [("refused", "refused", 1), ("busy", "failed", 0), ("invalid", "failed", 0)])
def test_outline_problems(api, me, monkeypatch, kind, state, counted):
    def broken(*_):
        raise AiError(kind)

    monkeypatch.setattr("apps.orders.generation.make_outline", broken)
    o = ready(api)
    assert o.status == "draft" and api.get(url(o, "outline/")).data["status"] == state and services._outlines_today(me) == counted


def test_late_and_lost_outlines(api, monkeypatch):
    monkeypatch.setattr("apps.orders.tasks.generate_outline.delay", lambda *a: None)
    o = ready(api)
    first = str(o.outline.request_id)
    assert api.get(url(o, "outline/")).data["status"] == "pending"
    api.post(url(o, "outline/generate/"))
    o.outline.refresh_from_db()
    assert str(o.outline.request_id) == first  # a double tap does not start a second one
    Outline.objects.update(requested_at=timezone.now() - timedelta(seconds=61))
    assert api.get(url(o, "outline/")).data["status"] == "failed"
    api.post(url(o, "outline/generate/"))
    assert services.outline_arrived(o.pk, first, [{"id": "1", "title": "eski", "body": "", "layout": "title"}]) is False


def test_spending_limit_stops_outlines_only(api):
    SiteSettings.load()
    SiteSettings.objects.update(daily_ai_limit_usd=1)
    o = waiting(api)
    AiCall.objects.create(order=None, task="content", model="m", tokens_in=1, tokens_out=1, cost=1)
    r = api.post(V + "orders/", FORM, format="json")
    r = api.post(f"{V}orders/{r.data['id']}/outline/generate/")
    assert (r.status_code, r.data["code"]) == (503, "ai_unavailable")
    assert api.post(f"{V}test/orders/{o.public_id}/confirm/").status_code == 200
    o.refresh_from_db()
    assert o.status == "done"


# ── checkout (T3, T4 text, T8) ───────────────────────────────────────────

def test_t3_checkout_twice(api):
    SiteSettings.load()
    SiteSettings.objects.update(admin_username="yopdim_admin")
    o = ready(api, topic="M" * 200, extra="q" * 400)
    a, b = (api.post(url(o, "checkout/")) for _ in range(2))
    assert a.data == b.data and Payment.objects.count() == 1 and a.data["amount"] == 4200 and a.data["number"].startswith("SL-")
    pay = a.data["payment"]
    assert "M" * 150 + "..." in pay["message"] and "q" * 300 + "..." in pay["message"] and "M" * 151 not in pay["message"]
    assert pay["url"].startswith("https://t.me/yopdim_admin?text=Assalomu%20alaykum%21%0A") and "&" not in pay["url"].split("?text=")[1]


def test_price_is_frozen(api):
    o = waiting(api)
    PriceRule.objects.update(amount=9000)
    assert api.get(url(o)).data["amount"] == 4200
    api.post(url(o, "reopen/"))
    assert api.get(url(o)).data["amount"] == 54000  # back in the outline the current price counts again
    number = o.number
    assert api.post(url(o, "checkout/")).data["number"] == f"SL-{number}"
    assert sorted(Payment.objects.values_list("status", "amount")) == [("pending", 54000), ("void", 4200)]


def test_checkout_needs_a_theme_and_an_outline(api):
    assert api.post(url(ready(api, theme=None), "checkout/")).status_code == 409


def test_three_waiting_orders(api):
    for _ in range(3):
        waiting(api)
    r = api.post(url(ready(api), "checkout/"))
    assert (r.status_code, r.data["code"]) == (409, "too_many_pending")


def test_t8_expiry_and_return_at_the_same_price(api):
    o = waiting(api)
    assert services.expire_due() == 0
    Order.objects.update(awaiting_since=timezone.now() - timedelta(hours=48, minutes=1))
    assert services.expire_due() == 1 and services.expire_due() == 0
    assert api.get(url(o)).data["status"] == "expired"
    PriceRule.objects.update(amount=9000)
    r = api.post(url(o, "reopen/"))
    assert r.data["status"] == "awaiting_payment" and r.data["amount"] == 4200 and services.expire_due() == 0
    assert list(Payment.objects.order_by("pk").values_list("status", flat=True)) == ["void", "pending"]


def test_after_checkout_nothing_can_be_edited_or_deleted(api):
    o = waiting(api)
    assert api.patch(url(o), {"topic": "Yangi mavzu"}, format="json").status_code == 409
    assert api.patch(url(o, "outline/"), {"items": api.get(url(o, "outline/")).data["items"]}, format="json").status_code == 409
    assert api.delete(url(o)).status_code == 409
    assert api.delete(url(ready(api))).status_code == 204


# ── other people's orders (T5) ───────────────────────────────────────────

def test_t5_foreign_order_is_404(api):
    o, other = waiting(api), client(customer(88))
    for method, tail in (("get", ""), ("patch", ""), ("delete", ""), ("get", "outline/"), ("patch", "outline/"), ("post", "outline/generate/"),
                         ("post", "checkout/"), ("post", "reopen/"), ("get", "file/")):
        r = getattr(other, method)(url(o, tail), {}, format="json")
        assert (r.status_code, r.data["code"]) == (404, "not_found"), (method, tail)
    assert other.get(V + "orders/").data == []


# ── file link and personal data ──────────────────────────────────────────

def test_file_link(api):
    o = waiting(api)
    assert api.get(url(o, "file/")).status_code == 409
    api.post(f"{V}test/orders/{o.public_id}/confirm/")
    link = api.get(url(o, "file/")).data
    r = APIClient().get(link["url"])
    assert r.status_code == 200 and r.content[:2] == b"PK" and "attachment" in r["Content-Disposition"] and link["name"] == f"Fotosintez jarayoni (SL-{o.number}).pptx"
    assert APIClient().get(link["url"][:-3] + "aa/").status_code == 404
    assert Event.objects.filter(name="file_downloaded").count() == 1
    o.files.update(expires_at=timezone.now())
    assert api.get(url(o, "file/")).data["code"] == "file_expired" and APIClient().get(link["url"]).status_code == 404


def test_deleting_personal_data(me, api, tmp_path):
    api.patch(V + "me/", {"profile": {"full_name": "Aziza Karimova"}, "language": "uz-Cyrl"}, format="json")
    paid, unpaid, draft = waiting(api), waiting(api), ready(api)
    api.post(f"{V}test/orders/{paid.public_id}/confirm/")
    assert [p for p in tmp_path.rglob("*") if p.is_file()]
    assert api.delete(V + "me/").status_code == 204
    me.refresh_from_db()
    assert (me.telegram_id, me.username, me.first_name) == (None, "", "") and not Profile.objects.exists()
    assert not [p for p in tmp_path.rglob("*") if p.is_file()] and not Order.objects.filter(pk=draft.pk).exists()
    assert Payment.objects.get(order=paid).amount == 4200 and "Fotosintez" not in json.dumps(list(Order.objects.values("topic", "subject")))
    assert Order.objects.get(pk=unpaid.pk).status == "outline_ready" and api.get(V + "me/").status_code == 401


def test_events_and_health(api):
    assert api.post(V + "events/", {"name": "app_open"}, format="json").status_code == 204
    assert api.post(V + "events/", {"name": "payment_confirmed"}, format="json").status_code == 400
    assert APIClient().get(V + "health/").data == {"database": True, "redis": True, "storage": True}
    assert "openapi" in APIClient().get(V + "schema/").content.decode()[:40]
