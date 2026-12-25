"""Looks at the finished files, independently of the code that measured the text."""

import io

import pypdfium2 as pdfium
from pptx import Presentation

SLACK = 5.0  # points: accents and italics may lean slightly out of the box


def inspect(pptx: bytes, pdf: bytes) -> list[str]:
    prs, doc = Presentation(io.BytesIO(pptx)), pdfium.PdfDocument(pdf)
    problems = []
    if len(doc) != len(prs.slides):
        return [f"PPTX da {len(prs.slides)} slayd, PDF da {len(doc)} bet"]
    for n, (slide, page) in enumerate(zip(prs.slides, doc), 1):
        boxes = []
        for s in [*slide.shapes, *(x for x in slide.slide_layout.shapes if not x.is_placeholder)]:
            if s.is_placeholder and s.has_text_frame and not s.text_frame.text.strip() and s.name != "slide_number":
                problems.append(f"slayd {n}: bo'sh joy: {s.name}")
            boxes.append([v / 12700 for v in (s.left, s.top, s.left + s.width, s.top + s.height)])
        height, text, out = page.get_height(), page.get_textpage(), ""
        for i in range(text.count_chars()):
            ch = text.get_text_range(i, 1)
            if not ch.strip():
                continue
            left, bottom, right, top = text.get_charbox(i)
            x, y = (left + right) / 2, height - (top + bottom) / 2
            if not any(a - SLACK <= x <= c + SLACK and b - SLACK <= y <= d + SLACK for a, b, c, d in boxes):
                out += ch
        if out:
            problems.append(f"slayd {n}: matn joyidan chiqqan: {out[:40]}")
    return problems
