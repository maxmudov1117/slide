from django.conf import settings
from django.core.management.base import BaseCommand, CommandError

from apps.bots.client import admin_bot, customer_bot


class Command(BaseCommand):
    help = "Ikkala bot uchun webhook va mijoz botining menyu tugmasini o'rnatadi."

    def handle(self, **_):
        if not settings.PUBLIC_URL.startswith("https://") or len(settings.WEBHOOK_SECRET) < 20:
            raise CommandError("PUBLIC_URL (https) va kamida 20 belgili WEBHOOK_SECRET kerak")
        for name, bot in (("customer", customer_bot()), ("admin", admin_bot())):
            ok = bot.call("setWebhook", url=f"{settings.PUBLIC_URL}/tg/{name}/", secret_token=settings.WEBHOOK_SECRET, allowed_updates=["message", "callback_query", "my_chat_member"])
            self.stdout.write(f"{name}: {'ok' if ok else 'xato'}")
        if settings.MINIAPP_URL.startswith("https://"):
            customer_bot().call("setChatMenuButton", menu_button={"type": "web_app", "text": "Yopdim", "web_app": {"url": settings.MINIAPP_URL}})
