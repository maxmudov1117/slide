"""Prices and the status table: covered completely, as TZ 13 asks."""

import itertools

import pytest
from django.core.exceptions import ValidationError
from django.db import transaction

from apps.accounts.errors import ApiError
from apps.catalog import services as catalog
from apps.catalog.models import PriceRule
from apps.orders.models import Actor, Order, Status, StatusLog
from apps.orders.transitions import TABLE, By, move
from tests.kit import customer

pytestmark = pytest.mark.django_db
ALLOWED = {
    ("draft", "outline_ready"): "system", ("outline_ready", "draft"): "customer", ("outline_ready", "awaiting_payment"): "customer", ("outline_ready", "queued"): "customer",
    ("awaiting_payment", "outline_ready"): "customer", ("awaiting_payment", "queued"): "operator customer", ("awaiting_payment", "rejected"): "operator",
    ("awaiting_payment", "expired"): "system", ("rejected", "awaiting_payment"): "customer operator", ("expired", "awaiting_payment"): "customer operator",
    ("queued", "generating"): "system", ("generating", "done"): "system", ("generating", "failed"): "system", ("failed", "queued"): "operator customer",
    ("failed", "refunded"): "operator", ("done", "refunded"): "operator", ("done", "queued"): "operator customer", ("generating", "review"): "system", ("review", "done"): "operator", ("review", "queued"): "operator", ("review", "failed"): "operator", ("failed", "cancelled"): "operator system", ("done", "cancelled"): "operator",
    ("generating", "preview"): "system", ("preview", "awaiting_payment"): "customer", ("preview", "queued"): "customer", ("awaiting_payment", "preview"): "customer system", ("awaiting_payment", "done"): "operator customer",
}


def test_every_pair_of_statuses_for_every_actor():
    """Written out from TZ 7 (and the free first presentation) on purpose, not read from the code: 13 x 13 x 3 combinations."""
    o = Order.objects.create(user=customer(), subject="A", topic="B")
    assert len(TABLE) == 28
    for a, b, who in itertools.product(Status.values, Status.values, Actor.values):
        Order.objects.filter(pk=o.pk).update(status=a)
        o.refresh_from_db()
        if who in ALLOWED.get((a, b), "").split():
            move(o, b, By(who, 5), "sabab")
            o.refresh_from_db()
            last = o.log.last()
            assert o.status == b and (last.from_status, last.to_status, last.actor_type, last.actor_id, last.reason) == (a, b, who, 5, "sabab")
        else:
            n = StatusLog.objects.count()
            with pytest.raises(ApiError) as e:
                move(o, b, By(who))
            assert (e.value.code, e.value.status) == ("invalid_transition", 409) and StatusLog.objects.count() == n


def test_log_cannot_be_changed():
    o = Order.objects.create(user=customer(), subject="A", topic="B")
    move(o, "outline_ready", By("system"))
    with pytest.raises(TypeError):
        o.log.get().save()


@pytest.mark.django_db(transaction=True)
def test_move_needs_a_transaction():
    o = Order.objects.create(user=customer(), subject="A", topic="B")
    with pytest.raises(RuntimeError):
        move(o, "outline_ready", By("system"))
    with transaction.atomic():
        move(o, "outline_ready", By("system"))


@pytest.mark.parametrize("slides", [5, 6, 10, 29, 30])
@pytest.mark.parametrize("tier", ["simple", "premium"])
def test_price_per_slide(slides, tier):
    assert catalog.price(slides, tier) == slides * 700


@pytest.mark.parametrize("slides", [0, 4, 31])
def test_price_outside_the_limits(slides):
    with pytest.raises(ValidationError):
        catalog.price(slides, "simple")


def test_fixed_amount_ranges():
    PriceRule.objects.filter(tier_id="premium").delete()
    PriceRule.objects.create(tier_id="premium", min_slides=5, max_slides=10, amount=15000)
    PriceRule.objects.create(tier_id="premium", min_slides=11, max_slides=30, amount=25000)
    PriceRule.objects.create(tier_id="premium", min_slides=5, max_slides=30, amount=1, is_active=False)
    assert [catalog.price(n, "premium") for n in (5, 10, 11, 30)] == [15000, 15000, 25000, 25000]


@pytest.mark.parametrize("ranges,ok", [([(5, 30)], True), ([(11, 30), (5, 10)], True), ([(5, 10), (10, 30)], False), ([(5, 10), (12, 30)], False),
                                       ([(6, 30)], False), ([(5, 29)], False), ([], False)])
def test_price_table_has_no_overlap_and_no_hole(ranges, ok):
    if ok:
        catalog.check_ranges(ranges)
    else:
        with pytest.raises(ValidationError):
            catalog.check_ranges(ranges)


def test_matching_themes_come_first():
    assert catalog.suited("Biologiya")[0].code == "tabiat_01" and catalog.suited("Дастурлаш")[0].code == "tech_01" and len(catalog.suited("")) == 42
