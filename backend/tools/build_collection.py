"""Themes 02-07 of every family. Each has its own ornament (tools/art.py), page plan, lettering and colours.

python -m tools.build_collection [code ...]
"""

import io
import sys
from functools import cache
from pathlib import Path

from PIL import Image

from tools import art
from tools.themekit import Layout, build, office_font, own_font, path, preset, save_config

PHOTOS = Path(__file__).resolve().parent / "photos"
THEMES = Path(__file__).resolve().parent.parent / "themes"
RECT, ROUND, DOT = preset("rect"), preset("roundRect", adj=9000), preset("ellipse")
M, R = 0.8, 12.533
OWN = {"nunito": ("Nunito", "Nunito-700.ttf"), "golos": ("Golos Text", "GolosText-700.ttf"), "forum": ("Forum", "Forum-400.ttf"), "serif": ("Source Serif 4", "SourceSerif4-700.ttf"),
       "mono": ("IBM Plex Mono", "IBMPlexMono-700.ttf"), "black": ("Geologica Black", "Geologica-900.ttf")}
OFFICE = {"arial": ("Arial", "LiberationSans"), "times": ("Times New Roman", "LiberationSerif"), "calibri": ("Calibri", "Carlito")}
WIDE = {"mono": .84, "black": .84, "golos": .95, "arial": .96, "nunito": .96}  # wide letters start smaller


class Photo:
    """A picture from tools/photos cut to any box around its focus (parts of the width and the height)."""

    def __init__(self, name, x=.5, y=.5):
        self.name, self.x, self.y = name, x, y

    @cache  # noqa: B019
    def cut(self, w, h, x=None, y=None, zoom=1.0) -> bytes:
        im = Image.open(PHOTOS / f"{self.name}.jpg").convert("RGB")
        k = min(im.width / w, im.height / h) / zoom
        cw, ch = w * k, h * k
        left = min(max(im.width * (self.x if x is None else x) - cw / 2, 0), im.width - cw)
        top = min(max(im.height * (self.y if y is None else y) - ch / 2, 0), im.height - ch)
        scale = min(1, 120 * w / cw)  # 120 dots per inch is enough for a projector
        out = io.BytesIO()
        im.crop((round(left), round(top), round(left + cw), round(top + ch))).resize((round(cw * scale), round(ch * scale)), Image.LANCZOS).save(out, "JPEG", quality=80, optimize=True)
        return out.getvalue()


def veil(angle, *stops):
    """The background colour laid over a photo: (position, how solid) in per cent."""
    gs = "".join(f'<a:gs pos="{p * 1000}"><a:schemeClr val="bg1"><a:alpha val="{a * 1000}"/></a:schemeClr></a:gs>' for p, a in stops)
    return f'<a:gradFill rotWithShape="1"><a:gsLst>{gs}</a:gsLst><a:lin ang="{angle * 60000}" scaled="0"/></a:gradFill>'


class Plan:
    def __init__(self, code, name, colors, major, minor, art_fn, *, strip=None, head="under", side="none", cover="right", part="half", cols="panels", pill="rect", quote="dark", end="art",
                 bullet="•", panel=ROUND, on1="bg1", premium=False, subjects=(), table="fill", chart=None, cover_bg="bg1", rows="bg2"):
        self.__dict__.update(locals())
        self.strip = strip or art_fn
        self.k = WIDE.get(major, 1)
        self.bold = major not in ("forum", "black")
        self.left = M + (.75 if side == "left" else 0)
        self.right = R - (.75 if side == "right" else 0)
        self.w = self.right - self.left
        self.layouts = [self.title("title"), self.title("title_long"), self.agenda(), self.section(), self.text(), self.two(), self.image(), self.data("table", "tbl"), self.data("chart", "chart"), self.compare(), self.time(), self.said(), self.summary()]

    def size(self, v):
        return round(v * self.k)

    def draw(self, lay, fn, x, y, w, h):
        if isinstance(fn, Photo):
            lay.picture(fn.cut(w, h), x, y, w, h)
            return
        for d, fill_, line, lw in fn(w * 100, h * 100):
            lay.shape(x, y, w, h, path(int(w * 100), int(h * 100), (d, bool(fill_))), fill_, line, lw)

    # ── pieces ───────────────────────────────────────────────────────────
    def page(self, name, title=True):
        lay = Layout(name)
        if self.side == "right":
            self.draw(lay, self.strip, 12.733, 0, .6, 7.5)
        elif self.side == "left":
            self.draw(lay, self.strip, 0, 0, .6, 7.5)
        elif self.side == "bottom":
            self.draw(lay, self.strip, 0, 7.1, 13.333, .4)
        elif self.side == "corner":
            self.draw(lay, self.strip, 11.75, .35, 1.2, 1.2)
        if title:
            self.heading(lay)
            lay.number(self.right - .8, 6.72 if self.side == "bottom" else 6.95, h=.3)
        return lay

    def heading(self, lay):
        x, w, s, col, align = self.left, self.w - (1.3 if self.side == "corner" else 0), self.size(30), "tx1", "l"
        if self.head == "band":
            a = .6 if self.side == "left" else 0
            lay.shape(a, 0, (12.733 if self.side == "right" else 13.333) - a, 1.75, RECT, "accent1")
            col = self.on1
        elif self.head == "bar":
            lay.shape(x, .6, .12, 1.1, RECT, "accent1")
            x, w = x + .35, w - .35
        elif self.head == "center":
            lay.shape(x + w / 2 - .6, 1.78, 1.2, .05, RECT, "accent1")
            align = "ctr"
        elif self.head == "tab":
            lay.shape(0, .5, x + w * .97, 1.25, preset("round2SameRect", adj1=0, adj2=0) if self.panel == RECT else preset("round2DiagRect", adj1=0, adj2=24000), "accent1")
            w, col = w * .94, self.on1
        elif self.head == "box":
            lay.shape(x, .5, w, 1.3, self.panel, "bg2")
            x, w = x + .25, w - .5
        elif self.head == "line":
            lay.rule(x, 1.82, self.w, "tx1", .03)
        else:
            lay.shape(x, 1.78, .9, .07, RECT, "accent1")
        lay.ph("title", x, .52, w, 1.2, s, kind="title", font="mj", bold=self.bold, color=col, anchor="ctr", align=align, line=95)

    # ── covers ───────────────────────────────────────────────────────────
    def title(self, name):
        long, bg = name != "title", self.cover_bg
        ink, soft = {"accent1": (self.on1, self.on1), "tx1": ("bg1", "bg1")}.get(bg, ("tx1", "accent5"))
        lay, s = Layout(name, bg), self.size(35 if long else 52)

        def words(x, w, y, h, align="l", anchor="b", sub=1.08, gap=.2, who=1.1):
            lay.ph("title", x, y, w, h, s, kind="ctrTitle", font="mj", bold=self.bold, color=ink, anchor=anchor, align=align, line=95)
            lay.ph("subtitle", x, y + h + gap, w, sub, 20, color=soft, align=align)
            lay.ph("author", x, y + h + gap + sub + .1, w, who, 14, color=soft, align=align, anchor="b")

        c = self.cover
        if c == "right":
            self.draw(lay, self.art_fn, 8.6, 0, 4.733, 7.5)
            words(M, 7.4, .9, 3.5)
        elif c == "left":
            self.draw(lay, self.art_fn, 0, 0, 4.5, 7.5)
            words(5.1, 7.6, .9, 3.5)
        elif c == "bottom":
            self.draw(lay, self.art_fn, 0, 4.75, 13.333, 2.75)
            words(M, 11.7, .35, 2.35, sub=.75, gap=.12, who=.85)
        elif c == "top":
            self.draw(lay, self.art_fn, 0, 0, 13.333, 2.3)
            words(M, 11.7, 2.55, 2.55, sub=.95, who=.85)
        elif c == "frame":
            self.draw(lay, self.art_fn, .45, .45, 12.433, 6.6)
            words(2.0, 9.333, 1.35, 2.75, "ctr")
        elif c == "disc":
            self.draw(lay, self.art_fn, 8.35, 1.2, 4.6, 5.1)
            lay.shape(M, .85, .9, .09, RECT, "accent1")
            words(M, 7.2, 1.0, 3.4)
        elif c == "full":  # the picture leaves the left side calm
            self.draw(lay, self.art_fn, 0, 0, 13.333, 7.5)
            words(M, 7.6, .9, 3.5)
        elif c == "window":  # a sheet of paper on the photo
            self.draw(lay, self.art_fn, 0, 0, 13.333, 7.5)
            lay.shape(0, .6, 8.7, 6.45, RECT, "bg1")
            lay.shape(8.7, .6, .1, 6.45, RECT, "accent1")
            words(M, 7.5, .9, 3.3)
        elif c == "space":  # the photo melts into the dark
            lay.picture(self.art_fn.cut(8.6, 7.5), 4.733, 0, 8.6, 7.5)
            lay.shape(4.733, 0, 5.2, 7.5, RECT, veil(0, (0, 100), (45, 70), (100, 0)))
            words(M, 7.5, .9, 3.5)
        elif c == "dusk":  # words in the dark lower half
            self.draw(lay, self.art_fn, 0, 0, 13.333, 7.5)
            lay.shape(0, 2.2, 13.333, 5.3, RECT, veil(90, (0, 0), (40, 72), (100, 90)))
            words(M, 11.7, 3.0, 2.0, sub=.75, gap=.12, who=.85)
        elif c == "margin":  # the photo itself has an empty right side
            lay.picture(self.art_fn.cut(13.333, 7.5, 1, .45, 1.2), 0, 0, 13.333, 7.5)
            soft = ink  # a paler ink is hard to read on the pink
            words(6.55, 6.1, .9, 3.5)
        elif c == "huge":
            self.draw(lay, self.art_fn, 9.4, 4.55, 3.133, 2.45)
            lay.rule(M, .55, 11.733, "tx1", .05)
            lay.rule(M, 4.25, 11.733, "tx1", .02)
            lay.ph("title", M, .7, 11.733, 3.4, self.size(48 if long else 88), kind="ctrTitle", font="mj", bold=self.bold, color=ink, anchor="ctr", line=88)
            lay.ph("subtitle", M, 4.5, 8.2, 1.15, 20, color=soft)
            lay.ph("author", M, 5.85, 8.2, 1.1, 14, color=soft, anchor="b")
        elif c == "card":
            self.draw(lay, self.art_fn, 0, 0, 13.333, 7.5)
            lay.shape(1.3, .8, 10.733, 6.0, self.panel, bg)
            words(1.8, 9.733, 1.25, 2.75, "ctr")
        return lay

    # ── inner pages ──────────────────────────────────────────────────────
    def agenda(self):
        lay, w = self.page("agenda"), (self.w - .5) / 2
        for i, side in enumerate(("left", "right")):
            lay.ph(f"items_{side}", self.left + i * (w + .5), 2.25, w, 4.35, 20, bullet="auto", bullet_color="accent6", gap=7)
        return lay

    def section(self):
        p, n = self.part, self.size(170)
        if p == "half":
            lay = Layout("section")
            lay.shape(0, 0, 4.9, 7.5, RECT, "accent1")
            lay.ph("number", .2, 1.6, 4.5, 3.6, n, font="mj", bold=self.bold, color=self.on1, anchor="ctr", align="ctr", line=80)
            box, ink = (5.6, 7.1, .9, 3.2), "tx1"
        elif p == "full":
            lay = Layout("section", "accent1")
            lay.ph("number", M, .5, 5.0, 2.7, n, font="mj", bold=self.bold, color=self.on1, anchor="ctr", line=80)
            box, ink = (M, 11.5, 3.2, 2.0), self.on1
        elif p == "art":
            lay = Layout("section")
            self.draw(lay, self.art_fn, 0, 0, 13.333, 2.6)
            lay.ph("number", M, 3.1, 3.2, 3.2, self.size(130), font="mj", bold=self.bold, color="accent6", anchor="ctr", line=80)
            box, ink = (4.2, 8.3, 2.95, 2.2), "tx1"
        else:  # middle
            lay = Layout("section", "bg2")
            lay.shape(4.916, .55, 3.5, 3.0, DOT if self.panel != RECT else RECT, "accent1")
            lay.ph("number", 4.916, .6, 3.5, 2.9, self.size(110), font="mj", bold=self.bold, color=self.on1, anchor="ctr", align="ctr", line=80)
            lay.ph("title", 1.2, 3.75, 10.933, 1.75, self.size(36), kind="title", font="mj", bold=self.bold, anchor="ctr", align="ctr", line=95)
            lay.ph("text", 1.8, 5.65, 9.733, 1.1, 21, align="ctr")
            return lay
        x, w, y, h = box
        lay.ph("title", x, y, w, h, self.size(34 if p == "half" else 38), kind="title", font="mj", bold=self.bold, color=ink, anchor="b", line=96)
        lay.ph("text", x, y + h + .25, w, 1.4, 21, color=ink)
        return lay

    def text(self):
        lay = self.page("text")
        lay.ph("items", self.left, 2.2, self.w, 4.45, 21, bullet=self.bullet, bullet_color="accent6", gap=7)
        return lay

    def two(self):
        lay, st = self.page("two_column"), self.cols
        w = (self.w - .4) / 2
        for i, side in enumerate(("left", "right")):
            x, head = self.left + i * (w + .4), "accent6"
            strong = ("accent1", "tx1")[i]
            if st == "panels":
                lay.shape(x, 2.15, w, 4.5, self.panel, "bg2")
            elif st == "outline":
                lay.shape(x, 2.15, w, 4.5, self.panel, None, "accent1" if i == 0 else "accent2", 2)
            elif st == "tops":
                lay.shape(x, 2.15, w, .09, RECT, strong)
                head = "tx1"
            elif st == "middle":
                if i:
                    lay.vline(x - .21, 2.25, 4.3, "accent3", .025)
            elif st == "heads":
                lay.shape(x, 2.15, w, 1.1, self.panel, "accent1" if i == 0 else "accent6")
                head = self.on1 if i == 0 else "bg1"
            pad = 0.1 if st in ("tops", "middle") else .28
            lay.ph(f"heading_{side}", x + pad, 2.22, w - 2 * pad, .98, self.size(23), font="mj", bold=self.bold, color=head, anchor="ctr", line=94)
            lay.ph(f"items_{side}", x + pad, 3.36, w - 2 * pad, 3.24, 17 if self.side == "left" else 19 if pad < .2 else 18, bullet=self.bullet, bullet_color="accent6", gap=5)
        return lay

    def image(self):
        lay = Layout("image_text")
        flip = self.cover == "left"
        x = 7.2 if flip else M
        lay.ph("image", 0 if flip else 6.733, 0, 6.6, 7.5, 16, kind="pic", bg="bg2")
        lay.ph("title", x, .6, 5.35, 2.05, self.size(26), kind="title", font="mj", bold=self.bold, anchor="b", line=97)
        lay.shape(x, 2.82, .9, .07, RECT, "accent1")
        lay.ph("text", x, 3.1, 5.35, 3.35, 19, line=104)
        lay.ph("credit", x, 6.6, 5.2, .5, 12, color="accent5", anchor="b")
        return lay

    def data(self, name, kind):
        lay = self.page(name)
        lay.ph(name, self.left, 2.1, self.w, 4.3, 16, kind=kind)
        lay.ph("source", self.left, 6.55, self.w - 1.1, .45, 12, color="accent5", anchor="ctr")
        return lay

    def compare(self):
        lay = self.page("comparison")
        lay.ph("comparison", self.left, 2.1, self.w, 4.5, 18, kind="tbl")
        return lay

    def time(self):
        lay, gap = self.page("timeline"), .18
        sw = (self.w - gap * 4) / 5
        flat = self.pill is None
        if flat:
            lay.rule(self.left, 3.5, self.w, "accent1", .05)
        for n in range(5):
            x = self.left + n * (sw + gap)
            lay.ph(f"when_{n + 1}", x, 2.35, sw, 1.05, self.size(16), font="mj", bold=self.bold, color="accent6" if flat else self.on1, anchor="b" if flat else "ctr", align="l" if flat else "ctr", inset=0 if flat else .08, line=94)
            lay.ph(f"text_{n + 1}", x, 3.75, sw, 2.85, 17 if self.side in ("none", "bottom", "corner") else 16)
        return lay

    def said(self):
        q, s = self.quote, self.size(29)
        if q == "center":
            lay = Layout("quote", "bg2")
            lay.glyph("“", 5.66, .3, 2.0, 1.5, 120, "accent1", "ctr")
            lay.ph("text", 1.2, 1.7, 10.933, 3.55, s, font="mj", bold=self.bold, anchor="ctr", align="ctr", line=102)
            lay.ph("author", 1.8, 5.35, 9.733, .65, 20, bold=True, color="accent6", align="ctr", anchor="b")
            lay.ph("source", 1.8, 6.1, 9.733, .8, 14, align="ctr")
            return lay
        if q == "art":
            lay = Layout("quote")
            self.draw(lay, self.art_fn, 0, 0, 3.2, 7.5)
            x, w, ink, soft = 3.9, 8.7, "tx1", "accent5"
        elif q == "accent":
            lay = Layout("quote", "accent1")
            lay.glyph("“", M, .3, 2.0, 1.5, 120, self.on1)
            x, w, ink, soft = M, 11.7, self.on1, self.on1
        else:
            lay = Layout("quote", "tx1")
            lay.shape(M, 1.0, .12, 5.6, RECT, "accent1")
            x, w, ink, soft = M + .55, 11.0, "bg1", "bg1"
        lay.ph("text", x, 1.4 if q == "accent" else .9, w, 3.9 if q != "art" else 4.2, self.size(25) if q == "art" else s, font="mj", bold=self.bold, color=ink, anchor="ctr", line=102)
        lay.ph("author", x, 5.3, w, .7, 19 if q == "art" else 20, bold=True, color=ink, anchor="b")
        lay.ph("source", x, 6.05, w, .8, 14, color=soft)
        return lay

    def summary(self):
        e = self.end
        if e == "art":
            lay = Layout("summary")
            self.draw(lay, self.art_fn, 10.0, 0, 3.333, 7.5)
            x, w, ink, self.mark = M, 8.7, "tx1", "accent5"
        elif e == "dark":
            lay = Layout("summary", "tx1")
            lay.shape(0, 0, 13.333, .35, RECT, "accent1")
            x, w, ink, self.mark = M, 11.7, "bg1", "bg1"
        elif e == "side":
            lay = Layout("summary")
            lay.shape(0, 0, 4.6, 7.5, RECT, "accent1")
            lay.ph("title", .6, .8, 3.6, 5.2, self.size(27), kind="title", font="mj", bold=self.bold, color=self.on1, anchor="t", line=98)
            lay.ph("items", 5.2, .9, 7.35, 5.7, 22, bullet=self.bullet, bullet_color="accent6", gap=10)
            self.mark = "accent5"
            return lay
        else:  # panel
            lay = Layout("summary", "bg2")
            lay.shape(.5, .45, 12.333, 6.3, self.panel, "bg1")
            x, w, ink, self.mark = 1.0, 11.3, "tx1", "tx1"
        lay.ph("title", x, .7, w, 1.35, self.size(32), kind="title", font="mj", bold=self.bold, color=ink, anchor="ctr", line=95)
        lay.ph("items", x, 2.35, w, 4.25, 21, color=ink, bullet=self.bullet, bullet_color="bg1" if e == "dark" else "accent6", gap=9)
        return lay

    # ── output ───────────────────────────────────────────────────────────
    def save(self):
        out = THEMES / self.code
        (out / "preview").mkdir(parents=True, exist_ok=True)
        bg, tx, soft, a1, a2, a3, muted, deep = self.colors.split()
        major = own_font(*OWN[self.major]) | ({} if self.bold else {"bold": False}) if self.major in OWN else office_font(*OFFICE[self.major])
        build(self.layouts, {"dk1": tx, "lt1": bg, "dk2": tx, "lt2": soft, "accent1": a1, "accent2": a2, "accent3": a3, "accent4": deep, "accent5": muted, "accent6": deep, "hlink": deep, "folHlink": muted},
              (major["name"], OFFICE[self.minor][0]), self.name, str(out / "template.pptx"))
        look = {"fill": {"header_fill": "accent1", "header_text": self.on1, "band": [self.rows, None]}, "dark": {"header_fill": "tx1", "header_text": "bg1", "band": [None, None], "rule": "accent3"},
                "lines": {"header_fill": None, "header_text": "tx1", "band": [None, None], "rule": "accent2"}}[self.table]
        slot = {"names": ["when", "text"], "count": 5, "gap": .18}
        if self.pill:
            slot["pill"] = {"name": "when", "preset": self.pill, "fills": ["accent1", "accent1"], "adjust": {"roundRect": [.25], "homePlate": [.18], "snip1Rect": [.25], "round2DiagRect": [.3, 0]}.get(self.pill, [])}
        save_config(out, code=self.code, name=self.name, family=self.code[:-3].capitalize(), premium=self.premium, subjects=list(self.subjects),
                    fonts={"major": major, "minor": office_font(*OFFICE[self.minor])}, table={**look, "text": "tx1", "sizes": [19, 14, 13], "accent": "accent6"},
                    chart={"series": ["accent1", "accent2", "accent3", "accent6", "accent5", "tx1"], "text": "tx1", "grid": "accent3", **(self.chart or {})},
                    watermark={"x": 5.2 if self.end == "side" else 1.0 if self.end == "panel" else M, "y": 6.98, "color": self.mark}, slots={"timeline": slot})
        credit = ""
        if isinstance(self.art_fn, Photo):
            _, author, terms, url = (x.strip() for x in next(r for r in (PHOTOS / "LICENSES.md").read_text().splitlines() if f"{self.art_fn.name}.jpg" in r).strip("|").split("|"))
            credit = f"- Surat: {author}, {terms}. {url}\n"
        (out / "LICENSES.md").write_text(f"# {self.name}: litsenziyalar\n\n- Dizayn, naqsh va shablon: Yopdim uchun noldan chizilgan (`tools/build_collection.py`, `tools/art.py`).\n- Sarlavha: {major['name']}. {major['license']}.\n- Asosiy matn: {OFFICE[self.minor][0]}. {office_font(*OFFICE[self.minor])['license']}.\n{credit}")


# colours: background, text, soft panel, main, second, third, muted text, deep text
def collection():
    P = Plan
    return [
        P("tabiat_02", "Tog‘lar", "FBF8F1 22302B E9EBDD 5E8268 A3BDA0 F0B65B 56635C 2F5A42", "serif", "calibri", art.hills, head="under", side="bottom", cover="bottom", part="art", cols="panels", pill="roundRect", quote="center", end="art", on1="bg1", subjects=["Geografiya", "Turizm", "Ekologiya"]),
        P("tabiat_03", "To‘lqin", "F6FAFB 0F2F3D DCEDF1 176B87 5BA7BD A9D3DE 4A6470 0F5068", "nunito", "calibri", art.waves, head="center", side="none", cover="top", part="full", cols="tops", pill="round2DiagRect", quote="accent", end="panel", bullet="–", table="dark", subjects=["Geografiya", "Fizika", "Ekologiya"], chart={"bar": "horizontal"}),
        P("tabiat_04", "Novda", "12241C EFF3E6 1D362B 8FC27A 4E8A5B D9C77E A9BBAA B9DF9F", "forum", "arial", art.fern, head="line", side="right", cover="right", part="middle", cols="middle", pill=None, quote="art", end="panel", on1="bg1", premium=True, table="lines", subjects=["Biologiya", "Agronomiya", "Farmatsiya"]),
        P("tabiat_05", "Hujayra", "FFFFFF 2B1F2E FBE9E6 C8453B F2A79B 7FC4BD 6A5B66 A32F27", "arial", "arial", art.cells, head="bar", side="corner", cover="left", part="half", cols="outline", pill="rect", quote="dark", end="side", subjects=["Tibbiyot", "Biologiya", "Kimyo"]),
        P("akademik_02", "Ustunlar", "FFFFFF 14233B E8ECF3 1F3F73 9FB1CF C9A24B 55617A 1F3F73", "times", "times", art.temple, strip=art.colonnade, head="line", side="none", cover="disc", part="half", cols="heads", pill="homePlate", quote="dark", end="art", panel=RECT, bullet="■", subjects=["Huquq", "Siyosatshunoslik", "Falsafa"]),
        P("akademik_03", "Kutubxona", "FAF5EC 33201B EFE3D0 7D2B2B C28E5C 4F6B5C 6E5A50 7D2B2B", "serif", "times", art.shelf, head="band", side="none", cover="right", part="full", cols="panels", pill="rect", quote="art", end="panel", panel=RECT, premium=True, table="dark", subjects=["Filologiya", "Pedagogika", "Adabiyot"]),
        P("akademik_04", "Daftar", "FDFDF8 1C2B4A EEF2FA 2F5FB3 E2574C B9CBE8 56627C 23498C", "calibri", "calibri", art.ruled, head="tab", side="left", cover="left", part="middle", cols="middle", pill=None, quote="center", end="dark", table="lines", bullet="–", subjects=["Pedagogika", "Boshlang‘ich ta’lim", "Metodika"]),
        P("akademik_05", "O‘sish", "F7FAF7 13281F E0EDE4 14694A 7FB79B E0A23A 4F6459 0F5239", "golos", "arial", art.growth, head="under", side="none", cover="bottom", part="art", cols="tops", pill="homePlate", quote="accent", end="side", panel=RECT, subjects=["Iqtisodiyot", "Moliya", "Buxgalteriya"], chart={"gap": 30}),
        P("minimal_02", "Halqa", "F8FAFC 1B2A38 E6EDF4 2C6E9B 8DB4CE C5D6E2 54687A 1F567C", "calibri", "calibri", art.rings, head="line", side="none", cover="disc", part="middle", cols="middle", pill=None, quote="center", end="art", table="lines", subjects=["Psixologiya", "Sotsiologiya"]),
        P("minimal_03", "Tun", "141416 F4F2EC 232327 F2C14E 8C8676 5A564C ABA79C F2C14E", "golos", "arial", art.halo, head="bar", side="none", cover="disc", part="full", cols="tops", pill=None, quote="accent", end="side", on1="bg1", panel=RECT, premium=True, table="lines", bullet="–", subjects=["Menejment", "Marketing"]),
        P("minimal_04", "Nafas", "FFFFFF 26332D EDF2EC 56765F BFD0C1 DDE6DC 5A6B61 3F5C48", "nunito", "calibri", art.arcs, head="box", side="none", cover="right", part="half", cols="panels", pill="roundRect", quote="art", end="panel", subjects=["Psixologiya", "Pedagogika", "Tibbiyot"]),
        P("minimal_05", "Ramka", "FBF4F1 3A2329 F3E3DE 9E4A5A D9A5A0 E6CBC3 735A5F 8A3A4A", "forum", "calibri", art.brackets, head="center", side="none", cover="frame", part="middle", cols="outline", pill="rect", quote="accent", end="dark", panel=RECT, table="lines", subjects=["San’at", "Madaniyat", "Etika"]),
        P("tech_02", "Plata", "F5F8F7 10231E DFEAE6 0E7C61 5FB59C F0A53A 4B625B 0B5F4A", "mono", "arial", art.circuit, head="under", side="none", cover="right", part="half", cols="outline", pill="snip1Rect", quote="dark", end="art", panel=RECT, bullet="■", subjects=["Elektronika", "Robototexnika", "Informatika"]),
        P("tech_03", "Panjara", "0E1B2E EAF1FA 182A44 F28C3A 3D5F8C 6E8FB8 A5B7CE FFB070", "golos", "arial", art.hexes, head="band", side="none", cover="right", part="art", cols="panels", pill="homePlate", quote="art", end="art", on1="bg1", panel=RECT, premium=True, subjects=["Kimyo", "Muhandislik", "Materialshunoslik"]),
        P("tech_04", "Signal", "0B2426 E6F4F1 12353A 55D6B4 2E8C86 2B5F63 9DBDBB 7FE6CB", "arial", "arial", art.sines, head="bar", side="none", cover="top", part="full", cols="tops", pill=None, quote="center", end="panel", on1="bg1", premium=True, table="lines", bullet="–", subjects=["Fizika", "Matematika", "Telekommunikatsiya"]),
        P("tech_05", "Chizma", "1D4E89 FFFFFF 285C9B FFFFFF 9CC2EA 7FAAD8 D3E4F6 FFE08A", "mono", "calibri", art.blueprint, strip=art.ruled, head="box", side="none", cover="disc", part="middle", cols="outline", pill="rect", quote="center", end="art", on1="bg1", panel=RECT, premium=True, table="lines", subjects=["Muhandislik", "Arxitektura", "Qurilish"]),
        P("tarixiy_02", "Adras", "FFF9EF 3A1420 F7E6D0 A81E3B E0912F 1F6E6A 6E4D50 8C1630", "serif", "calibri", art.ikat, head="under", side="right", cover="right", part="half", cols="panels", pill="rect", quote="art", end="art", panel=RECT, premium=True, subjects=["Madaniyat", "San’at", "Etnografiya"]),
        P("tarixiy_03", "Koshin", "F4FAFA 0C2F3F D9ECEE 0F6E84 E0B04A 63B7C1 446370 0B5567", "forum", "arial", art.tiles, head="center", side="bottom", cover="card", part="middle", cols="heads", pill="round2DiagRect", quote="center", end="panel", premium=True, subjects=["Tarix", "Arxitektura", "Turizm"]),
        P("tarixiy_04", "Qo‘lyozma", "F8EFDC 3B2A1A EFE0C2 8A5A2B B98A4E D8BE92 6B5640 7A4A1E", "times", "times", art.scroll, head="center", side="none", cover="frame", part="full", cols="middle", pill=None, quote="center", end="dark", panel=RECT, table="lines", bullet="–", subjects=["Tarix", "Adabiyot", "Dinshunoslik"]),
        P("tarixiy_05", "Ravoq", "FFF8F2 402218 F6E3D5 B5532F E3A27C 7E9C8C 74574B 94401F", "nunito", "calibri", art.arcade, head="tab", side="none", cover="bottom", part="art", cols="tops", pill="roundRect", quote="dark", end="side", subjects=["Arxitektura", "Turizm", "Tarix"]),
        P("ijodiy_02", "Shakllar", "FFFDF7 1A1A1A F3EEDF E23D2E 2456C4 F6BE2C 5C594F B3271A", "black", "arial", art.bauhaus, head="under", side="right", cover="right", part="art", cols="tops", pill="rect", quote="art", end="art", panel=RECT, premium=True, table="dark", bullet="■", subjects=["Dizayn", "San’at", "Arxitektura"]),
        P("ijodiy_03", "Tezlik", "FFFFFF 1D1433 F1EEF8 E8436A 2A1F4F FFB84D 5D5670 B3214A", "golos", "arial", art.slants, head="band", side="none", cover="left", part="full", cols="heads", pill="homePlate", quote="dark", end="dark", on1="tx1", panel=RECT, premium=True, subjects=["Sport", "Marketing", "Logistika"]),
        P("ijodiy_04", "Suhbat", "F4F8FF 14264A E1EBFD 2F6BE0 FF8A5C 7CC8B8 526285 1F4FB0", "nunito", "calibri", art.bubbles, head="box", side="none", cover="disc", part="middle", cols="panels", pill="roundRect", quote="accent", end="side", subjects=["Chet tili", "Jurnalistika", "Muloqot"]),
        P("ijodiy_05", "Nuqtalar", "FFF6E5 251B12 FFE7BF F2762E 1E8A8A FFC857 66564A A84410", "black", "calibri", art.halftone, head="tab", side="none", cover="right", part="half", cols="outline", pill="snip1Rect", quote="center", end="panel", on1="tx1", panel=RECT, premium=True, subjects=["Reklama", "Kino", "Media"]),
        P("tabiat_06", "Shafaq", "14131F F6EFE8 211B2A F08A4B 8E3B4E F6C56B B9AEB4 F6B07A", "golos", "arial", art.dawn, head="under", cover="full", part="art", cols="middle", pill=None, quote="accent", end="panel", on1="bg1", panel=RECT, premium=True, table="lines", bullet="–", subjects=["Astronomiya", "Ekologiya", "Geografiya"]),
        P("akademik_06", "Gazeta", "FAFAF7 121212 ECEBE6 C22A1F 6B6B66 BFBDB5 55544F A3211A", "serif", "times", art.press, head="line", cover="huge", part="full", cols="tops", pill="rect", quote="dark", end="panel", panel=RECT, table="dark", bullet="■", subjects=["Jurnalistika", "Siyosatshunoslik", "Huquq"]),
        P("minimal_06", "Qum", "FBF7F0 33291F F1E8DA A0714A CDD3C0 E6CFAE 5A4D3F 7F5532", "calibri", "calibri", art.dunes, head="center", cover="full", part="art", cols="panels", pill="roundRect", quote="center", end="art", subjects=["Psixologiya", "Falsafa", "Etika"]),
        P("tech_06", "Metro", "FFFFFF 1B2233 EDF0F6 D33A34 2C6FC9 2F9E63 566074 AE2A25", "arial", "arial", art.metro, head="tab", cover="bottom", part="art", cols="heads", pill="homePlate", quote="art", end="panel", panel=RECT, premium=True, subjects=["Logistika", "Transport", "Geografiya"]),
        P("tarixiy_06", "Anor", "FBF5E9 1C2340 F6E4CC B3263A 34508A E9A33B 5A5E78 24396B", "forum", "calibri", art.anor, head="center", cover="right", part="half", cols="outline", pill="round2DiagRect", quote="art", end="art", premium=True, subjects=["San’at", "Madaniyat", "Adabiyot"]),
        P("tabiat_07", "Ko‘l", "FFFFFF 1F2A33 E9EEF1 3E6A86 A9835A C9D3D8 53626C 2F546C", "serif", "calibri", Photo("kol", .5, .42), head="line", cover="window", part="art", cols="tops", pill="rect", quote="art", end="art", panel=RECT, premium=True, table="dark", subjects=["Geografiya", "Ekologiya", "Turizm"]),
        P("akademik_07", "Fasad", "FFFFFF 16242E E8EEF2 2B5D78 8FB0C0 C5D5DD 52626D 23506A", "golos", "arial", Photo("fasad", .3, .7), head="bar", cover="left", part="art", cols="outline", pill="homePlate", quote="dark", end="art", panel=RECT, premium=True, bullet="■", subjects=["Iqtisodiyot", "Menejment", "Huquq"]),
        P("minimal_07", "Oqshom", "232E3E F7F1EC 2E3B4E E3A48F 8A93A6 6F7C90 C3C8D1 F0BCAA", "nunito", "calibri", Photo("oqshom", .5, .6), head="under", cover="dusk", part="art", cols="middle", pill=None, quote="art", end="art", on1="bg1", premium=True, table="lines", bullet="–", subjects=["Psixologiya", "Falsafa", "Adabiyot"]),
        P("tech_07", "Koinot", "05090D EAF6F5 0F1C22 3FC1B5 C2314A 2A6F6C 9DB6B8 7ADBD1", "arial", "arial", Photo("koinot", .5, .5), head="bar", cover="space", part="art", cols="outline", pill="rect", quote="art", end="art", on1="bg1", panel=RECT, premium=True, table="lines", bullet="–", subjects=["Astronomiya", "Fizika", "Informatika"]),
        P("tarixiy_07", "Xiva", "FBF6EC 1B2347 F1E7D3 2A46A8 B5894A D9BE8C 585C76 22398A", "forum", "calibri", Photo("xiva", .5, .4), head="center", cover="right", part="art", cols="panels", pill="round2DiagRect", quote="art", end="art", premium=True, subjects=["Tarix", "Arxitektura", "Turizm"]),
        P("ijodiy_07", "Qalamlar", "FFF6F4 33211F FBE0DC C5403A 2F6B4F E9A13B 705652 A5322D", "nunito", "calibri", Photo("qalamlar", .36, .45), head="under", cover="margin", part="middle", cols="heads", pill="roundRect", quote="art", end="art", premium=True, subjects=["San’at", "Pedagogika", "Dizayn"]),
        P("ijodiy_06", "Kulgich", "FFFBF2 2D2A3E FCE8D2 F0785A 8CCBD6 FFC94D 605C72 B8452B", "nunito", "calibri", art.smiles, head="box", cover="disc", part="middle", cols="panels", pill="roundRect", quote="center", end="art", on1="tx1", subjects=["Boshlang‘ich ta’lim", "Pedagogika", "Metodika"]),
    ]


if __name__ == "__main__":
    for plan in collection():
        if not sys.argv[1:] or plan.code in sys.argv[1:]:
            plan.save()
            print(plan.code)
