"""Tabiat 01: leaf shapes cut the frame, panels have leaf-like corners. Drawn from scratch."""

import json
from pathlib import Path

from tools.themekit import Layout, build, path, preset

OUT = Path(__file__).resolve().parent.parent / "themes" / "tabiat_01"
LEAF = "M 18 192 C 2 80 70 6 204 6 C 208 134 138 204 18 192 Z"
VEIN = ("M 18 192 C 70 140 120 90 170 40 M 60 150 C 64 124 62 104 54 84 M 60 150 C 86 150 106 154 126 160 "
        "M 98 112 C 102 88 100 70 94 54 M 98 112 C 122 112 140 114 156 120")
leaf = path(214, 204, (LEAF, True), (VEIN, False))
plain_leaf = path(214, 204, (LEAF, True))
PANEL_L = preset("round2DiagRect", adj1=16000, adj2=0)
PANEL_R = preset("round2DiagRect", adj1=0, adj2=16000)
M = 0.85  # side margin
TW = 11.63


def head(name, bg="bg1", title_w=TW, color="tx1"):
    lay = Layout(name, bg)
    lay.ph("title", M, 0.5, title_w, 1.25, 31, kind="title", font="mj", bold=True, anchor="ctr", color=color, line=95)
    return lay


layouts = []

# A cover title is the student's own topic, so it cannot be shortened. Two designed versions instead of a shrinking font.
t = Layout("title")
t.shape(6.6, -1.1, 8.6, 8.2, leaf, "accent1", "bg1", 4)
t.shape(4.95, 5.25, 2.7, 2.6, leaf, "accent2", "bg1", 2.5, rot=62)
t.ph("title", M, 0.9, 6.0, 3.3, 54, kind="ctrTitle", font="mj", bold=True, anchor="b", line=90)
t.ph("subtitle", M, 4.45, 4.9, 1.4, 20)
t.ph("author", M, 6.0, 4.1, 1.05, 13, color="accent5", anchor="b")
layouts.append(t)

tl = Layout("title_long")
tl.shape(8.35, -1.6, 7.4, 7.05, leaf, "accent1", "bg1", 4)
tl.shape(9.6, 4.75, 2.5, 2.4, leaf, "accent2", "bg1", 2.5, rot=62)
tl.ph("title", M, 0.8, 7.7, 3.6, 36, kind="ctrTitle", font="mj", bold=True, anchor="b", line=95)
tl.ph("subtitle", M, 4.65, 7.6, 1.15, 20)
tl.ph("author", M, 6.0, 7.0, 1.05, 14, color="accent5", anchor="b")
layouts.append(tl)

a = head("agenda")
a.ph("items_left", M, 2.1, 5.45, 4.6, 21, bullet="auto", gap=8)
a.ph("items_right", 7.03, 2.1, 5.45, 4.6, 21, bullet="auto", gap=8)
a.number(11.68, 6.85)
layouts.append(a)

s = Layout("section", "tx2")
s.shape(-2.4, 0.9, 8.4, 8.0, leaf, "accent1", "tx2", 4, rot=-6)
s.ph("number", 0.9, 3.35, 3.6, 2.3, 120, font="mj", bold=True, color="bg1", anchor="ctr", align="ctr", line=80)
s.ph("title", 6.4, 1.3, 6.2, 2.55, 34, kind="title", font="mj", bold=True, color="bg1", anchor="b", line=95)
s.ph("text", 6.4, 4.1, 5.9, 1.6, 21, color="bg2")
layouts.append(s)

x = head("text", title_w=9.4)
x.shape(11.15, -0.55, 3.3, 3.15, leaf, "accent3", "bg1", 2, rot=8)
x.shape(12.25, 2.35, 1.5, 1.43, plain_leaf, "accent2", rot=78)
x.ph("items", M, 2.05, 9.7, 4.65, 22, bullet="●", gap=11)
x.number(11.68, 6.85)
layouts.append(x)

c = head("two_column")
for side, px, geom, bg, fg, hc in (("left", M, PANEL_L, "accent1", "bg1", "bg1"), ("right", 6.87, PANEL_R, "bg2", "tx1", "tx1")):
    c.shape(px, 2.0, 5.61, 4.65, geom, bg)
    c.ph(f"heading_{side}", px + 0.5, 2.3, 4.6, 0.85, 24, font="mj", bold=True, color=hc, anchor="ctr", line=92)
    c.ph(f"items_{side}", px + 0.5, 3.2, 4.75, 3.3, 19, color=fg, bullet="●", bullet_color="accent4" if side == "left" else "accent2", gap=7)
c.number(11.68, 6.85)
layouts.append(c)

i = Layout("image_text")
i.ph("image", 0, 0, 6.2, 7.5, 16, kind="pic", geom=preset("round2DiagRect", adj1=0, adj2=24000), bg="bg2")
i.ph("title", 6.95, 0.7, 5.53, 2.05, 28, kind="title", font="mj", bold=True, anchor="b", line=95)
i.ph("text", 6.95, 2.95, 5.53, 3.2, 21, line=108)
i.ph("credit", 6.95, 6.45, 4.6, 0.45, 12, color="accent5", anchor="b")
i.number(11.68, 6.85)
layouts.append(i)

b = head("table")
b.ph("table", M, 1.95, TW, 4.55, 15, kind="tbl")
b.ph("source", M, 6.6, 10.4, 0.45, 12, color="accent5", anchor="ctr")
b.number(11.68, 6.85)
layouts.append(b)

g = head("chart")
g.ph("chart", M, 1.95, TW, 4.55, 16, kind="chart")
g.ph("source", M, 6.6, 10.4, 0.45, 12, color="accent5", anchor="ctr")
g.number(11.68, 6.85)
layouts.append(g)

k = head("comparison")
k.ph("comparison", M, 2.0, TW, 4.6, 19, kind="tbl")
k.number(11.68, 6.85)
layouts.append(k)

v = head("timeline")
wave = path(1200, 120, ("M 0 70 C 150 10 250 10 400 60 C 550 110 650 110 800 60 C 950 10 1050 10 1200 50", False))
v.shape(0, 2.75, 13.333, 1.0, wave, None, "accent3", 5)
gap = 0.22
sw = (TW - gap * 4) / 5
for n in range(5):
    sx = M + n * (sw + gap)
    v.ph(f"when_{n + 1}", sx, 2.8, sw, 0.85, 18, font="mj", bold=True, color="bg1", anchor="ctr", align="ctr", inset=0.06, line=90)
    v.ph(f"text_{n + 1}", sx, 3.95, sw, 2.7, 19)
v.number(11.68, 6.85)
layouts.append(v)

q = Layout("quote", "bg2")
q.shape(9.7, 3.6, 5.2, 5.0, leaf, "accent1", "bg2", 3, rot=-4)
q.shape(M, 0.85, 0.95, 0.9, plain_leaf, "accent2")
q.shape(M + 1.05, 0.85, 0.95, 0.9, plain_leaf, "accent2")
q.ph("text", M, 1.95, 9.8, 3.15, 26, font="mj", bold=True, line=102)
q.ph("author", M, 5.2, 8.2, 0.75, 20, bold=True, anchor="b")
q.ph("source", M, 6.05, 7.6, 0.75, 14, color="accent5")
layouts.append(q)

z = Layout("summary", "tx2")
z.shape(-3.0, 2.3, 7.4, 7.05, leaf, "accent1", "tx2", 4, rot=-10)
z.ph("title", 4.75, 0.55, 7.7, 1.55, 30, kind="title", font="mj", bold=True, color="bg1", anchor="ctr", line=95)
z.ph("items", 4.75, 2.25, 7.7, 4.55, 22, color="bg1", bullet="●", bullet_color="accent4", gap=8)
z.number(11.68, 6.85, color="bg2")
layouts.append(z)

if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    build(layouts, {
        "dk1": "23402B", "lt1": "F5F1E4", "dk2": "23492F", "lt2": "E9DFC2", "accent1": "2F6B42", "accent2": "C96A3D",
        "accent3": "8DB36B", "accent4": "E8955F", "accent5": "5A6B55", "accent6": "9A4B24", "hlink": "2F6B42", "folHlink": "5A6B55",
    }, ("Nunito", "Calibri"), "Tabiat 01", str(OUT / "template.pptx"))
    (OUT / "theme.json").write_text(json.dumps({
        "code": "tabiat_01", "name": "Tabiat 01", "family": "Tabiat", "premium": False,
        "subjects": ["Biologiya", "Tibbiyot", "Ekologiya"],
        "fonts": {
            "major": {"name": "Nunito", "files": {"regular": "Nunito-400.ttf", "bold": "Nunito-700.ttf"},
                      "fallback": "Verdana", "license": "SIL OFL 1.1"},
            "minor": {"name": "Calibri", "files": {"regular": "Carlito-Regular.ttf", "bold": "Carlito-Bold.ttf"},
                      "fallback": "Calibri", "license": "Carlito: SIL OFL 1.1. PPTX ichida shrift fayli yo‘q, faqat nomi"},
        },
        "table": {"header_fill": "accent1", "header_text": "bg1", "band": ["bg2", "bg1"], "text": "tx1", "sizes": [19, 15], "accent": "accent6"},
        "chart": {"series": ["accent1", "accent2", "accent3", "accent6", "accent4", "accent5"], "text": "tx1", "grid": "accent3"},
        "watermark": {"x": 4.75, "y": 6.98, "color": "bg2"},
        "slots": {"timeline": {"names": ["when", "text"], "count": 5, "gap": gap,
                               "pill": {"name": "when", "preset": "round2DiagRect", "fills": ["accent1", "accent6"], "adjust": [0.36, 0]}}},
    }, ensure_ascii=False, indent=2) + "\n")
    print("ok", OUT)
