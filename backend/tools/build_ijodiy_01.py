"""Ijodiy 01: poster blocks that touch the edges, very heavy lettering and giant numerals. No margins, no ornament."""

from pathlib import Path

from tools.themekit import Layout, build, office_font, own_font, preset, save_config

OUT = Path(__file__).resolve().parent.parent / "themes" / "ijodiy_01"
RECT = preset("rect")


def block(lay, x, y, w, h, color):
    lay.shape(x, y, w, h, RECT, color)


def banner(name, color, text):
    """Coloured band on top, white area under it."""
    lay = Layout(name)
    block(lay, 0, 0, 13.333, 1.75, color)
    lay.ph("title", 0.6, 0.25, 11.2, 1.25, 28, kind="title", font="mj", color=text, anchor="ctr", line=95)
    lay.number(11.93, 0.7, color=text, size=16)
    return lay


layouts = []

t = Layout("title", "bg2")
block(t, 8.6, 0, 4.733, 4.3, "accent1")
block(t, 8.6, 4.3, 4.733, 3.2, "tx1")
block(t, 10.97, 2.15, 2.363, 2.15, "bg1")
t.ph("title", 0.6, 0.6, 7.6, 3.9, 54, kind="ctrTitle", font="mj", anchor="t", line=95)
t.ph("subtitle", 0.6, 5.1, 7.4, 1.0, 21, bold=True)
t.ph("author", 0.6, 6.25, 7.4, 0.95, 14, anchor="b")
layouts.append(t)

tl = Layout("title_long", "bg2")
block(tl, 11.0, 0, 2.333, 4.3, "accent1")
block(tl, 11.0, 4.3, 2.333, 3.2, "tx1")
tl.ph("title", 0.6, 0.6, 10.0, 4.1, 36, kind="ctrTitle", font="mj", anchor="t", line=98)
tl.ph("subtitle", 0.6, 5.1, 9.8, 1.0, 21, bold=True)
tl.ph("author", 0.6, 6.25, 9.8, 0.95, 14, anchor="b")
layouts.append(tl)

a = Layout("agenda", "tx1")
block(a, 0, 0, 13.333, 1.75, "accent1")
a.ph("title", 0.6, 0.25, 11.2, 1.25, 30, kind="title", font="mj", anchor="ctr", line=95)
a.number(11.93, 0.7, color="tx1", size=16)
a.ph("items_left", 0.6, 2.2, 5.8, 4.9, 21, color="bg1", bullet="auto", bullet_color="bg2", gap=8)
a.ph("items_right", 6.95, 2.2, 5.8, 4.9, 21, color="bg1", bullet="auto", bullet_color="bg2", gap=8)
layouts.append(a)

s = Layout("section", "accent1")
block(s, 0, 0, 5.4, 7.5, "bg2")
s.ph("number", 0.2, 0.9, 5.0, 5.7, 190, font="mj", anchor="ctr", align="ctr", line=80)
s.ph("title", 6.0, 0.9, 6.8, 3.4, 36, kind="title", font="mj", anchor="b", line=97)
s.ph("text", 6.0, 4.55, 6.6, 1.8, 22, bold=True)
layouts.append(s)

x = Layout("text")
block(x, 0, 0, 5.1, 7.5, "tx1")
block(x, 0, 6.6, 5.1, 0.9, "bg2")
x.ph("title", 0.55, 0.6, 4.2, 5.7, 24, kind="title", font="mj", color="bg2", anchor="t", line=100)
x.ph("items", 5.7, 0.7, 7.05, 6.1, 22, bullet="■", bullet_color="accent1", gap=11)
x.number(0.55, 6.87, color="tx1", align="l", size=16)
layouts.append(x)

c = Layout("two_column")
block(c, 0, 0, 13.333, 1.75, "bg2")
block(c, 0, 1.75, 6.6665, 5.75, "tx1")
block(c, 6.6665, 1.75, 6.6665, 5.75, "accent1")
c.ph("title", 0.6, 0.25, 11.2, 1.25, 28, kind="title", font="mj", anchor="ctr", line=95)
c.number(11.93, 0.7, color="tx1", size=16)
for sd, px, col in (("left", 0.6, "bg1"), ("right", 7.27, "tx1")):
    c.ph(f"heading_{sd}", px, 2.0, 5.5, 1.15, 22, font="mj", color="bg2" if sd == "left" else "tx1", anchor="ctr", line=95)
    c.ph(f"items_{sd}", px, 3.35, 5.5, 3.8, 21, color=col, bullet="■", bullet_color="accent1" if sd == "left" else "tx1", gap=7)
layouts.append(c)

i = Layout("image_text", "bg2")
i.ph("image", 0, 0, 6.6, 7.5, 16, kind="pic", bg="accent1")
i.ph("title", 7.15, 0.55, 5.6, 2.35, 25, kind="title", font="mj", anchor="b", line=97)
i.ph("text", 7.15, 3.15, 5.6, 3.3, 20, line=106)
i.ph("credit", 7.15, 6.65, 5.6, 0.5, 12, anchor="b")
layouts.append(i)

for name, kind, col, txt in (("table", "tbl", "tx1", "bg2"), ("chart", "chart", "bg2", "tx1")):
    b = banner(name, col, txt)
    b.ph(name, 0.6, 2.1, 12.133, 4.4, 16, kind=kind)
    b.ph("source", 0.6, 6.75, 12.1, 0.45, 12, color="accent5", anchor="ctr")
    layouts.append(b)

k = banner("comparison", "accent1", "tx1")
k.ph("comparison", 0.6, 2.15, 12.133, 4.85, 18, kind="tbl")
layouts.append(k)

v = Layout("timeline", "bg2")
block(v, 0, 0, 13.333, 1.75, "tx1")
v.ph("title", 0.6, 0.25, 11.2, 1.25, 28, kind="title", font="mj", color="bg2", anchor="ctr", line=95)
v.number(11.93, 0.7, color="bg2", size=16)
gap = 0.18
sw = (12.133 - gap * 4) / 5
for n in range(5):
    sx = 0.6 + n * (sw + gap)
    v.ph(f"when_{n + 1}", sx, 2.4, sw, 1.35, 16, font="mj", color="bg1", anchor="ctr", align="ctr", inset=0.07, line=95)
    v.ph(f"text_{n + 1}", sx, 4.0, sw, 3.05, 18)
layouts.append(v)

q = Layout("quote", "accent1")
block(q, 0, 0, 1.7, 7.5, "tx1")
q.glyph("“", 0.15, 0.5, 1.4, 1.8, 110, "bg2", "ctr")
q.ph("text", 2.3, 0.7, 10.4, 4.25, 27, font="mj", anchor="t", line=104)
q.ph("author", 2.3, 5.3, 10.0, 0.7, 21, bold=True, anchor="b")
q.ph("source", 2.3, 6.1, 10.0, 0.8, 14)
layouts.append(q)

z = Layout("summary", "tx1")
block(z, 0, 0, 13.333, 0.5, "bg2")
block(z, 0, 0.5, 0.5, 7.0, "accent1")
z.ph("title", 1.1, 0.85, 11.4, 1.35, 34, kind="title", font="mj", color="bg2", anchor="ctr", line=95)
z.ph("items", 1.1, 2.5, 11.2, 4.4, 25, color="bg1", bullet="■", bullet_color="accent1", gap=11)
layouts.append(z)

if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    build(layouts, {
        "dk1": "17151F", "lt1": "FFFFFF", "dk2": "17151F", "lt2": "FFD337", "accent1": "F4694F", "accent2": "17151F",
        "accent3": "FFD337", "accent4": "3B6FD4", "accent5": "55525F", "accent6": "B93420", "hlink": "3B6FD4", "folHlink": "55525F",
    }, ("Geologica Black", "Arial"), "Ijodiy 01", str(OUT / "template.pptx"))
    major = own_font("Geologica Black", "Geologica-900.ttf") | {"bold": False}
    save_config(OUT, code="ijodiy_01", name="Ijodiy 01", family="Ijodiy", premium=True,
                subjects=["Marketing", "Dizayn", "Chet tili"],
                fonts={"major": major, "minor": office_font("Arial", "LiberationSans")},
                table={"header_fill": "bg2", "header_text": "tx1", "band": [None, None], "text": "tx1", "sizes": [20, 15], "accent": "accent6", "rule": "tx1"},
                chart={"series": ["accent1", "accent2", "accent3", "accent4", "accent6", "accent5"], "text": "tx1", "grid": "tx1", "gap": 12},
                watermark={"x": 11.4, "y": 7.0, "color": "bg2"},
                slots={"timeline": {"names": ["when", "text"], "count": 5, "gap": gap,
                                    "pill": {"name": "when", "preset": "rect", "fills": ["tx1", "accent6"], "adjust": []}}})
