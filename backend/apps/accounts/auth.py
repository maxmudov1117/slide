"""Telegram sign-in: initData is checked here, then a 12-hour JWT is used."""

import hashlib
import hmac
import json
import time
from urllib.parse import parse_qsl

import jwt
from django.conf import settings
from rest_framework.authentication import BaseAuthentication
from rest_framework.permissions import BasePermission
from rest_framework.throttling import SimpleRateThrottle

from .errors import ApiError
from .models import Customer

INIT_DATA_AGE = 3600
TOKEN_AGE = 12 * 3600


def check_init_data(raw: str) -> dict:
    """Returns the Telegram user object, or raises auth_invalid."""
    token = settings.CUSTOMER_BOT_TOKEN
    try:
        fields = dict(parse_qsl(raw, keep_blank_values=True, strict_parsing=True))
        given = fields.pop("hash")
        age = time.time() - int(fields["auth_date"])
        user = json.loads(fields["user"])
        int(user["id"])
    except (KeyError, ValueError, TypeError) as e:
        raise ApiError("auth_invalid") from e
    secret = hmac.new(b"WebAppData", token.encode(), hashlib.sha256).digest()
    check = "\n".join(f"{k}={v}" for k, v in sorted(fields.items()))
    good = hmac.new(secret, check.encode(), hashlib.sha256).hexdigest()
    if not token or not hmac.compare_digest(good, given) or not -60 <= age <= INIT_DATA_AGE:
        raise ApiError("auth_invalid")
    return user


def issue_token(customer: Customer) -> str:
    now = int(time.time())
    return jwt.encode({"sub": str(customer.pk), "tg": customer.telegram_id, "iat": now, "exp": now + TOKEN_AGE}, settings.SECRET_KEY, "HS256")


class CustomerAuthentication(BaseAuthentication):
    def authenticate(self, request):
        head = request.headers.get("Authorization", "")
        if not head.startswith("Bearer "):
            return None
        try:
            data = jwt.decode(head[7:], settings.SECRET_KEY, ["HS256"], options={"require": ["exp", "sub"]})
            # telegram_id is part of the check: a deleted account must not come back through an old token
            customer = Customer.objects.get(pk=int(data["sub"]), telegram_id=data["tg"], telegram_id__isnull=False)
        except (jwt.PyJWTError, Customer.DoesNotExist, KeyError, ValueError) as e:
            raise ApiError("auth_invalid") from e
        if customer.is_blocked:
            raise ApiError("user_blocked")
        return customer, None

    def authenticate_header(self, request):
        return "Bearer"


class IsCustomer(BasePermission):
    def has_permission(self, request, view):
        return isinstance(request.user, Customer)


class CustomerThrottle(SimpleRateThrottle):
    scope = "customer"

    def get_cache_key(self, request, view):
        return f"throttle:c:{request.user.pk}" if isinstance(request.user, Customer) else None


class AuthThrottle(SimpleRateThrottle):
    scope = "auth"

    def get_cache_key(self, request, view):
        return f"throttle:a:{self.get_ident(request)}"
