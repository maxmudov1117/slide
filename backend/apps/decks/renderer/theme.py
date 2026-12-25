import json
from dataclasses import dataclass
from functools import cached_property, lru_cache
from pathlib import Path

from django.conf import settings
from PIL import ImageFont
from pptx import Presentation

from ..schema import LAYOUTS

FONT_DIRS = (settings.BASE_DIR / "fonts", Path("/usr/share/fonts/truetype/crosextra"), Path("/usr/share/fonts/truetype/liberation"))


class ThemeError(Exception):
    pass


@lru_cache(maxsize=64)
def load_font(filename: str) -> ImageFont.FreeTypeFont:
    for d in FONT_DIRS:
        if (d / filename).exists():
            return ImageFont.truetype(str(d / filename), 100)
    raise ThemeError(f"font file not found: {filename}")


@dataclass(frozen=True)
class Theme:
    path: Path
    config: dict

    @classmethod
    def load(cls, code: str) -> "Theme":
        path = settings.THEMES_DIR / code
        if not code.replace("_", "").isalnum() or not (path / "theme.json").exists():
            raise ThemeError(f"unknown theme: {code}")
        theme = cls(path, json.loads((path / "theme.json").read_text()))
        missing = set(LAYOUTS) - set(theme.layouts(theme.open()))
        if missing:
            raise ThemeError(f"{code} has no layout: {', '.join(sorted(missing))}")
        return theme

    def open(self):
        return Presentation(str(self.path / "template.pptx"))

    @staticmethod
    def layouts(prs) -> dict:
        return {x.name.removeprefix("yopdim_"): x for x in prs.slide_layouts}

    @cached_property
    def fonts(self) -> dict:
        return self.config["fonts"]

    def width(self, text: str, size: float, role: str, bold: bool) -> float:
        """Text width in points, measured with the real font file."""
        return load_font(self.file(role, bold)).getlength(text) * size / 100

    def line_height(self, role: str, bold: bool) -> float:
        """Natural line height in em, from the font's own ascent and descent."""
        up, down = load_font(self.file(role, bold)).getmetrics()
        return (up + down) / 100

    def file(self, role: str, bold: bool) -> str:
        return self.fonts[role]["files"]["bold" if bold else "regular"]
