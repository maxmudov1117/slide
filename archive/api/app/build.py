"""Turns slide data into an editable PPTX, a PDF and a DOCX for the defense kit."""

import io
import math
import shutil
import subprocess
import tempfile
from pathlib import Path

from docx import Document
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, MSO_AUTO_SIZE, PP_ALIGN
from pptx.util import Inches, Pt

from .themes import BY_ID

W, H, M = 13.333, 7.5, 0.85
CONTENT_TOP, CONTENT_H = 2.0, 4.75


def fit(texts: list[str], width: float, height: float, big: int, small: int = 12, gap: float = 0.55) -> int:
    """Largest font size (pt) at which the paragraphs fit the box, estimated conservatively."""
    for size in range(big, small, -1):
        per_line = max(1, int(width * 72 / (size * 0.56)))
        lines = sum(max(1, math.ceil(len(t) / per_line)) for t in texts)
        if (lines * 1.22 + len(texts) * gap) * size / 72 <= height:
            return size
    return small


class _Builder:
    def __init__(self, theme_id: str):
        self.t = BY_ID[theme_id]
        self.prs = Presentation()
        self.prs.slide_width, self.prs.slide_height = Inches(W), Inches(H)
        self.n = 0

    def c(self, name: str) -> RGBColor:
        return RGBColor.from_string(self.t[name])

    def rect(self, x, y, w, h, color, shape=MSO_SHAPE.RECTANGLE, line=None):
        s = self.s.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
        s.shadow.inherit = False
        if color:
            s.fill.solid()
            s.fill.fore_color.rgb = self.c(color)
        else:
            s.fill.background()
        if line:
            s.line.color.rgb = self.c(line)
            s.line.width = Pt(1.5)
        else:
            s.line.fill.background()
        if shape == MSO_SHAPE.ROUNDED_RECTANGLE:
            s.adjustments[0] = min(0.14 / min(w, h), 0.5)
        return s

    def write(self, frame, texts, size, color="text", bold=False, gap=0.55, anchor=MSO_ANCHOR.TOP):
        frame.word_wrap = True
        frame.auto_size = MSO_AUTO_SIZE.NONE
        frame.vertical_anchor = anchor
        for side in ("margin_left", "margin_right", "margin_top", "margin_bottom"):
            setattr(frame, side, 0)
        for i, text in enumerate(texts):
            p = frame.paragraphs[0] if i == 0 else frame.add_paragraph()
            p.space_after = Pt(size * gap)
            r = p.add_run()
            r.text = text
            r.font.size, r.font.bold, r.font.name = Pt(size), bold, self.t["font"]
            r.font.color.rgb = self.c(color)

    def text(self, x, y, w, h, texts, size, **kw):
        box = self.s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
        self.write(box.text_frame, texts, size, **kw)

    def slide(self, title: str, cover: bool = False):
        self.n += 1
        self.s = self.prs.slides.add_slide(self.prs.slide_layouts[5])  # "Title Only": keeps a real title
        self.s.background.fill.solid()
        self.s.background.fill.fore_color.rgb = self.c("bg")
        deco = self.t["deco"]
        if deco == "bar":
            self.rect(0, 0, 0.28, H, "accent")
        elif deco == "line":
            self.rect(M, 0.55, 0.9, 0.07, "accent")
        elif deco == "frame":
            self.rect(0.3, 0.3, W - 0.6, H - 0.6, None, line="accent")
        elif deco == "corner":
            self.rect(W - 1.5, 0, 1.5, 0.32, "accent")
        box = self.s.shapes.title
        x, y, w, h = (M, 1.9, W - 2 * M, 2.3) if cover else (M, 0.8, W - 2 * M, 1.0)
        box.left, box.top, box.width, box.height = Inches(x), Inches(y), Inches(w), Inches(h)
        self.write(box.text_frame, [title], fit([title], w, h, 48 if cover else 32, 18, 0), bold=True, gap=0,
                   anchor=MSO_ANCHOR.BOTTOM if cover else MSO_ANCHOR.MIDDLE)
        box.text_frame.paragraphs[0].alignment = PP_ALIGN.LEFT
        if not cover:
            self.text(W - 1.5, H - 0.72, 0.65, 0.3, [str(self.n)], 12, color="muted")

    def bullets(self, items, x=M, y=CONTENT_TOP, w=W - 2 * M, h=CONTENT_H, big=24):
        size = fit(items, w - 0.4, h, big)
        per_line = max(1, int((w - 0.4) * 72 / (size * 0.56)))
        for it in items:
            lines = max(1, math.ceil(len(it) / per_line))
            height = lines * 1.22 * size / 72
            self.rect(x, y + size * 0.38 / 72, 0.13, 0.13, "accent", MSO_SHAPE.OVAL)
            self.text(x + 0.4, y, w - 0.4, height, [it], size, gap=0)
            y += height + 0.55 * size / 72

    def agenda(self, items):
        items = items[:8]
        row = min(0.95, CONTENT_H / max(1, len(items)))
        for i, it in enumerate(items):
            y = CONTENT_TOP + i * row
            self.text(M, y, 0.8, row, [f"{i + 1:02}"], 22, color="accent", bold=True, anchor=MSO_ANCHOR.MIDDLE)
            self.text(M + 1, y, W - 2 * M - 1, row, [it], fit([it], W - 2 * M - 1, row, 22, 12, 0), anchor=MSO_ANCHOR.MIDDLE)

    def columns(self, cols):
        cols = cols[:2]
        w = (W - 2 * M - 0.4) / 2
        size = min((fit(c["items"], w - 1.1, CONTENT_H - 1.3, 20) for c in cols if c["items"]), default=16)
        for i, c in enumerate(cols):
            x = M + i * (w + 0.4)
            self.rect(x, CONTENT_TOP, w, CONTENT_H, "soft", MSO_SHAPE.ROUNDED_RECTANGLE)
            self.text(x + 0.35, CONTENT_TOP + 0.3, w - 0.7, 0.6, [c["heading"]],
                      fit([c["heading"]], w - 0.7, 0.6, 22, 12, 0), color="accent", bold=True)
            self.bullets(c["items"], x + 0.35, CONTENT_TOP + 1.05, w - 0.7, CONTENT_H - 1.3, size)

    def steps(self, items):
        items = items[:5]
        n = max(1, len(items))
        w = (W - 2 * M - 0.25 * (n - 1)) / n
        parts = [(a.strip(), b.strip()) for a, _, b in (i.partition(":") for i in items)]
        hs = min((fit([a], w - 0.5, 0.9, 20, 11, 0) for a, _ in parts), default=16)
        bs = min((fit([b], w - 0.5, 2.0, 18, 11, 0) for _, b in parts if b), default=14)
        for i, (a, b) in enumerate(parts):
            x = M + i * (w + 0.25)
            self.rect(x, CONTENT_TOP, w, 4.3, "soft", MSO_SHAPE.ROUNDED_RECTANGLE)
            self.text(x + 0.25, CONTENT_TOP + 0.25, w - 0.5, 0.6, [str(i + 1)], 28, color="accent", bold=True)
            self.text(x + 0.25, CONTENT_TOP + 0.95, w - 0.5, 0.9, [a], hs, bold=True)
            if b:
                self.text(x + 0.25, CONTENT_TOP + 1.95, w - 0.5, 2.1, [b], bs)

    def table(self, rows):
        rows = [r[:4] for r in rows[:7]]
        cols = max(len(r) for r in rows)
        rows = [r + [""] * (cols - len(r)) for r in rows]
        cw, rh = (W - 2 * M) / cols, min(0.85, CONTENT_H / len(rows))
        size = min(fit([c], cw - 0.3, rh - 0.1, 18, 10, 0) for r in rows for c in r)
        tb = self.s.shapes.add_table(len(rows), cols, Inches(M), Inches(CONTENT_TOP), Inches(W - 2 * M),
                                     Inches(rh * len(rows))).table
        for i, r in enumerate(rows):
            for j, val in enumerate(r):
                cell = tb.cell(i, j)
                cell.fill.solid()
                cell.fill.fore_color.rgb = self.c("accent" if i == 0 else "soft" if i % 2 else "bg")
                self.write(cell.text_frame, [val], size, color="bg" if i == 0 else "text", bold=i == 0, gap=0)
                cell.margin_left = cell.margin_right = Inches(0.15)
                cell.vertical_anchor = MSO_ANCHOR.MIDDLE


def build_pptx(slides: list[dict], theme: str, profile: dict, watermark: bool, notes: dict[int, str] | None = None) -> bytes:
    b = _Builder(theme)
    for i, s in enumerate(slides):
        cover = s["layout"] == "title"
        b.slide(s["title"], cover)
        if cover:
            if s["bullets"]:
                b.text(M, 4.35, W - 2 * M, 0.6, [s["bullets"][0]], fit([s["bullets"][0]], W - 2 * M, 0.6, 20, 12, 0), color="muted")
            who = [profile.get("full_name"), profile.get("group"), profile.get("teacher")]
            org = [profile.get("university"), profile.get("faculty"), profile.get("city")]
            lines = [" · ".join(x for x in part if x) for part in (org, who)]
            lines = [x for x in lines if x]
            if lines:
                b.text(M, 5.75, W - 2 * M, 0.95, lines, fit(lines, W - 2 * M, 0.95, 16, 10, 0.3), color="muted", gap=0.3)
        elif s["layout"] == "agenda" and s["bullets"]:
            b.agenda(s["bullets"])
        elif s["layout"] == "two_columns" and s["columns"]:
            b.columns(s["columns"])
        elif s["layout"] == "table" and s["table"] and any(s["table"]):
            b.table(s["table"])
        elif s["layout"] == "steps" and s["bullets"]:
            b.steps(s["bullets"])
        elif s["bullets"]:
            b.bullets(s["bullets"], big=18 if s["layout"] == "references" else 24)
        if notes and notes.get(i + 1):
            b.s.notes_slide.notes_text_frame.text = notes[i + 1]
    if watermark:
        b.text(M, H - 0.72, 5, 0.3, ["Yopdim"], 12, color="muted")
    out = io.BytesIO()
    b.prs.save(out)
    return out.getvalue()


def soffice() -> str | None:
    mac = "/Applications/LibreOffice.app/Contents/MacOS/soffice"
    return shutil.which("soffice") or (mac if Path(mac).exists() else None)


def to_pdf(pptx: bytes) -> bytes:
    exe = soffice()
    if not exe:
        raise RuntimeError("pdf_unavailable")
    with tempfile.TemporaryDirectory() as d:
        src = Path(d) / "deck.pptx"
        src.write_bytes(pptx)
        subprocess.run([exe, f"-env:UserInstallation=file://{d}/profile", "--headless", "--convert-to", "pdf",
                        "--outdir", d, str(src)], check=True, capture_output=True, timeout=90)
        return (Path(d) / "deck.pdf").read_bytes()


DOCX_TITLES = {"uz": ("Himoya nutqi", "Ehtimoliy savollar va javoblar", "slayd"),
               "ru": ("Речь для защиты", "Возможные вопросы и ответы", "слайд"),
               "en": ("Defense speech", "Likely questions and answers", "slide")}


def build_docx(topic: str, lang: str, speech: list[dict], qa: list[dict]) -> bytes:
    t = DOCX_TITLES[lang]
    d = Document()
    d.add_heading(topic, 0)
    d.add_heading(t[0], 1)
    for part in speech:
        d.add_heading(f"{part['slide']}-{t[2]}" if lang == "uz" else f"{t[2].capitalize()} {part['slide']}", 2)
        d.add_paragraph(part["text"])
    d.add_heading(t[1], 1)
    for i, x in enumerate(qa, 1):
        d.add_paragraph().add_run(f"{i}. {x['question']}").bold = True
        d.add_paragraph(x["answer"])
    out = io.BytesIO()
    d.save(out)
    return out.getvalue()
