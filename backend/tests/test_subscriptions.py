"""Plans: O1-O14 of docs/TZ-OBUNA.docx and the owner's corrections of 2026-12-25."""

import io
import itertools
import threading
from datetime import timedelta

import pytest
from django.contrib.auth import get_user_model
from django.db import IntegrityError, connection, transaction
from django.test import Client
from django.utils import timezone
from pptx import Presentation

from apps.accounts.errors import ApiError
from apps.accounts.models import Customer, SiteSettings
from apps.bots import admin_bot
from apps.decks.ai import AiError
from apps.orders import balance, generation, monitor, services, storage, subscriptions, tasks
from apps.orders.models import AiCall, BalanceEntry, GeneratedFile, Order, Plan, Status, Subscription, UsageEntry
from tests.kit import client, customer, operator, ready, says, tap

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
    assert subscriptions.mismatches() == []


def rich(me, op, amount=200000):
    balance.confirm_topup(balance.request_topup(me, amount).pk, op)


def plan(me, op, code="standard") -> Subscription:
    return subscriptions.confirm(subscriptions.buy(me, Plan.objects.get(code=code), False).pk, op)


def limit(me, n):
    """Leave exactly n slides, the way an earlier order would."""
    s = subscriptions.current(me)
    spent = s.remaining - n
    Subscription.objects.filter(pk=s.pk).update(committed=s.committed + spent)
    UsageEntry.objects.create(subscription=s, kind="reserve", amount=spent)
    UsageEntry.objects.create(subscription=s, kind="commit", amount=spent)


def go(api, **form):
    o = ready(api, **form)
    r = api.post(f"{V}orders/{o.public_id}/checkout/")
    o.refresh_from_db()
    return o, r


def move_time(sub, **ago):
    Subscription.objects.filter(pk=sub.pk).update(starts_at=sub.starts_at - timedelta(**ago), ends_at=sub.ends_at - timedelta(**ago))


def test_o1_buying_through_the_admin(telegram, api, me, op):
    r = api.post(V + "subscriptions/", {"plan": "standard"}, format="json").data
    assert r["current"] is None and "Menga ⭐ Standart obuna kerak: 30 kun, 60 ta slayd (33 000 so'm)." in r["pending"]["message"]
    sub = Subscription.objects.get()
    assert telegram.of("admin", "sendMessage")[-1]["text"].startswith(f"⭐ {sub.code} · Standart · 33 000 so‘m") and "yangi obuna" in telegram.of("admin", "sendMessage")[-1]["text"]
    admin_bot.handle(tap(op.telegram_id, f"uc:{sub.pk}"))
    assert api.get(V + "me/").data["subscription"] is None
    admin_bot.handle(tap(op.telegram_id, f"uy:{sub.pk}"))
    got = api.get(V + "me/").data["subscription"]
    assert (got["remaining"], got["limit"], got["includes_premium"]) == (60, 60, True)
    assert telegram.of("customer", "sendMessage")[-1]["text"].startswith("Standart yoqildi: 60 ta slayd, ")
    # O3: the second tap
    admin_bot.handle(tap(op.telegram_id, f"uy:{sub.pk}"))
    assert telegram.of("admin", "answerCallbackQuery")[-1]["text"] == "Allaqachon tasdiqlangan" and Subscription.objects.filter(status="active").count() == 1


def test_balance_buys_at_once(telegram, api, me, op):
    rich(me, op, 40000)
    r = api.post(V + "subscriptions/", {"plan": "standard", "from_balance": True}, format="json").data
    assert r["current"]["remaining"] == 60 and api.get(V + "me/").data["balance"] == 7000
    r = api.post(V + "subscriptions/", {"plan": "pro", "from_balance": True}, format="json")
    assert r.data["code"] == "low_balance" and Subscription.objects.count() == 1


def test_a_deck_from_the_plan(telegram, api, me, op):
    plan(me, op)
    o = ready(api, slides_count=12, theme="tech_01")
    q = api.get(f"{V}orders/{o.public_id}/outline/").data
    assert (q["mode"], q["left"], q["amount"]) == ("plan", 60, 0)
    assert api.post(f"{V}orders/{o.public_id}/checkout/").data["payment"] is None
    o.refresh_from_db()
    s = subscriptions.current(me)
    assert o.status == "done" and (s.reserved, s.committed, s.remaining) == (0, 12, 48)
    last = Presentation(io.BytesIO(storage.read(GeneratedFile.objects.get()))).slides[11]
    assert not any(x.name == "watermark" for x in last.shapes)  # no "Yopdim" for subscribers


def test_a_subscriber_gets_the_file_not_a_look(telegram, op):
    fresh = customer(88, free=True)
    plan(fresh, op)
    o, _ = go(client(fresh))
    assert o.subscription and o.status == "done" and subscriptions.current(fresh).remaining == 54 and services.has_free(fresh)


def test_a_plan_opens_the_free_deck_without_the_mark(telegram, op, monkeypatch):
    """The same slides are built again, the AI is not paid twice, and a subscriber's file carries no Yopdim."""
    import io

    from pptx import Presentation

    fresh = customer(88, free=True)
    api = client(fresh)
    o, _ = go(api)
    deck = o.jobs.get().deck
    assert o.status == "preview"
    plan(fresh, op)
    monkeypatch.setattr("apps.orders.generation.make_slides", lambda *a, **k: pytest.fail("the AI was asked again"))
    r = api.post(f"{V}orders/{o.public_id}/unlock/")
    o.refresh_from_db()
    assert r.status_code == 200 and o.status == "done" and o.subscription and subscriptions.current(fresh).remaining == 54 and o.preview_pages == 0
    assert o.jobs.last().deck == deck
    slides = Presentation(io.BytesIO(storage.read(storage.current_file(o)))).slides
    assert "watermark" not in [x.name for x in slides[len(slides) - 1].shapes]


def test_coursework_is_not_part_of_a_plan(telegram, api, me, op):
    plan(me, op, "pro")
    r = api.post(V + "price/", {"product": "coursework", "slides_count": 25}, format="json").data
    assert (r["mode"], r["amount"]) == ("pay", 25000)


def test_o2_the_last_slides_go_to_one_order(telegram, api, me, op, monkeypatch):
    monkeypatch.setattr("apps.orders.tasks.generate_deck.delay", lambda *a: None)
    plan(me, op)
    orders = [ready(api, slides_count=10) for _ in range(2)]
    limit(me, 10)
    gate = threading.Barrier(2)

    def press(o):
        gate.wait()
        services.checkout(o.pk)
        connection.close()

    ts = [threading.Thread(target=press, args=(o,)) for o in orders]
    [t.start() for t in ts]
    [t.join() for t in ts]
    # the second one is not refused: it is offered for money, and nothing is taken without another tap
    assert sorted(Order.objects.values_list("status", "price")) == [("awaiting_payment", 7000), ("queued", 0)]
    assert subscriptions.current(me).remaining == 0


def test_the_database_itself_refuses_a_negative_rest(telegram, me, op):
    s = plan(me, op)
    with pytest.raises(IntegrityError), transaction.atomic():
        Subscription.objects.filter(pk=s.pk).update(reserved=61)
    Subscription.objects.filter(pk=s.pk).update(granted=20, committed=80)  # what the superadmin added can really be used
    Subscription.objects.filter(pk=s.pk).update(granted=0, committed=0)


def test_too_little_left(telegram, api, me, op):
    plan(me, op)
    limit(me, 4)
    r = api.post(V + "price/", {"slides_count": 6}, format="json").data
    assert (r["mode"], r["why"], r["left"], r["amount"]) == ("pay", "limit", 4, 4200)


def test_o10_premium_design_outside_the_plan(telegram, api, me, op):
    plan(me, op, "start")
    o, r = go(api, theme="tech_01")
    assert o.status == "awaiting_payment" and r.data["amount"] == 4200 and subscriptions.current(me).remaining == 30


def test_o4_o5_renewal(telegram, api, me, op):
    first = plan(me, op)
    second = plan(me, op, "pro")
    assert second.status == "scheduled" and second.starts_at == first.ends_at and "boshlanadi" in telegram.of("customer", "sendMessage")[-1]["text"]
    assert api.post(V + "subscriptions/", {"plan": "pro"}, format="json").data["code"] == "period_already_scheduled"
    move_time(first, days=30, minutes=5)
    got = subscriptions.current(me)
    first.refresh_from_db()
    assert (first.status, got.pk) == ("ended", second.pk) and got.starts_at == first.ends_at and got.ends_at == first.ends_at + timedelta(days=30)
    third = plan(me, op, "start")
    r = api.post(f"{V}subscriptions/{third.public_id}/start-now/").data
    got.refresh_from_db()
    assert r["current"]["name"] == "Start" and got.status == "ended" and api.post(f"{V}subscriptions/{third.public_id}/start-now/").status_code == 409


def test_o6_the_order_outlives_the_period(telegram, api, me, op, monkeypatch):
    held = []
    monkeypatch.setattr(tasks.generate_deck, "delay", lambda *a: held.append(a))
    s = plan(me, op)
    o, _ = go(api)
    move_time(s, days=31)
    assert subscriptions.current(me) is None
    tasks.generate_deck(o.pk)
    o.refresh_from_db()
    s.refresh_from_db()
    assert o.status == "done" and (s.status, s.committed, s.reserved) == ("ended", 6, 0)


@pytest.fixture
def broken(monkeypatch):
    real = generation.get_provider
    state = {"on": True}

    def provider():
        if state["on"]:
            raise AiError("invalid")
        return real()

    def switch(on):
        state["on"] = on

    monkeypatch.setattr(generation, "get_provider", lambda: provider())
    switch(False)
    return switch


def test_o7_a_repeat_costs_nothing_more(telegram, api, me, op, broken):
    plan(me, op)
    o = ready(api)
    broken(True)
    api.post(f"{V}orders/{o.public_id}/checkout/")
    o.refresh_from_db()
    assert o.status == "failed" and subscriptions.current(me).reserved == 6
    assert "obunadan" in telegram.of("admin", "sendMessage")[-1]["text"] and "Slaydlarni qaytarish" in str(telegram.of("admin", "sendMessage")[-1]["reply_markup"])
    broken(False)
    assert api.post(f"{V}orders/{o.public_id}/reopen/").status_code == 200
    services.rerun(o.pk, op)
    o.refresh_from_db()
    s = subscriptions.current(me)
    assert o.status == "done" and (s.reserved, s.committed) == (0, 6)


def test_o8_a_failed_order_gives_the_slides_back(telegram, api, me, op, broken):
    plan(me, op)
    o = ready(api)
    broken(True)
    api.post(f"{V}orders/{o.public_id}/checkout/")
    services.cancel_forgotten()
    o.refresh_from_db()
    assert o.status == "failed"  # not yet a day
    o.log.update(created_at=timezone.now() - timedelta(hours=25))
    services.cancel_forgotten()
    services.cancel_forgotten()
    o.refresh_from_db()
    assert o.status == "cancelled" and subscriptions.current(me).remaining == 60
    assert telegram.of("customer", "sendMessage")[-1]["text"] == f"{o.code} bekor qilindi, slaydlar obunangizga qaytdi."


def test_slides_of_a_bad_file_come_back_once(telegram, api, me, op):
    plan(me, op)
    o, _ = go(api)
    admin_bot.handle(tap(op.telegram_id, f"z:{o.pk}"))
    for _ in range(2):
        admin_bot.handle(tap(op.telegram_id, f"zy:{o.pk}"))
    s = subscriptions.current(me)
    o.refresh_from_db()
    assert (s.committed, s.remaining, o.status) == (0, 60, "cancelled") and not api.get(f"{V}orders/{o.public_id}/").data["has_file"]


def test_slides_of_a_finished_period_come_back_as_money(telegram, api, me, op):
    s = plan(me, op)
    o, _ = go(api)
    move_time(s, days=31)
    services.cancel(o.pk, services.by_operator(op), "x")
    me.refresh_from_db()
    assert me.balance == 3300 and "balansingizga" in telegram.of("customer", "sendMessage")[-1]["text"]  # 6 of 60 slides for 33 000


def test_o9_a_new_price_is_for_new_requests(telegram, api, me, op):
    api.post(V + "subscriptions/", {"plan": "standard"}, format="json")
    Plan.objects.filter(code="standard").update(price=99000, slide_limit=5)
    old = Subscription.objects.get()
    subscriptions.confirm(old.pk, op)
    assert (subscriptions.current(me).price, subscriptions.current(me).remaining) == (33000, 60)


def test_an_old_request_does_not_keep_an_old_price(telegram, api, me, op):
    api.post(V + "subscriptions/", {"plan": "standard"}, format="json")
    Subscription.objects.update(created_at=timezone.now() - timedelta(hours=49))
    tasks.expire_orders()
    Plan.objects.filter(code="standard").update(price=40000)
    r = api.post(V + "subscriptions/", {"plan": "standard"}, format="json").data
    assert r["pending"]["price"] == 40000 and list(Subscription.objects.order_by("pk").values_list("status", flat=True)) == ["expired_request", "pending"]


def test_o11_time_is_checked_without_the_background_task(telegram, api, me, op):
    s = plan(me, op)
    move_time(s, days=30, minutes=1)
    o, r = go(api)
    assert o.status == "awaiting_payment" and r.data["amount"] == 4200


def test_o12_reminders(telegram, api, me, op, monkeypatch):
    monkeypatch.setattr(tasks.timezone, "localtime", lambda *a: timezone.now().replace(hour=12))
    said = lambda: [m["text"] for m in telegram.of("customer", "sendMessage")]  # noqa: E731
    s = plan(me, op)
    n = len(said())
    tasks.remind_subscribers()
    assert len(said()) == n
    limit(me, 12)
    move_time(s, days=27, hours=12)
    for _ in range(2):
        tasks.remind_subscribers()
    assert len(said()) == n + 1 and "tugaydi, 12 ta slayd qoldi" in said()[-1]
    plan(me, op)
    n = len(said())
    s.refresh_from_db()
    move_time(s, days=2)
    tasks.remind_subscribers()
    assert len(said()) == n + 1 and said()[-1] == "Obunada 12 ta slayd qoldi."  # the next period is paid, so nothing "ends"
    api.patch(V + "me/", {"usage_reminders": False}, format="json")
    limit(me, 0)
    tasks.remind_subscribers()
    assert len(said()) == n + 1


def test_no_reminders_at_night(telegram, me, op, monkeypatch):
    plan(me, op)
    limit(me, 0)
    n = len(telegram.calls)
    monkeypatch.setattr(tasks.timezone, "localtime", lambda *a: timezone.now().replace(hour=22))
    tasks.remind_subscribers()
    assert len(telegram.calls) == n


def test_o13_somebody_elses_period(telegram, api, me, op):
    s, other = plan(me, op), client(customer(88))
    for r in (other.delete(f"{V}subscriptions/{s.public_id}/"), other.post(f"{V}subscriptions/{s.public_id}/refund/"), other.post(f"{V}subscriptions/{s.public_id}/start-now/")):
        assert r.status_code == 404
    assert other.get(V + "subscriptions/").data["current"] is None


def test_refund_rules(telegram, api, me, op):
    s = plan(me, op)
    url = f"{V}subscriptions/{s.public_id}/refund/"
    go(api)
    assert api.post(url).status_code == 409  # used
    later = plan(me, op, "start")
    assert api.post(f"{V}subscriptions/{later.public_id}/refund/").status_code == 200
    me.refresh_from_db()
    assert me.balance == 18000 and BalanceEntry.objects.first().kind == "refund"
    other = customer(88)
    s = plan(other, op)
    move_time(s, hours=25)
    with pytest.raises(ApiError):
        subscriptions.refund(s.pk)
    third = customer(99)
    s = plan(third, op)
    admin_bot.handle(tap(op.telegram_id, f"uq:{s.pk}"))
    admin_bot.handle(tap(op.telegram_id, f"uq:{s.pk}"))
    third.refresh_from_db()
    assert third.balance == 33000 and subscriptions.current(third) is None


def test_only_three_at_a_time(telegram, api, me, op, monkeypatch):
    monkeypatch.setattr("apps.orders.tasks.generate_deck.delay", lambda *a: None)
    plan(me, op)
    for _ in range(3):
        go(api)
    o, r = go(api)
    assert r.data["code"] == "too_many_queued" and o.status == "outline_ready" and subscriptions.current(me).reserved == 18


def test_more_outlines_for_subscribers(telegram, api, me, op):
    plan(me, op)
    AiCall.objects.create(task="content", model="m", tokens_in=1, tokens_out=1, cost=100)  # the daily budget does not stop what is paid
    for _ in range(15):
        ready(api)
    r = api.post(V + "orders/", {"subject": "Bio", "topic": "Fotosintez"}, format="json")
    assert api.post(f"{V}orders/{r.data['id']}/outline/generate/").data["code"] == "outline_limit"


def test_switch(telegram, api, me, op, settings):
    s = plan(me, op)
    settings.TEST_MODE = False
    assert api.get(V + "plans/").data == [] and api.post(V + "subscriptions/", {"plan": "pro"}, format="json").status_code == 404
    assert api.get(V + "me/").data["plans_on"] is False and subscriptions.current(me).pk == s.pk  # what was bought keeps working
    SiteSettings.load()
    SiteSettings.objects.update(subscriptions_enabled=True)
    assert [(p["slide_limit"], p["full_price"]) for p in api.get(V + "plans/").data] == [(30, 21000), (60, 42000), (120, 84000)]


def test_superadmin_adds_slides_and_days(telegram, me, op):
    s = plan(me, op)
    after = plan(me, op)
    boss = get_user_model().objects.create_superuser("boss", "", "x")
    c = Client()
    c.force_login(boss)
    empty = {f"{p}-{k}": 0 for p in ("entries", "log") for k in ("TOTAL_FORMS", "INITIAL_FORMS")}
    url = f"/boshqaruv/orders/subscription/{s.pk}/change/"
    assert c.post(url, {**empty, "add_slides": 20, "add_days": 0, "why": ""}).status_code == 200
    assert c.post(url, {**empty, "add_slides": 20, "add_days": 5, "why": "uzilish uchun"}).status_code == 302
    end = s.ends_at + timedelta(days=5)
    s.refresh_from_db()
    after.refresh_from_db()
    assert (s.remaining, s.granted, s.ends_at) == (80, 20, end) and after.starts_at == end and after.ends_at - after.starts_at == timedelta(days=30)
    assert "boss: uzilish uchun" in UsageEntry.objects.get(kind="grant").reason


def test_operator_commands(telegram, me, op):
    s = plan(me, op)
    move_time(s, days=28)
    admin_bot.handle(says(op.telegram_id, "/obunalar"))
    assert "Faol: 1" in telegram.of("admin", "sendMessage")[-1]["text"] and s.code in telegram.of("admin", "sendMessage")[-1]["text"]
    admin_bot.handle(says(op.telegram_id, s.code))
    assert "Qoldi: 60/60" in telegram.of("admin", "sendMessage")[-1]["text"]
    admin_bot.handle(says(op.telegram_id, "/bugun"))
    assert "Obuna: 33 000 so‘m" in telegram.of("admin", "sendMessage")[-1]["text"]
    admin_bot.handle(tap(555, f"uq:{s.pk}"))
    s.refresh_from_db()
    assert s.status == "active"


def test_deleting_the_account(telegram, api, me, op):
    plan(me, op)
    later = plan(me, op)
    go(api)
    assert api.delete(V + "me/").data["code"] == "balance_left"
    subscriptions.refund(later.pk)
    assert api.delete(V + "me/").data["code"] == "balance_left"
    balance.pay_out(me.pk, 33000, op)
    assert api.delete(V + "me/").status_code == 204 and Subscription.objects.filter(status="active").count() == 0


def test_journal_is_compared_every_time(telegram, me, op):
    s = plan(me, op)
    Subscription.objects.filter(pk=s.pk).update(committed=3)
    assert s.code in monitor.problems()["plans"]
    Subscription.objects.filter(pk=s.pk).update(committed=0)
    with pytest.raises(TypeError):
        e = UsageEntry.objects.create(subscription=s, kind="grant", amount=0)
        e.save()


def test_every_move_of_a_period(me):
    """Written out from the specification: 8 x 8 states x 3 actors."""
    allowed = {("pending", "active"): "operator customer", ("pending", "scheduled"): "operator customer", ("pending", "rejected"): "operator", ("pending", "expired_request"): "system", ("pending", "cancelled"): "customer",
               ("scheduled", "active"): "system customer", ("scheduled", "refunded"): "customer operator", ("active", "ended"): "system customer", ("active", "refunded"): "customer operator"}
    p = Plan.objects.get(code="pro")
    s = Subscription.objects.create(user=me, plan=p, name="x", price=1, days=30, slide_limit=5, includes_premium=False)
    for a, b, who in itertools.product(Subscription.State.values, Subscription.State.values, ("customer", "operator", "system")):
        Subscription.objects.filter(pk=s.pk).update(status=a)
        s.refresh_from_db()
        if who in allowed.get((a, b), "").split():
            subscriptions.move(s, b, services.By(who, 1))
            assert s.status == b
        else:
            with pytest.raises(ApiError):
                subscriptions.move(s, b, services.By(who, 1))
    Subscription.objects.filter(pk=s.pk).update(status="cancelled")


def test_o14_old_orders_are_untouched(telegram, api):
    o, _ = go(api)
    assert o.subscription_id is None and Customer.objects.get().usage_reminders and api.get(f"{V}orders/{o.public_id}/").data["mode"] == "pay" and o.status == Status.AWAITING_PAYMENT
