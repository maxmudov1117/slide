import base64
import hashlib
import hmac
import json
import time
from urllib.parse import parse_qsl

from .config import get_settings

MAX_AUTH_AGE = 24 * 3600


class AuthError(Exception):
    pass


def tg_hash(telegram_id: int) -> str:
    key = get_settings().secret_key.encode()
    return hmac.new(key, f"tg:{telegram_id}".encode(), hashlib.sha256).hexdigest()


def _verify(fields: dict[str, str], key: bytes) -> dict[str, str]:
    given = fields.pop("hash", "")
    check = "\n".join(f"{k}={fields[k]}" for k in sorted(fields))
    expected = hmac.new(key, check.encode(), hashlib.sha256).hexdigest()
    if not given or not hmac.compare_digest(expected, given):
        raise AuthError("bad signature")
    try:
        age = time.time() - int(fields.get("auth_date", "0"))
    except ValueError as e:
        raise AuthError("bad auth_date") from e
    if age > MAX_AUTH_AGE or age < -300:
        raise AuthError("expired")
    return fields


def verify_init_data(init_data: str) -> tuple[dict, str | None]:
    """Mini App sign-in. Returns the Telegram user and the start parameter."""
    token = get_settings().bot_token
    if not token:
        raise AuthError("bot token missing")
    key = hmac.new(b"WebAppData", token.encode(), hashlib.sha256).digest()
    fields = _verify(dict(parse_qsl(init_data, keep_blank_values=True)), key)
    try:
        user = json.loads(fields["user"])
        int(user["id"])
    except (KeyError, ValueError, TypeError) as e:
        raise AuthError("no user") from e
    return user, fields.get("start_param")


def verify_widget(data: dict) -> dict:
    """Website sign-in through the Telegram Login Widget."""
    token = get_settings().bot_token
    if not token:
        raise AuthError("bot token missing")
    fields = {k: str(v) for k, v in data.items() if v is not None}
    _verify(fields, hashlib.sha256(token.encode()).digest())
    return fields


def sign(payload: dict, ttl: int) -> str:
    body = base64.urlsafe_b64encode(
        json.dumps({**payload, "exp": int(time.time()) + ttl}, separators=(",", ":")).encode()
    ).rstrip(b"=")
    mac = hmac.new(get_settings().secret_key.encode(), body, hashlib.sha256).hexdigest()
    return f"{body.decode()}.{mac}"


def unsign(token: str, purpose: str) -> dict:
    try:
        body, mac = token.split(".")
        good = hmac.new(get_settings().secret_key.encode(), body.encode(), hashlib.sha256).hexdigest()
        if not hmac.compare_digest(good, mac):
            raise AuthError("bad token")
        data = json.loads(base64.urlsafe_b64decode(body + "=" * (-len(body) % 4)))
    except ValueError as e:
        raise AuthError("bad token") from e
    if data.get("p") != purpose or data.get("exp", 0) < time.time():
        raise AuthError("expired token")
    return data
