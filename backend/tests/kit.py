"""Shared helpers of the server tests."""

import hashlib
import hmac
import json
import time
from urllib.parse import urlencode

from rest_framework.test import APIClient

from apps.accounts.auth import issue_token
from apps.accounts.models import Customer, Operator, Profile
from apps.orders.models import FreeDeck, Order
from apps.orders.services import _person

TOKEN = "123:test"
FORM = {"subject": "Biologiya", "topic": "Fotosintez jarayoni", "slides_count": 6}


def init_data(user: dict, age: int = 0, token: str = TOKEN) -> str:
    fields = {"auth_date": str(int(time.time()) - age), "query_id": "q", "user": json.dumps(user)}
    secret = hmac.new(b"WebAppData", token.encode(), hashlib.sha256).digest()
    fields["hash"] = hmac.new(secret, "\n".join(f"{k}={v}" for k, v in sorted(fields.items())).encode(), hashlib.sha256).hexdigest()
    return urlencode(fields)


def customer(tg: int = 77, free: bool = False, **kw) -> Customer:
    c = Customer.objects.create(telegram_id=tg, first_name="Aziza", username="aziza", **kw)
    Profile.objects.create(user=c)
    if not free:
        FreeDeck.objects.create(person=_person(c))
    return c


def client(c: Customer) -> APIClient:
    api = APIClient()
    api.credentials(HTTP_AUTHORIZATION=f"Bearer {issue_token(c)}")
    return api


def operator(tg: int = 900, name: str = "Bek") -> Operator:
    return Operator.objects.create(telegram_id=tg, name=name)


def ready(api: APIClient, **form) -> Order:
    """An order with an outline and a theme, one tap before checkout."""
    r = api.post("/api/v1/orders/", {**FORM, "theme": "tabiat_01", **form}, format="json")
    assert r.status_code == 201, r.data
    url = f"/api/v1/orders/{r.data['id']}/"
    assert api.post(url + "outline/generate/").status_code == 202
    return Order.objects.get(public_id=r.data["id"])


def waiting(api: APIClient, **form) -> Order:
    o = ready(api, **form)
    assert api.post(f"/api/v1/orders/{o.public_id}/checkout/").status_code == 200
    o.refresh_from_db()
    return o


class Telegram:
    """Records every Bot API call. `fail` maps a method to an exception or a list of them."""

    def __init__(self):
        self.calls, self.fail = [], {}

    def __call__(self, bot, method, files=None, timeout=None, **data):
        self.calls.append((bot.name, method, {**data, **({"files": files} if files else {})}))
        e = self.fail.get(method)
        if isinstance(e, list):
            e = e.pop(0) if e else None
        if e:
            raise e
        return {"message_id": len(self.calls)}

    def of(self, bot: str, method: str) -> list[dict]:
        return [d for b, m, d in self.calls if (b, m) == (bot, method)]


def tap(op_id: int, data: str, chat: int | None = None) -> dict:
    return {"callback_query": {"id": "1", "from": {"id": op_id}, "data": data, "message": {"message_id": 5, "chat": {"id": chat or op_id, "type": "private"}}}}


def says(op_id: int, text: str) -> dict:
    return {"message": {"text": text, "from": {"id": op_id}, "chat": {"id": op_id, "type": "private"}}}
