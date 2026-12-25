"""JSON + theme -> editable PPTX. Text goes into named placeholders; tables and charts are native objects."""

import copy
import io
from pathlib import Path

from pptx.chart.data import CategoryChartData
from pptx.dml.color import MSO_THEME_COLOR
from pptx.enum.chart import XL_CHART_TYPE, XL_LABEL_POSITION, XL_LEGEND_POSITION, XL_MARKER_STYLE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Emu, Inches, Pt

from ..schema import Deck
from .fit import A, Box, fits, needed
from .theme import Theme

COLORS = {"tx1": MSO_THEME_COLOR.TEXT_1, "bg1": MSO_THEME_COLOR.BACKGROUND_1, "tx2": MSO_THEME_COLOR.TEXT_2,
          "bg2": MSO_THEME_COLOR.BACKGROUND_2, **{f"accent{i}": getattr(MSO_THEME_COLOR, f"ACCENT_{i}") for i in range(1, 7)}}
BULLET = {A + x for x in ("buClr", "buFont", "buChar", "buAutoNum")}
LOCALE = {"uz-Latn": "uz-Latn-UZ", "uz-Cyrl": "uz-Cyrl-UZ", "ru": "ru-RU", "en": "en-US"}


class Overflow(Exception):
    """Text does not fit. The caller shortens it or splits the slide."""

    def __init__(self, slide: int, field: str, need: float, have: float):
        self.slide, self.field, self.need, self.have = slide, field, need, have
        super().__init__(f"slide {slide}: '{field}' needs {need:.0f}pt, has {have:.0f}pt")


class PptxRenderer:
    def __init__(self, theme: Theme, deck: Deck, media: Path, watermark: str = ""):
        self.theme, self.deck, self.media, self.watermark = theme, deck, media, watermark
        self.prs = theme.open()
        self.layouts = theme.layouts(self.prs)

    def render(self) -> bytes:
        for self.n, data in enumerate(self.deck.slides, 1):
            layout = self._pick(data)
            self.slide = self.prs.slides.add_slide(layout)
            names = {p.placeholder_format.idx: p for p in layout.placeholders}
            self.boxes = {p.name: p for p in names.values()}
            self.ph = {}
            for p in self.slide.placeholders:
                p.name = names[p.placeholder_format.idx].name
                self.ph[p.name] = p
            getattr(self, "_" + data.layout)(data)
            self._drop_empty()
            self._number(layout)
            if data.notes:
                self.slide.notes_slide.notes_text_frame.text = data.notes
        if self.watermark:
            self._mark()
        self.prs.core_properties.title = self.deck.slides[0].title
        self.prs.core_properties.author = self.deck.author
        self.prs.core_properties.language = LOCALE[self.deck.language]
        out = io.BytesIO()
        self.prs.save(out)
        return out.getvalue()

    def _mark(self) -> None:
        """Small lettering in a free corner of the last slide; the theme says where and in which colour."""
        cfg = self.theme.config["watermark"]
        box = self.slide.shapes.add_textbox(Inches(cfg["x"]), Inches(cfg["y"]), Inches(1.6), Inches(0.28))
        box.name = "watermark"
        tf = box.text_frame
        tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
        r = tf.paragraphs[0].add_run()
        r.text = self.watermark
        r.font.size, r.font.name = Pt(11), "+mn-lt"
        r.font.color.theme_color = COLORS[cfg["color"]]

    def _pick(self, data):
        """A theme may design a second layout for long titles, e.g. title_long."""
        layout = self.layouts[data.layout]
        long = self.layouts.get(data.layout + "_long")
        if long:
            ph = next(p for p in layout.placeholders if p.name == "title")
            if not fits([data.title], Box.of(ph), self.theme):
                return long
        return layout

    # ── helpers ──────────────────────────────────────────────────────────
    def put(self, name: str, *paragraphs: str, box: Box | None = None, start: int = 1) -> None:
        paragraphs = [p for p in paragraphs if p]
        if not paragraphs:
            return
        box = box or Box.of(self.boxes[name])
        if not fits(paragraphs, box, self.theme):
            raise Overflow(self.n, name, needed(paragraphs, box, self.theme), box.height)
        tf = self.ph[name].text_frame
        gap = None
        if len(paragraphs) > 1 and name.startswith("items"):
            # Short lists breathe: spare height goes between the items, the font stays the same
            spare = (box.height - needed(paragraphs, box, self.theme)) / (len(paragraphs) - 1)
            gap = box.gap + min(spare * 0.6, box.size * 0.9)
        for i, text in enumerate(paragraphs):
            p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
            if gap:
                p.space_after = Pt(gap)
            r = p.add_run()
            r.text = text
            r._r.get_or_add_rPr().set("lang", LOCALE[self.deck.language])
            # Repeat the bullet on the slide: LibreOffice mixes up bullet colours of two lists on one layout
            pr = p._p.get_or_add_pPr()
            for bu in self.boxes[name]._element.txBody.iterfind(f"{A}lstStyle/{A}lvl1pPr/*"):
                if bu.tag in BULLET:
                    bu = copy.deepcopy(bu)
                    if start > 1 and bu.tag == A + "buAutoNum":
                        bu.set("startAt", str(start))
                    pr.append(bu)

    def _drop_empty(self) -> None:
        for p in list(self.slide.placeholders):
            if p.has_text_frame and not p.text_frame.text.strip():
                p._element.getparent().remove(p._element)

    def _number(self, layout) -> None:
        for sp in layout.placeholders:
            if sp.name == "slide_number":
                el = copy.deepcopy(sp._element)
                el.nvSpPr.cNvPr.set("id", str(max((int(x.shape_id) for x in self.slide.shapes), default=1) + 1))
                self.slide.shapes._spTree.append(el)

    def _spread(self, kind: str, count: int) -> None:
        """Repeating slots share the full width whatever their number."""
        cfg = self.theme.config["slots"][kind]
        gap = Inches(cfg["gap"])
        first, last = (self.boxes[f"{cfg['names'][0]}_{i}"] for i in (1, cfg["count"]))
        total = last.left + last.width - first.left
        self.slot_w = (total - gap * (count - 1)) // count
        for i in range(count):
            for name in cfg["names"]:
                src, dst = self.boxes[f"{name}_{i + 1}"], self.ph[f"{name}_{i + 1}"]
                dst.left, dst.top, dst.width, dst.height = first.left + i * (self.slot_w + gap), src.top, self.slot_w, src.height
                if name == cfg.get("pill", {}).get("name"):
                    self._pill(dst, cfg["pill"], i)

    def _pill(self, ph, cfg, i) -> None:
        # Shape and fill sit on the slide: a filled placeholder left in the layout shows through in LibreOffice
        ph.fill.solid()
        ph.fill.fore_color.theme_color = COLORS[cfg["fills"][i % len(cfg["fills"])]]
        sp = ph._element.spPr
        geom = sp.makeelement(A + "prstGeom", {"prst": cfg["preset"]})
        av = geom.makeelement(A + "avLst", {})
        for n, v in enumerate(cfg["adjust"], 1):
            av.append(av.makeelement(A + "gd", {"name": f"adj{n}" if len(cfg["adjust"]) > 1 else "adj", "fmla": f"val {int(v * 100000)}"}))
        geom.append(av)
        sp.find(A + "xfrm").addnext(geom)

    # ── layouts ──────────────────────────────────────────────────────────
    def _title(self, d):
        self.put("title", d.title)
        self.put("subtitle", d.subtitle or self.deck.subject)
        self.put("author", self.deck.author, self.deck.organization)

    def _agenda(self, d):
        self.put("title", d.title)
        half = (len(d.items) + 1) // 2
        self.put("items_left", *d.items[:half])
        self.put("items_right", *d.items[half:], start=half + 1)

    def _section(self, d):
        self.put("number", d.number)
        self.put("title", d.title)
        self.put("text", d.text)

    def _text(self, d):
        self.put("title", d.title)
        self.put("items", *d.items)

    _summary = _text

    def _two_column(self, d):
        self.put("title", d.title)
        for side, col in zip(("left", "right"), d.columns):
            self.put(f"heading_{side}", col.heading)
            self.put(f"items_{side}", *col.items)

    def _image_text(self, d):
        self.put("title", d.title)
        self.put("text", d.text)
        self.put("credit", d.credit)
        file = (self.media / d.image).resolve()
        if not file.is_relative_to(self.media.resolve()) or not file.is_file():
            raise FileNotFoundError(f"slide {self.n}: image not found: {d.image}")
        pic = self.ph["image"].insert_picture(str(file))
        pic.name = "image"
        pic._element.nvPicPr.cNvPr.set("descr", d.title)

    def _timeline(self, d):
        self.put("title", d.title)
        self._spread("timeline", len(d.steps))
        w = self.slot_w / 12700
        for i, s in enumerate(d.steps, 1):
            for name, text in (("when", s.when), ("text", s.text)):
                src = Box.of(self.boxes[f"{name}_{i}"])
                inset = self.boxes[f"{name}_{i}"].width / 12700 - src.width
                self.put(f"{name}_{i}", text, box=src.resized(w - inset))

    def _quote(self, d):
        self.put("text", d.text)
        self.put("author", d.author)
        self.put("source", d.source)

    def _table(self, d):
        self.put("title", d.title)
        self.put("source", d.source)
        self._grid("table", d.rows, [1] * len(d.rows[0]))

    def _comparison(self, d):
        self.put("title", d.title)
        rows = [["", d.left, d.right], *[[c.name, c.left, c.right] for c in d.criteria]]
        self._grid("comparison", rows, [0.62, 1, 1], first_col=True)

    def _grid(self, name, rows, weights, first_col=False):
        cfg = self.theme.config["table"]
        area = self.boxes[name]
        frame = self.ph[name].insert_table(len(rows), len(weights))
        frame.name = name
        table = frame.table
        table.first_row, table.horz_banding = True, False
        pad = Inches(0.16)
        total = sum(weights)
        widths = [int(area.width * w / total) for w in weights]
        for col, w in zip(table.columns, widths):
            col.width = Emu(w)
        have = area.height / 12700
        for size in cfg["sizes"]:  # the theme designs a roomy and a compact table; nothing in between
            heights = []
            for i, row in enumerate(rows):
                tall = 0.0
                for j, text in enumerate(row):
                    head = i == 0 or (first_col and j == 0)
                    box = Box((widths[j] - pad * 2) / 12700, 1e6, size, "major" if head else "minor", head, 0, 1)
                    tall = max(tall, needed([text], box, self.theme) if text else 0)
                heights.append(tall + 16)
            if sum(heights) <= have:
                break
        else:
            raise Overflow(self.n, name, sum(heights), have)
        extra = min((have - sum(heights)) / len(rows), 30)
        for i, row in enumerate(rows):
            table.rows[i].height = Pt(heights[i] + extra)
            for j, text in enumerate(row):
                cell = table.cell(i, j)
                cell.margin_left = cell.margin_right = pad
                cell.margin_top = cell.margin_bottom = Pt(5)
                cell.vertical_anchor = MSO_ANCHOR.MIDDLE
                fill = cfg["header_fill"] if i == 0 else cfg["band"][i % 2]
                if cfg.get("rule"):
                    self._border(cell, cfg["rule"], 2 if i == 0 else 0.75)
                if fill:
                    cell.fill.solid()
                    cell.fill.fore_color.theme_color = COLORS[fill]
                else:
                    cell.fill.background()
                head = i == 0 or (first_col and j == 0)
                r = cell.text_frame.paragraphs[0].add_run()
                r.text = text
                r.font.size, r.font.bold = Pt(size), head and self.theme.fonts["major"].get("bold", True)
                r.font.name = "+mj-lt" if head else "+mn-lt"
                r.font.color.theme_color = COLORS[cfg["header_text"] if i == 0 else cfg["accent"] if head else cfg["text"]]

    @staticmethod
    def _border(cell, color, width) -> None:
        pr = cell._tc.get_or_add_tcPr()
        for side in ("lnL", "lnR", "lnT", "lnB"):
            ln = pr.makeelement(A + side, {"w": str(int(width * 12700))})
            if side == "lnB":
                fill = ln.makeelement(A + "solidFill", {})
                fill.append(fill.makeelement(A + "schemeClr", {"val": color}))
                ln.append(fill)
            else:
                ln.append(ln.makeelement(A + "noFill", {}))
            pr.append(ln)

    def _chart(self, d):
        self.put("title", d.title)
        self.put("source", d.source)
        cfg = self.theme.config["chart"]
        data = CategoryChartData()
        data.categories = [p.label for p in d.points]
        data.add_series(d.unit or d.title, [p.value for p in d.points])
        sideways = d.kind == "bar" and cfg.get("bar") == "horizontal"
        kind = {"bar": XL_CHART_TYPE.BAR_CLUSTERED if sideways else XL_CHART_TYPE.COLUMN_CLUSTERED, "line": XL_CHART_TYPE.LINE_MARKERS, "pie": XL_CHART_TYPE.PIE}[d.kind]
        frame = self.ph["chart"].insert_chart(kind, data)
        frame.name = "chart"
        chart = frame.chart
        chart.font.size, chart.font.color.theme_color = Pt(16), COLORS[cfg["text"]]
        chart.font.name = "+mn-lt"
        chart.has_title = bool(d.unit) and d.kind != "pie"
        if chart.has_title:
            run = chart.chart_title.text_frame.paragraphs[0]
            run.alignment = PP_ALIGN.LEFT
            r = run.add_run()
            r.text, r.font.size, r.font.bold = d.unit, Pt(14), False
        plot = chart.plots[0]
        plot.has_data_labels = True
        labels = plot.data_labels
        labels.font.size, labels.font.bold = Pt(16), True
        labels.number_format, labels.number_format_is_linked = "General", False
        series = plot.series[0]
        if d.kind == "pie":
            chart.has_legend = True
            chart.legend.position, chart.legend.include_in_layout = XL_LEGEND_POSITION.RIGHT, False
            chart.legend.font.size = Pt(18)
            labels.position = XL_LABEL_POSITION.OUTSIDE_END
            for i in range(len(d.points)):
                f = series.points[i].format.fill
                f.solid()
                f.fore_color.theme_color = COLORS[cfg["series"][i]]
            return
        chart.has_legend = False
        chart.value_axis.visible = False
        chart.value_axis.has_major_gridlines = False
        chart.category_axis.format.line.color.theme_color = COLORS[cfg["grid"]]
        chart.category_axis.tick_labels.font.size = Pt(16)
        if d.kind == "bar":
            plot.gap_width = cfg.get("gap", 55)
            chart.category_axis.reverse_order = sideways
            labels.position = XL_LABEL_POSITION.OUTSIDE_END
            series.format.fill.solid()
            series.format.fill.fore_color.theme_color = COLORS[cfg["series"][0]]
        else:
            labels.position = XL_LABEL_POSITION.ABOVE
            series.smooth = False
            series.format.line.color.theme_color = COLORS[cfg["series"][0]]
            series.format.line.width = Pt(4)
            series.marker.style, series.marker.size = XL_MARKER_STYLE.CIRCLE, 12
            series.marker.format.fill.solid()
            series.marker.format.fill.fore_color.theme_color = COLORS[cfg["series"][1]]
            series.marker.format.line.fill.background()
