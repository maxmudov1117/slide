import threading
import time

from django.core.management.base import BaseCommand
from django.db import close_old_connections

from apps.bots.client import Blocked, RetryLater, admin_bot, customer_bot
from apps.bots.views import dispatch


class Command(BaseCommand):
    help = "Ikkala botni webhook'siz ishlatadi (kompyuterda sinash uchun). Serverda set_webhooks ishlatiladi."

    def handle(self, **_):
        bots = [(n, x) for n, x in (("customer", customer_bot()), ("admin", admin_bot())) if x.token]
        if not bots:
            self.stdout.write("Bot tokeni yo'q, kutaman")
            while True:
                time.sleep(3600)
        for name, bot in bots:
            threading.Thread(target=self.poll, args=(name, bot), daemon=True).start()
        threading.Event().wait()

    def poll(self, name, bot):
        bot.call("deleteWebhook")
        offset = None
        while True:
            try:
                for u in bot.call("getUpdates", offset=offset, allowed_updates=["message", "callback_query", "my_chat_member"]) or []:
                    offset = u["update_id"] + 1
                    close_old_connections()
                    dispatch(name, u)
                else:
                    time.sleep(1)
            except (RetryLater, Blocked) as e:
                time.sleep(getattr(e, "after", 5))
