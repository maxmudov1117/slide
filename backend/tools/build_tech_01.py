"""Tech 01: engineering paper on a dark screen. Grid, monospaced headings, outlined blocks and a node graph."""

from pathlib import Path

from tools.themekit import Layout, build, office_font, own_font, path, preset, save_config

OUT = Path(__file__).resolve().parent.parent / "themes" / "tech_01"
RECT = preset("rect")
M, TW = 0.75, 11.83
CELL = 0.625
lines = [f"M {i * 50} 0 L {i * 50} 600" for i in range(1, 22)] + [f"M 0 {i * 50} L 1067 {i * 50}" for i in range(1, 12)]
GRID = path(1067, 600, (" ".join(lines), False))


def base(name, title=True):
    lay = Layout(name)
    lay.shape(0, 0, 13.333, 7.5, GRID, None, "tx2", 0.75)
    if title:
        lay.shape(0, 0.62, 0.42, 1.0, RECT, "accent1")
        lay.ph("title", M, 0.5, 11.2, 1.25, 26, kind="title", font="mj", bold=True, anchor="ctr", line=94)
        lay.number(11.78, 6.88)
    return lay


def box(lay, x, y, w, h, line="accent3", bg="bg1", weight=1.5):
    lay.shape(x, y, w, h, RECT, bg, line, weight)


def tree(lay, x, y, k):
    nodes = [(2.0, 0), (0.8, 1.45), (3.2, 1.45), (0.1, 2.9), (1.5, 2.9), (2.5, 2.9), (3.9, 2.9)]
    links = [(0, 1), (0, 2), (1, 3), (1, 4), (2, 5), (2, 6)]
    d = " ".join(f"M {(nodes[a][0] + .35) * 100} {(nodes[a][1] + .35) * 100} L {(nodes[b][0] + .35) * 100} {(nodes[b][1] + .35) * 100}" for a, b in links)
    lay.shape(x, y, 4.6 * k, 3.6 * k, path(460, 360, (d, False)), None, "accent5", 2)
    for i, (nx, ny) in enumerate(nodes):
        lay.shape(x + nx * k, y + ny * k, 0.7 * k, 0.7 * k, RECT, "accent1" if i in (0, 2, 5) else "bg1", "accent1", 2.25)


layouts = []

t = base("title", False)
tree(t, 7.75, 1.35, 1.1)
t.ph("title", M, 1.55, 6.7, 3.2, 40, kind="ctrTitle", font="mj", bold=True, anchor="b", line=95)
t.shape(M, 5.0, 1.25, 0.09, RECT, "accent1")
t.ph("subtitle", M, 5.2, 6.7, 0.95, 20, color="accent5")
t.ph("author", M, 6.3, 7.6, 0.85, 14, color="accent5", anchor="b")
layouts.append(t)

tl = base("title_long", False)
tree(tl, 9.55, 0.55, 0.68)
tl.ph("title", M, 1.55, 8.5, 3.25, 31, kind="ctrTitle", font="mj", bold=True, anchor="b", line=97)
tl.shape(M, 5.0, 1.25, 0.09, RECT, "accent1")
tl.ph("subtitle", M, 5.2, 9.2, 0.95, 20, color="accent5")
tl.ph("author", M, 6.3, 9.2, 0.85, 14, color="accent5", anchor="b")
layouts.append(tl)

a = base("agenda")
box(a, M, 2.05, 5.79, 4.65)
box(a, M + 6.04, 2.05, 5.79, 4.65)
a.ph("items_left", M + 0.3, 2.3, 5.2, 4.2, 20, bullet="auto", bullet_color="accent1", gap=6)
a.ph("items_right", M + 6.34, 2.3, 5.2, 4.2, 20, bullet="auto", bullet_color="accent1", gap=6)
layouts.append(a)

s = base("section", False)
box(s, M, 1.55, 3.75, 4.4, "accent1", "accent1")
s.ph("number", M, 1.55, 3.75, 4.4, 110, font="mj", bold=True, color="bg1", anchor="ctr", align="ctr", line=80)
s.ph("title", 5.1, 1.55, 7.5, 2.55, 32, kind="title", font="mj", bold=True, anchor="b", line=97)
s.ph("text", 5.1, 4.35, 7.0, 1.55, 22, color="accent5")
layouts.append(s)

x = base("text")
x.ph("items", M, 2.1, TW, 4.65, 23, bullet=">", bullet_color="accent1", gap=10)
layouts.append(x)

c = base("two_column")
for sd, px, col in (("left", M, "accent1"), ("right", M + 6.04, "accent2")):
    box(c, px, 2.05, 5.79, 4.65, col)
    c.shape(px, 2.05, 5.79, 1.0, RECT, "tx2", col, 1.5)
    c.ph(f"heading_{sd}", px + 0.3, 2.1, 5.2, 0.9, 19, font="mj", bold=True, color=col, anchor="ctr", line=92)
    c.ph(f"items_{sd}", px + 0.3, 3.25, 5.2, 3.3, 19, bullet=">", bullet_color=col, gap=6)
layouts.append(c)

i = base("image_text", False)
box(i, M - 0.12, 0.73, 5.74, 5.79, "accent1", None, 1.5)
i.ph("image", M, 0.85, 5.5, 5.55, 16, kind="pic", bg="bg2")
i.ph("title", 7.0, 0.75, 5.6, 2.1, 25, kind="title", font="mj", bold=True, anchor="b", line=96)
i.ph("text", 7.0, 3.1, 5.6, 3.35, 20, line=105)
i.ph("credit", M, 6.72, 5.5, 0.5, 12, color="accent5")
i.number(11.78, 6.88)
layouts.append(i)

for name, kind in (("table", "tbl"), ("chart", "chart")):
    b = base(name)
    b.ph(name, M, 2.0, TW, 4.5, 16, kind=kind)
    b.ph("source", M, 6.72, 10.6, 0.45, 12, color="accent5", anchor="ctr")
    layouts.append(b)

k = base("comparison")
k.ph("comparison", M, 2.05, TW, 4.65, 18, kind="tbl")
layouts.append(k)

v = base("timeline")
gap = 0.25
sw = (TW - gap * 4) / 5
v.shape(0, 3.03, 13.333, 0.05, RECT, "accent3")
for n in range(5):
    sx = M + n * (sw + gap)
    v.ph(f"when_{n + 1}", sx, 2.6, sw, 0.9, 16, font="mj", bold=True, color="accent1", anchor="ctr", align="ctr", inset=0.06, line=92)
    v.ph(f"text_{n + 1}", sx, 3.8, sw, 2.95, 18)
layouts.append(v)

q = base("quote", False)
box(q, M, 0.95, TW, 4.35, "accent1")
q.ph("text", M + 0.5, 1.2, TW - 1.0, 3.85, 25, font="mj", bold=True, anchor="ctr", line=108)
q.ph("author", M, 5.5, 10.4, 0.65, 20, bold=True, color="accent1", anchor="ctr")
q.ph("source", M, 6.2, 10.4, 0.75, 14, color="accent5")
layouts.append(q)

z = base("summary")
box(z, M, 2.05, TW, 4.65, "accent1")
z.ph("items", M + 0.4, 2.3, TW - 0.8, 4.2, 23, bullet=">", bullet_color="accent1", gap=9)
layouts.append(z)

if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    build(layouts, {
        "dk1": "E9EEF4", "lt1": "0E141B", "dk2": "1B2530", "lt2": "18212B", "accent1": "FFB547", "accent2": "6CC3D5",
        "accent3": "4C5D74", "accent4": "9CCB7A", "accent5": "A9B6C6", "accent6": "E58E73", "hlink": "6CC3D5", "folHlink": "A9B6C6",
    }, ("IBM Plex Mono", "Arial"), "Tech 01", str(OUT / "template.pptx"))
    save_config(OUT, code="tech_01", name="Tech 01", family="Tech", premium=True,
                subjects=["Dasturlash", "Muhandislik", "Matematika"],
                fonts={"major": own_font("IBM Plex Mono", "IBMPlexMono-700.ttf"), "minor": office_font("Arial", "LiberationSans")},
                table={"header_fill": "tx2", "header_text": "accent1", "band": ["bg2", "bg1"], "text": "tx1", "sizes": [18, 13], "accent": "accent2", "rule": "accent3"},
                chart={"series": ["accent1", "accent2", "accent4", "accent6", "accent5", "accent3"], "text": "tx1", "grid": "accent3", "gap": 40},
                watermark={"x": 0.75, "y": 6.92, "color": "accent5"},
                slots={"timeline": {"names": ["when", "text"], "count": 5, "gap": gap,
                                    "pill": {"name": "when", "preset": "rect", "fills": ["tx2"], "adjust": []}}})
