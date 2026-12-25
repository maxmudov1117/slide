"""Minimal Bot API client. The token never reaches a log line or an exception text."""

import json
import logging
from functools import lru_cache

import httpx
from django.conf import settings

log = logging.getLogger(__name__)


class Blocked(Exception):
    """The person blocked the bot or never started it."""


class RetryLater(Exception):
    def __init__(self, after: int):
        self.after = after
        super().__init__(f"retry after {after}s")


class Bot:
    def __init__(self, token: str, name: str):
        self.token, self.name = token, name
        self.http = httpx.Client(timeout=30)

    def call(self, method: str, files: dict | None = None, timeout: float | None = None, **data) -> dict | list | bool | None:
        if not self.token:
            log.info("%s bot has no token, %s skipped", self.name, method)
            return None
        data = {k: json.dumps(v) if isinstance(v, dict | list | bool) else v for k, v in data.items() if v is not None}
        try:
            r = self.http.post(f"https://api.telegram.org/bot{self.token}/{method}", data=data, files=files, **({"timeout": timeout} if timeout else {}))
            body = r.json()
        except (httpx.HTTPError, ValueError) as e:
            log.warning("%s.%s: %s", self.name, method, type(e).__name__)
            raise RetryLater(5) from None
        if body.get("ok"):
            return body["result"]
        code, why = body.get("error_code"), body.get("description", "")
        if code == 429:
            raise RetryLater(int(body.get("parameters", {}).get("retry_after", 5)) + 1)
        if code == 403 or "chat not found" in why:
            raise Blocked
        if code and code >= 500:
            raise RetryLater(5)
        if "message is not modified" not in why:
            log.error("%s.%s refused: %s %s", self.name, method, code, why)
        return None

    def send(self, chat: int, text: str, buttons: list[list[dict]] | None = None, **kw) -> dict | None:
        return self.call("sendMessage", chat_id=chat, text=text[:4096], reply_markup={"inline_keyboard": buttons} if buttons else None, **kw)

    def edit(self, chat: int, message: int, text: str, buttons: list[list[dict]] | None = None) -> None:
        self.call("editMessageText", chat_id=chat, message_id=message, text=text[:4096], reply_markup={"inline_keyboard": buttons or []})

    def answer(self, query_id: str, text: str = "", alert: bool = False) -> None:
        self.call("answerCallbackQuery", callback_query_id=query_id, text=text, show_alert=alert)


@lru_cache
def customer_bot() -> Bot:
    return Bot(settings.CUSTOMER_BOT_TOKEN, "customer")


@lru_cache
def admin_bot() -> Bot:
    return Bot(settings.ADMIN_BOT_TOKEN, "admin")
