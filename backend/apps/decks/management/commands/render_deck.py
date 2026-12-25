import json
from pathlib import Path

from django.core.management.base import BaseCommand, CommandError
from pydantic import ValidationError

from apps.decks.renderer.convert import ConvertError, to_png
from apps.decks.renderer.pptx import Overflow
from apps.decks.renderer.theme import ThemeError
from apps.decks.schema import Deck
from apps.decks.services import render_deck


class Command(BaseCommand):
    help = "deck.json + theme -> PPTX, PDF va PNG"

    def add_arguments(self, parser):
        parser.add_argument("--theme", required=True)
        parser.add_argument("--input", required=True, type=Path)
        parser.add_argument("--output", type=Path, default=Path("out"))

    def handle(self, *, theme, input, output, **_):
        try:
            deck = Deck.model_validate(json.loads(input.read_text()))
            result = render_deck(theme, deck, media=input.parent)
        except (OSError, json.JSONDecodeError, ValidationError, ThemeError, Overflow, ConvertError) as e:
            raise CommandError(str(e)) from e
        folder = output / f"{input.stem}-{theme}"
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "deck.pptx").write_bytes(result.pptx)
        (folder / "deck.pdf").write_bytes(result.pdf)
        pages = to_png(result.pdf, folder / "png")
        for w in result.warnings:
            self.stdout.write(self.style.WARNING(w))
        if result.problems:
            raise CommandError("\n".join(result.problems))
        self.stdout.write(self.style.SUCCESS(f"{len(pages)} slayd: {folder}"))
