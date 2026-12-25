"""Akademik 01: a printed dissertation page. Wide margin behind a hairline, serif headings, page number in the margin."""

from pathlib import Path

from tools.themekit import Layout, build, office_font, own_font, preset, save_config

OUT = Path(__file__).resolve().parent.parent / "themes" / "akademik_01"
X, TW, VX = 2.35, 10.13, 1.75
RECT = preset("rect")


def page(name, title=True, rule=True):
    lay = Layout(name)
    lay.vline(VX, 0, 7.5, "accent3")
    if title:
        lay.ph("title", X, 0.4, TW, 1.2, 29, kind="title", font="mj", bold=True, anchor="b", line=92)
    if rule:
        lay.rule(X, 1.75, TW, "tx1", 0.02)
    lay.number(0.3, 1.2, 1.15, 0.45, "accent2", "ctr", 20)
    return lay


layouts = []

t = Layout("title")
t.vline(VX, 0, 7.5, "accent3")
t.glyph("§", 0.3, 0.75, 1.15, 0.9, 40, "accent2", "ctr")
t.rule(X, 1.35, TW, "tx1", 0.02)
t.ph("title", X, 1.65, 9.8, 2.85, 58, kind="ctrTitle", font="mj", bold=True, anchor="b", line=90)
t.ph("subtitle", X, 4.65, 8.6, 0.95, 21, color="accent5")
t.rule(X, 6.0, TW, "tx1", 0.02)
t.ph("author", X, 6.15, TW, 1.0, 16)
layouts.append(t)

tl = Layout("title_long")
tl.vline(VX, 0, 7.5, "accent3")
tl.glyph("§", 0.3, 0.75, 1.15, 0.9, 40, "accent2", "ctr")
tl.rule(X, 1.2, TW, "tx1", 0.02)
tl.ph("title", X, 1.45, TW, 3.05, 36, kind="ctrTitle", font="mj", bold=True, anchor="b", line=95)
tl.ph("subtitle", X, 4.7, 9.6, 0.95, 21, color="accent5")
tl.rule(X, 6.0, TW, "tx1", 0.02)
tl.ph("author", X, 6.15, TW, 1.0, 16)
layouts.append(tl)

a = page("agenda")
a.vline(X + 4.98, 2.15, 4.5, "accent3")
a.ph("items_left", X, 2.1, 4.7, 4.75, 20, bullet="auto", gap=7)
a.ph("items_right", X + 5.3, 2.1, 4.83, 4.75, 20, bullet="auto", gap=7)
layouts.append(a)

s = Layout("section")
s.shape(0, 0, 4.6, 7.5, RECT, "tx1")
s.rule(5.3, 4.05, 7.2, "tx1", 0.02)
s.ph("number", 0.5, 2.3, 3.6, 2.9, 130, font="mj", bold=True, color="bg1", anchor="ctr", align="ctr", line=80)
s.ph("title", 5.3, 1.2, 7.2, 2.65, 36, kind="title", font="mj", bold=True, anchor="b", line=95)
s.ph("text", 5.3, 4.3, 6.6, 1.6, 21, color="accent5")
layouts.append(s)

x = page("text")
x.ph("items", X, 2.1, TW, 4.75, 23, bullet="–", gap=9)
layouts.append(x)

c = page("two_column")
c.vline(X + 5.06, 2.1, 4.75, "accent3")
for side, px in (("left", X), ("right", X + 5.4)):
    c.ph(f"heading_{side}", px, 2.05, 4.73, 0.95, 23, font="mj", bold=True, color="accent2", anchor="b", line=92)
    c.ph(f"items_{side}", px, 3.2, 4.73, 3.65, 20, bullet="–", gap=7)
layouts.append(c)

i = page("image_text", title=False, rule=False)
i.ph("title", X, 0.4, 4.75, 2.45, 26, kind="title", font="mj", bold=True, anchor="b", line=92)
i.rule(X, 2.98, 4.75, "tx1", 0.02)
i.ph("text", X, 3.2, 4.75, 3.7, 19, line=105)
i.ph("image", 7.55, 0.6, 5.15, 5.75, 16, kind="pic", bg="bg2")
i.ph("credit", 7.55, 6.5, 5.15, 0.5, 12, color="accent5")
layouts.append(i)

for name, kind in (("table", "tbl"), ("chart", "chart")):
    b = page(name)
    b.ph(name, X, 2.0, TW, 4.5, 16, kind=kind)
    b.ph("source", X, 6.65, TW, 0.45, 12, color="accent5", anchor="ctr")
    layouts.append(b)

k = page("comparison")
k.ph("comparison", X, 2.0, TW, 4.8, 18, kind="tbl")
layouts.append(k)

v = page("timeline")
gap = 0.25
sw = (TW - gap * 4) / 5
v.rule(X, 3.28, TW, "accent3", 0.02)
for n in range(5):
    sx = X + n * (sw + gap)
    v.ph(f"when_{n + 1}", sx, 2.3, sw, 0.85, 16, font="mj", bold=True, color="accent2", anchor="b", line=90)
    v.ph(f"text_{n + 1}", sx, 3.5, sw, 3.3, 16)
layouts.append(v)

q = Layout("quote", "bg2")
q.vline(VX, 0, 7.5, "accent3")
q.glyph("“", 0.3, 1.0, 1.15, 1.6, 96, "accent2", "ctr")
q.ph("text", X, 1.2, 9.9, 3.55, 29, font="mj", bold=False, line=102)
q.rule(X, 5.0, 2.2, "accent2", 0.03)
q.ph("author", X, 5.15, 9.6, 0.65, 20, bold=True, anchor="ctr")
q.ph("source", X, 5.85, 9.6, 0.75, 14, color="accent5")
layouts.append(q)

z = page("summary")
z.rule(X, 6.95, TW, "tx1", 0.02)
z.ph("items", X, 2.1, TW, 4.65, 24, bullet="auto", gap=9)
layouts.append(z)

if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    build(layouts, {
        "dk1": "1B2A41", "lt1": "FFFFFF", "dk2": "1B2A41", "lt2": "F3F4F7", "accent1": "2B4A73", "accent2": "7A1F2B",
        "accent3": "B4BCCB", "accent4": "B9853B", "accent5": "555F72", "accent6": "7D8DA6", "hlink": "2B4A73", "folHlink": "555F72",
    }, ("Source Serif 4", "Times New Roman"), "Akademik 01", str(OUT / "template.pptx"))
    save_config(OUT, code="akademik_01", name="Akademik 01", family="Akademik", premium=False,
                subjects=["Huquq", "Pedagogika", "Filologiya"],
                fonts={"major": own_font("Source Serif 4", "SourceSerif4-700.ttf"), "minor": office_font("Times New Roman", "LiberationSerif")},
                table={"header_fill": None, "header_text": "accent2", "band": [None, None], "text": "tx1", "sizes": [20, 15], "accent": "tx1", "rule": "tx1"},
                chart={"series": ["accent1", "accent2", "accent4", "accent6", "accent3", "accent5"], "text": "tx1", "grid": "tx1", "bar": "horizontal", "gap": 70},
                watermark={"x": 2.35, "y": 7.05, "color": "accent5"},
                slots={"timeline": {"names": ["when", "text"], "count": 5, "gap": gap}})
