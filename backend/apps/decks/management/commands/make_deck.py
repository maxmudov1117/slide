import json
from pathlib import Path

from django.core.management.base import BaseCommand, CommandError

from apps.decks.ai import AiError, Brief, get_provider, make_outline, make_slides, shortener
from apps.decks.renderer.convert import ConvertError, to_png
from apps.decks.renderer.pptx import Overflow
from apps.decks.renderer.theme import ThemeError
from apps.decks.services import render_deck


class Command(BaseCommand):
    help = "Mavzudan tayyor taqdimotgacha: AI reja, AI matn, PPTX va PDF. GEMINI_API_KEY kerak, chaqiriq pullik bo'lishi mumkin."

    def add_arguments(self, parser):
        parser.add_argument("--subject", required=True)
        parser.add_argument("--topic", required=True)
        parser.add_argument("--slides", type=int, default=10)
        parser.add_argument("--language", default="uz-Latn", choices=["uz-Latn", "uz-Cyrl", "ru", "en"])
        parser.add_argument("--extra", default="")
        parser.add_argument("--theme", default="tabiat_01")
        parser.add_argument("--output", type=Path, default=Path("out/ai"))

    def handle(self, *, subject, topic, slides, language, extra, theme, output, **_):
        if not 5 <= slides <= 30:
            raise CommandError("slaydlar soni 5 dan 30 gacha")
        used, brief = [], Brief(subject, topic, slides, language, extra)
        try:
            ai = get_provider()
            outline = make_outline(ai, brief, used.append)
            for i, x in enumerate(outline.items, 1):
                self.stdout.write(f"{i:2}. [{x.layout}] {x.title}")
            deck = make_slides(ai, brief, outline, used.append)
            output.mkdir(parents=True, exist_ok=True)
            (output / "deck.json").write_text(json.dumps(deck.model_dump(), ensure_ascii=False, indent=2))
            r = render_deck(theme, deck, output, shorten=shortener(ai, brief, used.append))
        except (AiError, ThemeError, Overflow, ConvertError) as e:
            raise CommandError(str(e)) from e
        (output / "deck.pptx").write_bytes(r.pptx)
        (output / "deck.pdf").write_bytes(r.pdf)
        to_png(r.pdf, output / "png")
        for line in r.warnings + r.problems:
            self.stdout.write(self.style.WARNING(line))
        for u in used:
            self.stdout.write(f"{u.model}: {u.input_tokens} kirish, {u.output_tokens} chiqish token")
        self.stdout.write(self.style.SUCCESS(str(output)))
