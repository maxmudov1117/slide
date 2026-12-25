"""Coloured pictures for a coursework: a bar chart and a step scheme. Drawn here, never by the AI."""

import io

from PIL import Image, ImageDraw, ImageFont

W, PAD = 1500, 40
FONT = "/usr/share/fonts/truetype/liberation/LiberationSerif-{}.ttf"
COLORS = ["#1F5C99", "#2E8B57", "#C8791B", "#7A4FA3", "#B23A48", "#2A8C94", "#6B7A1E", "#5B6770"]
INK, SOFT = "#1A1A1A", "#D9DEE4"


def font(size: int, bold: bool = False):
    return ImageFont.truetype(FONT.format("Bold" if bold else "Regular"), size)


def wrap(d: ImageDraw.ImageDraw, text: str, f, width: int) -> list[str]:
    lines, line = [], ""
    for word in text.split():
        while d.textlength(word, f) > width:  # one word wider than the box
            n = next(i for i in range(len(word), 0, -1) if d.textlength(word[:i], f) <= width)
            lines += [line] if line else []
            lines.append(word[:n])
            line, word = "", word[n:]
        trial = f"{line} {word}".strip()
        if line and d.textlength(trial, f) > width:
            lines.append(line)
            line = word
        else:
            line = trial
    return [*lines, line] if line else lines


def png(im: Image.Image) -> bytes:
    out = io.BytesIO()
    im.save(out, "PNG", dpi=(230, 230))
    return out.getvalue()


def number(v: float) -> str:
    return (f"{v:,.0f}" if v == int(v) else f"{v:,.2f}".rstrip("0")).replace(",", " ")


def chart(points: list[tuple[str, float]], unit: str) -> bytes:
    f, row = font(36), 92
    im = Image.new("RGB", (W, PAD * 2 + row * len(points)), "white")
    d = ImageDraw.Draw(im)
    left, top = 460, max(v for _, v in points) or 1
    room = W - left - PAD - 250
    for i, (label, v) in enumerate(points):
        y, lines = PAD + i * row, wrap(d, label, f, left - PAD - 30)[:2]
        for k, line in enumerate(lines):
            d.text((left - 25, y + row / 2 + (k - (len(lines) - 1) / 2) * 38), line, INK, f, anchor="rm")
        d.rectangle((left, y + 16, left + room, y + row - 16), "#F3F5F7")
        d.rectangle((left, y + 16, left + max(4, room * v / top), y + row - 16), COLORS[i % len(COLORS)])
        d.text((left + room * v / top + 16, y + row / 2), f"{number(v)} {unit}".strip(), INK, font(36, True), anchor="lm")
    d.line((left, PAD, left, PAD + row * len(points)), "#5B6770", 3)
    return png(im)


def scheme(steps: list[str]) -> bytes:
    """Two boxes in a row, read along the numbers; arrows follow the order."""
    f, bw, gap = font(36), 640, 60
    probe = ImageDraw.Draw(Image.new("RGB", (1, 1)))
    text = [wrap(probe, s, f, bw - 150) for s in steps]
    bh, rows = max(130, max(len(t) for t in text) * 44 + 50), (len(steps) + 1) // 2
    im = Image.new("RGB", (W, PAD * 2 + rows * bh + (rows - 1) * gap), "white")
    d = ImageDraw.Draw(im)
    x0 = [(W - 2 * bw - gap) // 2, (W - 2 * bw - gap) // 2 + bw + gap]
    at = [(x0[(i % 2) if (i // 2) % 2 == 0 else 1 - i % 2], PAD + (i // 2) * (bh + gap)) for i in range(len(steps))]  # a snake: 1 2 / 4 3 / 5 6
    for (ax, ay), (bx, by) in zip(at, at[1:]):
        if ay == by:
            s = 1 if bx > ax else -1
            x1, x2, y = (ax + bw, bx, ay + bh / 2) if s > 0 else (ax, bx + bw, ay + bh / 2)
            d.line((x1, y, x2 - s * 18, y), "#5B6770", 6)
            d.polygon([(x2, y), (x2 - s * 24, y - 15), (x2 - s * 24, y + 15)], "#5B6770")
        else:
            x = ax + bw / 2
            d.line((x, ay + bh, x, by - 18), "#5B6770", 6)
            d.polygon([(x, by), (x - 15, by - 24), (x + 15, by - 24)], "#5B6770")
    for i, ((x, y), lines) in enumerate(zip(at, text)):
        c = COLORS[i % len(COLORS)]
        d.rounded_rectangle((x, y, x + bw, y + bh), 18, "white", c, 5)
        d.rounded_rectangle((x, y, x + 90, y + bh), 18, c)
        d.rectangle((x + 60, y + 3, x + 90, y + bh - 3), c)
        d.text((x + 45, y + bh / 2), str(i + 1), "white", font(48, True), anchor="mm")
        for k, line in enumerate(lines):
            d.text((x + 112, y + bh / 2 + (k - (len(lines) - 1) / 2) * 44), line, INK, f, anchor="lm")
    return png(im)
