"""Deck rendering use case: render, and when text does not fit, shorten or split. Fonts never shrink."""

from collections.abc import Callable
from dataclasses import dataclass, field
from pathlib import Path

from .renderer.checks import inspect
from .renderer.convert import to_pdf
from .renderer.pptx import Overflow, PptxRenderer
from .renderer.theme import Theme
from .schema import Deck, Slide, unsourced_numbers

MAX_EXTRA_SLIDES = 2
Shortener = Callable[[Slide, str], Slide]  # (slide, field that does not fit) -> shorter slide


@dataclass
class Result:
    deck: Deck
    pptx: bytes
    pdf: bytes | None = None
    warnings: list[str] = field(default_factory=list)
    problems: list[str] = field(default_factory=list)  # must be empty before a file goes to a student


def split(slide: Slide) -> list[Slide] | None:
    """Only a plain list can be cut in two without changing its meaning."""
    if slide.layout != "text" or len(slide.items) < 4:
        return None
    half = (len(slide.items) + 1) // 2
    return [slide.model_copy(update={"items": slide.items[:half]}),
            slide.model_copy(update={"items": slide.items[half:], "notes": ""})]


def render_deck(theme_code: str, deck: Deck, media: Path, *, pdf: bool = True, shorten: Shortener | None = None, watermark: str = "") -> Result:
    theme, ordered, tries = Theme.load(theme_code), len(deck.slides), {}
    warnings = [f"slide {n}: raqam manbasiz: {text}" for n, text in unsourced_numbers(deck)]
    while True:
        try:
            pptx = PptxRenderer(theme, deck, media, watermark).render()
            break
        except Overflow as e:
            i, slides = e.slide - 1, list(deck.slides)
            if shorten and tries.get(i, 0) < 2:
                tries[i] = tries.get(i, 0) + 1
                slides[i] = shorten(slides[i], e.field)
            else:
                parts = split(slides[i])
                if not parts or len(slides) + 1 > ordered + MAX_EXTRA_SLIDES:
                    raise
                slides[i:i + 1] = parts
                tries = {}
                warnings.append(f"slide {e.slide}: ikkiga bo'lindi")
            deck = Deck.model_validate({**deck.model_dump(), "slides": [s.model_dump() for s in slides]})
    out = to_pdf(pptx) if pdf else None
    return Result(deck, pptx, out, warnings, inspect(pptx, out) if out else [])
