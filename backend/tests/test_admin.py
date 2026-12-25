"""The superadmin panel: two-step sign-in, and prices that cannot be saved with a hole."""

import io
from datetime import timedelta

import pytest
from django.contrib import admin
from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.test import Client
from django.utils import timezone
from django_otp.oath import totp

from apps.accounts.models import SiteSettings
from apps.catalog.models import PriceRule
from apps.orders import balance, services
from apps.orders.models import AiCall, Order
from apps.panel import stats
from apps.panel.site import SafePanel
from tests.kit import client, customer, operator, waiting

pytestmark = pytest.mark.django_db(transaction=True)


@pytest.fixture
def boss():
    return get_user_model().objects.create_superuser("boss", "", "parol-123456")


@pytest.fixture
def two_step():
    site = admin.site._wrapped if hasattr(admin.site, "_wrapped") else admin.site
    old = site.__class__
    site.__class__ = SafePanel
    yield
    site.__class__ = old


def test_password_alone_is_not_enough(boss, two_step):
    c = Client()
    c.force_login(boss)
    assert c.get("/boshqaruv/").status_code == 302
    call_command("admin_otp", "boss", stdout=io.StringIO())
    c, device = Client(), boss.totpdevice_set.get()
    r = c.post("/boshqaruv/login/?next=/boshqaruv/", {"username": "boss", "password": "parol-123456", "otp_device": device.persistent_id, "otp_token": f"{totp(device.bin_key):06}", "next": "/boshqaruv/"})
    assert r.status_code == 302, r.context["form"].errors
    assert c.get("/boshqaruv/").status_code == 200


def test_every_page_opens(boss, telegram, quick, no_convert):
    o = waiting(client(customer()))
    SiteSettings.load()
    c = Client()
    c.force_login(boss)
    for page in ("", "catalog/pricetier/", "catalog/pricetier/simple/change/", "catalog/theme/", "accounts/customer/", "accounts/operator/add/", "accounts/sitesettings/1/change/", "orders/order/", f"orders/order/{o.pk}/change/", "orders/event/", "orders/plan/", "orders/subscription/", "orders/topup/", "orders/balanceentry/", "orders/freedeck/", "auth/user/", "otp_totp/totpdevice/", "pul/"):
        assert c.get("/boshqaruv/" + page).status_code == 200, page


@pytest.mark.parametrize("last,ok", [(30, True), (29, False)])
def test_price_table_with_a_hole_is_not_saved(boss, last, ok):
    rule, c = PriceRule.objects.get(tier_id="simple"), Client()
    c.force_login(boss)
    r = c.post("/boshqaruv/catalog/pricetier/simple/change/", {
        "code": "simple", "rules-TOTAL_FORMS": 1, "rules-INITIAL_FORMS": 1, "rules-0-id": rule.pk, "rules-0-tier": "simple", "rules-0-min_slides": 5, "rules-0-max_slides": last,
        "rules-0-amount": 800, "rules-0-per_slide": "on", "rules-0-is_active": "on"})
    rule.refresh_from_db()
    assert (r.status_code, rule.amount) == ((302, 800) if ok else (200, 700))


def test_translations_are_compiled():
    from scripts.locale import FILE, build

    assert FILE.with_suffix(".mo").read_bytes() == build(FILE.read_text())


def test_report_counts_real_money_once(boss, telegram, quick, no_convert):
    """A top-up is income; the order then paid from the balance is not. A card refund takes the money out again."""
    op, c, today = operator(), customer(), timezone.localdate()
    top = balance.request_topup(c, 20_000)
    balance.confirm_topup(top.pk, op)
    first = waiting(client(c))
    services.pay_from_balance(first.pk)
    assert stats.money(today, today)["total"]["income"] == 20_000

    second = waiting(client(customer(78)))
    services.confirm(second.pk, op)
    second.refresh_from_db()
    assert stats.money(today, today)["total"]["net"] == 20_000 + second.price
    services.refund(second.pk, op)
    t = stats.money(today, today)["total"]
    assert (t["income"], t["back"], t["net"]) == (20_000 + second.price, second.price, 20_000)
    assert stats.money(today - timedelta(days=3), today - timedelta(days=1))["total"]["income"] == 0


def test_cost_in_soms_needs_a_rate(db):
    today, s = timezone.localdate(), SiteSettings.load()
    AiCall.objects.create(task="content", model="m", tokens_in=1, tokens_out=1, cost="0.5")
    assert stats.money(today, today)["total"]["left"] is None
    s.usd_rate = 12_000
    s.save()
    t = stats.money(today, today)["total"]
    assert (t["ai_sum"], t["left"]) == (6000, -6000)


def test_today_shows_what_waits(boss, telegram, quick, no_convert):
    c = Client()
    c.force_login(boss)
    assert "Hozir hech narsa kutmayapti" in c.get("/boshqaruv/").content.decode()
    o = waiting(client(customer()))
    page = c.get("/boshqaruv/").content.decode()
    assert "To‘lov tasdig‘i" in page and o.code in page and o.topic in page
    assert o.code in c.get("/boshqaruv/orders/order/?status__exact=awaiting_payment").content.decode()


def test_title_page_data_stays_out_of_the_panel(boss):
    o = Order.objects.create(user=customer(), product="coursework", topic="Kredit", subject="Bank", number=5, slides_count=33, status="done", work={"kind": "kurs", "author": "Maxfiy Ismov"})
    c = Client()
    c.force_login(boss)
    page = c.get(f"/boshqaruv/orders/order/{o.pk}/change/").content.decode()
    assert "Kredit" in page and "33 bet" in page and "Maxfiy" not in page


@pytest.mark.parametrize("days,rows", [("7", 7), ("90", 90), ("abc", 30), ("99999", 30)])
def test_report_periods(boss, days, rows):
    c = Client()
    c.force_login(boss)
    r = c.get(f"/boshqaruv/pul/?kun={days}")
    assert r.status_code == 200 and len(r.context["rows"]) == rows


def test_report_needs_the_second_step(boss, two_step):
    c = Client()
    c.force_login(boss)
    assert c.get("/boshqaruv/pul/").status_code == 302
