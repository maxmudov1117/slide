"""Pictures of a finished deck with the brand name across every slide. They are all a customer gets before paying,
so the name is part of the picture itself, not something laid over it in the app."""

import io
from functools import cache

import pypdfium2 as pdfium
from django.conf import settings
from PIL import Image, ImageDraw, ImageFont

WIDTH = 1080
NAME = "Yopdim"


@cache
def stamp(width: int, height: int) -> Image.Image:
    """The name in slanted rows. White letters with a dark edge stay visible on a light slide, a dark one and a photo."""
    side = int((width**2 + height**2) ** 0.5) + 40
    layer = Image.new("RGBA", (side, side))
    draw, font = ImageDraw.Draw(layer), ImageFont.truetype(str(settings.BASE_DIR / "fonts/GolosText-700.ttf"), width // 13)
    step_x, step_y = int(font.getlength(NAME) * 1.45), int(width / 13 * 2.3)
    for row, y in enumerate(range(0, side, step_y)):
        for x in range(-step_x // 2 * (row % 2), side, step_x):
            draw.text((x, y), NAME, font=font, fill=(255, 255, 255, 62), stroke_width=2, stroke_fill=(20, 20, 20, 62))
    layer = layer.rotate(28, Image.BICUBIC)
    left, top = (side - width) // 2, (side - height) // 2
    return layer.crop((left, top, left + width, top + height))


def pictures(pdf: bytes) -> list[bytes]:
    out = []
    for page in pdfium.PdfDocument(pdf):
        image = page.render(scale=WIDTH / page.get_width()).to_pil().convert("RGBA")
        image.alpha_composite(stamp(*image.size))
        buf = io.BytesIO()
        image.convert("RGB").save(buf, "WEBP", quality=72)
        out.append(buf.getvalue())
    return out
