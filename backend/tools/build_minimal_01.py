"""Minimal 01: the title stands alone in the left column at full weight; one orange dot is the only ornament."""

from pathlib import Path

from tools.themekit import Layout, build, office_font, own_font, preset, save_config

OUT = Path(__file__).resolve().parent.parent / "themes" / "minimal_01"
DOT = preset("ellipse")
M, TW = 0.8, 11.73


def side(name):
    """Title left, content right."""
    lay = Layout(name)
    lay.shape(M, 0.85, 0.34, 0.34, DOT, "accent1")
    lay.ph("title", M, 1.45, 4.35, 4.6, 27, kind="title", font="mj", bold=True, anchor="t", line=102)
    lay.number(M, 6.7, align="l")
    return lay


def wide(name):
    """Title on top, for content that needs the full width."""
    lay = Layout(name)
    lay.shape(12.19, 0.75, 0.34, 0.34, DOT, "accent1")
    lay.ph("title", M, 0.55, 10.7, 1.2, 30, kind="title", font="mj", bold=True, anchor="t", line=98)
    lay.number(11.73, 6.85)
    return lay


layouts = []

t = Layout("title")
t.shape(11.35, 0.8, 1.2, 1.2, DOT, "accent1")
t.ph("author", M, 0.85, 7.5, 1.0, 15, color="accent5")
t.ph("title", M, 2.1, 11.7, 3.55, 76, kind="ctrTitle", font="mj", bold=True, anchor="b", line=92)
t.ph("subtitle", M, 5.95, 9.6, 1.0, 21, color="accent5")
layouts.append(t)

tl = Layout("title_long")
tl.shape(11.35, 0.8, 1.2, 1.2, DOT, "accent1")
tl.ph("author", M, 0.85, 7.5, 1.0, 15, color="accent5")
tl.ph("title", M, 2.0, 11.7, 3.7, 44, kind="ctrTitle", font="mj", bold=True, anchor="b", line=98)
tl.ph("subtitle", M, 5.95, 9.6, 1.02, 21, color="accent5")
layouts.append(tl)

a = side("agenda")
a.ph("items_left", 5.45, 1.4, 3.45, 5.6, 18, bullet="auto", bullet_color="accent1", gap=7)
a.ph("items_right", 9.15, 1.4, 3.45, 5.6, 18, bullet="auto", bullet_color="accent1", gap=7)
layouts.append(a)

s = Layout("section", "accent1")
s.ph("number", M, 0.6, 5.0, 2.4, 140, font="mj", bold=True, color="tx1", anchor="ctr", line=80)
s.ph("title", M, 3.05, 11.4, 2.3, 48, kind="title", font="mj", bold=True, color="tx1", anchor="b", line=95)
s.ph("text", M, 5.6, 8.6, 1.2, 22, color="tx1")
layouts.append(s)

x = side("text")
x.ph("items", 5.75, 1.4, 6.85, 5.5, 21, gap=9)
layouts.append(x)

c = wide("two_column")
for sd, px, col in (("left", M, "accent1"), ("right", 6.95, "accent3")):
    c.shape(px, 2.2, 5.58, 0.09, preset("rect"), col)
    c.ph(f"heading_{sd}", px, 2.4, 5.4, 1.05, 27, font="mj", bold=True, anchor="ctr", line=95)
    c.ph(f"items_{sd}", px, 3.6, 5.3, 3.1, 20, gap=6)
layouts.append(c)

i = Layout("image_text")
i.ph("image", 6.6, 0, 6.733, 7.5, 16, kind="pic", bg="bg2")
i.shape(M, 0.85, 0.34, 0.34, DOT, "accent1")
i.ph("title", M, 1.4, 5.2, 2.0, 27, kind="title", font="mj", bold=True, anchor="t", line=100)
i.ph("text", M, 3.55, 5.2, 2.95, 19, line=106)
i.ph("credit", M, 6.6, 4.4, 0.5, 12, color="accent5", anchor="b")
layouts.append(i)

for name, kind in (("table", "tbl"), ("chart", "chart")):
    b = wide(name)
    b.ph(name, M, 2.0, TW, 4.5, 16, kind=kind)
    b.ph("source", M, 6.75, 10.6, 0.45, 12, color="accent5", anchor="ctr")
    layouts.append(b)

k = wide("comparison")
k.ph("comparison", M, 2.0, TW, 4.7, 18, kind="tbl")
layouts.append(k)

v = wide("timeline")
gap = 0.3
sw = (TW - gap * 4) / 5
for n in range(5):
    sx = M + n * (sw + gap)
    v.ph(f"when_{n + 1}", sx, 2.5, sw, 1.0, 17, font="mj", bold=True, color="accent6", anchor="b", line=92)
    v.ph(f"text_{n + 1}", sx, 3.75, sw, 2.9, 18)
layouts.append(v)

q = Layout("quote", "tx1")
q.shape(M, 0.9, 0.6, 0.6, DOT, "accent1")
q.ph("text", M, 1.75, 11.5, 3.5, 34, font="mj", bold=True, color="bg1", anchor="ctr", line=102)
q.ph("author", M, 5.5, 9.0, 0.65, 20, bold=True, color="bg1", anchor="b")
q.ph("source", M, 6.25, 9.0, 0.7, 14, color="accent3")
layouts.append(q)

z = Layout("summary")
z.shape(8.9, -2.5, 6.4, 6.4, DOT, "accent1")
z.ph("title", M, 0.65, 7.9, 1.75, 33, kind="title", font="mj", bold=True, anchor="t", line=95)
z.ph("items", M, 2.6, 7.75, 4.3, 22, gap=9)
z.number(11.73, 6.85)
layouts.append(z)

if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    build(layouts, {
        "dk1": "161616", "lt1": "F7F6F3", "dk2": "161616", "lt2": "E6E3DB", "accent1": "E2602F", "accent2": "161616",
        "accent3": "BDB8AB", "accent4": "8C8676", "accent5": "615E56", "accent6": "B33F14", "hlink": "B33F14", "folHlink": "615E56",
    }, ("Golos Text", "Arial"), "Minimal 01", str(OUT / "template.pptx"))
    save_config(OUT, code="minimal_01", name="Minimal 01", family="Minimal", premium=False,
                subjects=["Menejment", "Psixologiya"],
                fonts={"major": own_font("Golos Text", "GolosText-700.ttf"), "minor": office_font("Arial", "LiberationSans")},
                table={"header_fill": None, "header_text": "tx1", "band": [None, None], "text": "tx1", "sizes": [19, 14], "accent": "accent6", "rule": "accent3"},
                chart={"series": ["accent1", "tx1", "accent3", "accent4", "accent6", "bg2"], "text": "tx1", "grid": "accent3", "gap": 120},
                watermark={"x": 0.8, "y": 6.95, "color": "accent5"},
                slots={"timeline": {"names": ["when", "text"], "count": 5, "gap": gap}})
