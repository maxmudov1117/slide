"""Tarixiy 01: paper, a girih frieze, pointed arches and a centred axis. The ornament is constructed from eight-pointed stars."""

import math
from pathlib import Path

from tools.themekit import Layout, build, office_font, own_font, path, preset, save_config

OUT = Path(__file__).resolve().parent.parent / "themes" / "tarixiy_01"
RECT = preset("rect")
CX = 6.6665


def star(cx, cy, r, inner=0.72):
    p = []
    for i in range(16):
        a, q = math.pi / 8 * i, r * inner if i % 2 else r
        p.append(f"{cx + q * math.sin(a):.1f} {cy - q * math.cos(a):.1f}")
    return "M " + " L ".join(p) + " Z"


def girih(cols, rows, c=50):
    d = []
    for j in range(rows):
        for i in range(cols):
            x, y = i * c + c / 2, j * c + c / 2
            d += [star(x, y, 21), star(x, y, 9.5)]
            if i < cols - 1:
                d.append(f"M {x + 21} {y} L {x + c - 21} {y}")
            if j < rows - 1:
                d.append(f"M {x} {y + 21} L {x} {y + c - 21}")
    return path(cols * c, rows * c, (" ".join(d), False))


FRIEZE = girih(27, 1)
FIELD = girih(16, 9)
ARCH = path(400, 400, ("M 0 400 L 0 150 C 0 85 95 60 200 0 C 305 60 400 85 400 150 L 400 400 Z", True))
ARCH_LINE = path(400, 400, ("M 0 400 L 0 150 C 0 85 95 60 200 0 C 305 60 400 85 400 150 L 400 400", False))


def page(name, title=True):
    lay = Layout(name)
    lay.shape(-0.08, 0.0, 13.5, 0.5, FRIEZE, None, "accent1", 1.25)
    lay.rule(0, 0.56, 13.333, "accent2", 0.02)
    if title:
        lay.ph("title", 0.9, 0.72, 11.53, 1.2, 33, kind="title", font="mj", anchor="ctr", align="ctr", line=95)
        lay.number(CX - 0.5, 6.98, 1.0, 0.32, "accent5", "ctr", 13)
    return lay


def arch(lay, x, y, w, h):
    lay.shape(x, y, w, h, ARCH, "bg2")
    lay.shape(x, y, w, h, ARCH_LINE, None, "accent2", 1.75)


def panel(lay, x, y, w, h, line="accent4"):
    lay.shape(x, y, w, h, RECT, "bg2", line, 1.5)
    lay.shape(x + 0.12, y + 0.12, w - 0.24, h - 0.24, RECT, None, line, 0.75)


layouts = []

t = page("title", False)
arch(t, 2.0, 0.95, 9.333, 6.55)
t.ph("title", 3.0, 2.7, 7.333, 2.15, 54, kind="ctrTitle", font="mj", anchor="ctr", align="ctr", line=92)
t.shape(CX - 0.22, 5.0, 0.44, 0.44, path(50, 50, (star(25, 25, 25), True)), "accent2")
t.ph("subtitle", 2.9, 5.55, 7.533, 0.85, 20, color="accent5", align="ctr")
t.ph("author", 2.4, 6.45, 8.533, 0.9, 14, align="ctr", anchor="ctr")
layouts.append(t)

tl = page("title_long", False)
arch(tl, 0.9, 0.85, 11.533, 6.65)
tl.ph("title", 1.7, 2.5, 9.933, 2.5, 38, kind="ctrTitle", font="mj", anchor="ctr", align="ctr", line=95)
tl.shape(CX - 0.18, 5.08, 0.36, 0.36, path(50, 50, (star(25, 25, 25), True)), "accent2")
tl.ph("subtitle", 1.7, 5.5, 9.933, 0.85, 20, color="accent5", align="ctr")
tl.ph("author", 1.7, 6.4, 9.933, 0.95, 14, align="ctr", anchor="ctr")
layouts.append(tl)

a = page("agenda")
panel(a, 0.9, 2.05, 11.533, 4.75)
a.vline(CX, 2.5, 3.85, "accent4", 0.02)
a.ph("items_left", 1.35, 2.35, 5.0, 4.2, 20, bullet="auto", gap=6)
a.ph("items_right", 7.0, 2.35, 5.0, 4.2, 20, bullet="auto", gap=6)
layouts.append(a)

s = Layout("section", "tx2")
s.shape(0, 0, 13.333, 7.5, FIELD, None, "accent3", 1)
panel(s, 1.9, 1.15, 9.533, 5.2)
s.shape(CX - 0.95, 0.35, 1.9, 1.9, path(50, 50, (star(25, 25, 25, .8), True)), "accent2")
s.ph("number", CX - 0.95, 0.35, 1.9, 1.9, 44, font="mj", color="bg2", anchor="ctr", align="ctr", line=85)
s.ph("title", 2.5, 2.35, 8.333, 2.1, 42, kind="title", font="mj", anchor="ctr", align="ctr", line=95)
s.ph("text", 2.9, 4.6, 7.533, 1.4, 21, color="accent5", align="ctr")
layouts.append(s)

x = page("text")
x.ph("items", 1.5, 2.15, 10.333, 4.65, 23, bullet="•", gap=9)
layouts.append(x)

c = page("two_column")
for sd, px in (("left", 0.9), ("right", 6.9)):
    arch(c, px, 1.95, 5.533, 4.95)
    c.ph(f"heading_{sd}", px + 0.75, 2.72, 4.033, 0.85, 23, font="mj", color="accent6", anchor="ctr", align="ctr", line=92)
    c.ph(f"items_{sd}", px + 0.45, 3.68, 4.7, 3.15, 19, bullet="•", gap=5)
layouts.append(c)

i = page("image_text", False)
i.shape(0.9, 1.0, 5.4, 5.75, RECT, "bg2", "accent2", 1.75)
i.ph("image", 1.1, 1.2, 5.0, 5.35, 16, kind="pic", bg="bg2")
i.ph("title", 6.9, 0.8, 5.533, 1.95, 31, kind="title", font="mj", anchor="b", line=95)
i.rule(6.9, 2.88, 1.6, "accent2", 0.03)
i.ph("text", 6.9, 3.1, 5.533, 3.65, 21, line=106)
i.ph("credit", 0.9, 6.9, 7.0, 0.42, 12, color="accent5", anchor="ctr")
layouts.append(i)

for name, kind in (("table", "tbl"), ("chart", "chart")):
    b = page(name)
    b.ph(name, 0.9, 2.05, 11.533, 4.3, 16, kind=kind)
    b.ph("source", 0.9, 6.5, 11.533, 0.42, 12, color="accent5", anchor="ctr", align="ctr")
    layouts.append(b)

k = page("comparison")
k.ph("comparison", 0.9, 2.05, 11.533, 4.75, 18, kind="tbl")
layouts.append(k)

v = page("timeline")
gap = 0.2
sw = (11.533 - gap * 4) / 5
v.rule(0, 3.03, 13.333, "accent4", 0.05)
for n in range(5):
    sx = 0.9 + n * (sw + gap)
    v.ph(f"when_{n + 1}", sx, 2.6, sw, 0.9, 21, font="mj", color="bg2", anchor="ctr", align="ctr", inset=0.1, line=90)
    v.ph(f"text_{n + 1}", sx, 3.75, sw, 3.0, 18, align="ctr")
layouts.append(v)

q = Layout("quote", "tx2")
q.shape(0, 0, 13.333, 7.5, FIELD, None, "accent3", 1)
panel(q, 1.3, 0.8, 10.733, 5.9)
q.ph("text", 1.95, 1.2, 9.433, 3.45, 31, font="mj", anchor="ctr", align="ctr", line=104)
q.rule(CX - 0.6, 4.75, 1.2, "accent2", 0.03)
q.ph("author", 1.95, 4.88, 9.433, 0.6, 20, bold=True, anchor="ctr", align="ctr")
q.ph("source", 1.95, 5.5, 9.433, 0.75, 14, color="accent5", align="ctr")
layouts.append(q)

z = Layout("summary", "tx2")
z.shape(0, 0, 13.333, 7.5, FIELD, None, "accent3", 1)
panel(z, 1.3, 0.7, 10.733, 6.1)
z.ph("title", 1.95, 0.95, 9.433, 1.15, 34, kind="title", font="mj", color="accent6", anchor="ctr", align="ctr", line=92)
z.ph("items", 2.0, 2.2, 9.333, 4.3, 22, bullet="•", gap=8)
layouts.append(z)

if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    build(layouts, {
        "dk1": "3A2718", "lt1": "EFE4CC", "dk2": "1F4E6B", "lt2": "F9F2E1", "accent1": "1F4E6B", "accent2": "A3542F",
        "accent3": "3C6A87", "accent4": "C99B4A", "accent5": "6B5238", "accent6": "8A3B1C", "hlink": "1F4E6B", "folHlink": "6B5238",
    }, ("Forum", "Times New Roman"), "Tarixiy 01", str(OUT / "template.pptx"))
    major = own_font("Forum", "Forum-400.ttf") | {"bold": False}
    save_config(OUT, code="tarixiy_01", name="Tarixiy 01", family="Tarixiy", premium=True,
                subjects=["Tarix", "Adabiyot", "San’at"],
                fonts={"major": major, "minor": office_font("Times New Roman", "LiberationSerif")},
                table={"header_fill": "accent1", "header_text": "bg2", "band": ["bg1", "bg2"], "text": "tx1", "sizes": [20, 15], "accent": "accent6", "rule": "accent4"},
                chart={"series": ["accent1", "accent2", "accent4", "accent3", "accent6", "accent5"], "text": "tx1", "grid": "accent2", "gap": 85},
                watermark={"x": 0.3, "y": 7.08, "color": "bg2"},
                slots={"timeline": {"names": ["when", "text"], "count": 5, "gap": gap,
                                    "pill": {"name": "when", "preset": "plaque", "fills": ["accent1", "accent6"], "adjust": [0.2]}}})
