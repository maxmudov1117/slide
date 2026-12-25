from django.db import transaction

from .errors import ApiError
from .models import Customer, Language, Profile

LANGS = {"ru": Language.RU}


def sign_in(user: dict) -> Customer:
    """Create the customer on the first visit; later only refresh what Telegram tells us."""
    fresh = {"username": (user.get("username") or "")[:64], "first_name": (user.get("first_name") or "")[:128]}
    if user.get("allows_write_to_pm"):
        fresh["can_write"] = True
    customer, _ = Customer.objects.update_or_create(
        telegram_id=int(user["id"]), defaults=fresh,
        create_defaults={**fresh, "language": LANGS.get(user.get("language_code") or "", Language.UZ)})
    Profile.objects.get_or_create(user=customer)
    if customer.is_blocked:
        raise ApiError("user_blocked")
    return customer


@transaction.atomic
def forget(customer: Customer) -> None:
    """Delete personal data and files; payments stay, without a person attached (TZ 12)."""
    from apps.orders import services as orders

    customer = Customer.objects.select_for_update().get(pk=customer.pk)
    from apps.orders import subscriptions

    if customer.balance:
        raise ApiError("balance_left")  # deleting the account must not swallow money
    subscriptions.forget(customer)
    orders.forget_orders(customer)
    Profile.objects.filter(user=customer).delete()
    customer.telegram_id, customer.username, customer.first_name, customer.can_write = None, "", "", False
    customer.save()
