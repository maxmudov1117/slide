"""Draws the sample picture used by the fixtures, so no third-party image is needed."""
from pathlib import Path

from PIL import Image, ImageDraw

W, H = 1240, 1500
im = Image.new("RGB", (W * 2, H * 2), "#CFE0B4")
d = ImageDraw.Draw(im)
for r in range(4):
    for c in range(3):
        x, y = 60 + c * 820 + (r % 2) * -200, 60 + r * 740
        d.rounded_rectangle([x, y, x + 760, y + 680], 150, fill="#A9C886", outline="#5F8F4E", width=18)
        for a, b in ((140, 130), (430, 110), (120, 420), (450, 430)):
            d.ellipse([x + a, y + b, x + a + 200, y + b + 120], fill="#2F6B42", outline="#1F4A2D", width=8)
            for k in range(3):
                d.line([x + a + 50 + k * 42, y + b + 34, x + a + 50 + k * 42, y + b + 86], fill="#8DB36B", width=14)
        d.ellipse([x + 330, y + 285, x + 450, y + 395], fill="#C96A3D")
im.resize((W, H), Image.LANCZOS).save(Path(__file__).parent / "barg.png")
