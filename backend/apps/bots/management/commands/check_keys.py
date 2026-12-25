from django.conf import settings
from django.core.management.base import BaseCommand
from pydantic import BaseModel

from apps.bots.client import admin_bot, customer_bot


class Word(BaseModel):
    word: str


class Command(BaseCommand):
    help = "Kalitlar ishlayaptimi: botlar va AI bir martadan so'raladi. Kalitning o'zi hech qayerda ko'rsatilmaydi."

    def handle(self, **_):
        names = []
        for label, token, bot in (("Mijozlar boti", settings.CUSTOMER_BOT_TOKEN, customer_bot), ("Admin boti", settings.ADMIN_BOT_TOKEN, admin_bot)):
            if not token:
                self.say(label, None, "tokeni yozilmagan")
                continue
            try:
                me = bot().call("getMe")
                if not me:
                    self.say(label, False, "Telegram bu tokenni tanimadi")
                    continue
                names.append(me["username"])
                self.say(label, True, f"@{me['username']}")
            except Exception as e:  # only the kind of the error: its text could repeat the address with the token
                self.say(label, False, type(e).__name__)
        if len(names) == 2 and names[0] == names[1]:
            self.say("Botlar", False, "ikkala token bitta botniki, admin uchun alohida bot kerak")
        if settings.AI_PROVIDER == "demo":
            self.say("AI", None, "namuna rejimida")
            return
        from apps.decks.ai import AiError, get_provider

        for task in ("outline", "content"):
            try:
                _, used = get_provider().ask(task=task, system="Javob faqat JSON.", prompt="word maydoniga salom deb yoz.", schema=Word.model_json_schema())
                self.say(f"AI ({used.model})", True, "javob berdi")
            except AiError as e:
                self.say(f"AI ({settings.GEMINI_MODELS[task]})", False, f"{e.kind} {e}"[:60])

    def say(self, label, ok, text):
        self.stdout.write(f"{'✓' if ok else '–' if ok is None else '✗'} {label}: {text}")
