import hmac
import json
import logging

from django.conf import settings
from django.core.cache import cache
from django.http import HttpResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST

from . import admin_bot, customer
from .client import Blocked, RetryLater

log = logging.getLogger(__name__)
HANDLERS = {"customer": customer.handle, "admin": admin_bot.handle}


def dispatch(bot: str, update: dict) -> None:
    """Handle an update once. Telegram repeats an update when our answer was lost."""
    if not cache.add(f"update:{bot}:{update.get('update_id')}", 1, 86400):
        return
    try:
        HANDLERS[bot](update)
    except (Blocked, RetryLater):
        log.warning("%s bot could not answer", bot)
    except Exception:
        log.exception("%s bot update failed", bot)


@csrf_exempt
@require_POST
def webhook(request, bot):
    given = request.headers.get("X-Telegram-Bot-Api-Secret-Token", "")
    if bot not in HANDLERS or not settings.WEBHOOK_SECRET or not hmac.compare_digest(given.encode(), settings.WEBHOOK_SECRET.encode()):
        return HttpResponse(status=404)
    dispatch(bot, json.loads(request.body))
    return HttpResponse()
