"""Builds the file twice: the first pass shows on which page every heading falls, the next one prints those numbers."""

import io
import re
from dataclasses import dataclass, replace

import pypdfium2 as pdfium
from docx import Document

from apps.decks.renderer.convert import to_pdf

from .docx import Builder, Work


@dataclass
class Result:
    docx: bytes
    pdf: bytes
    pages: int


def squeeze(text: str) -> str:
    return re.sub(r"[\W_]+", "", text).lower()


def page_texts(pdf: bytes) -> list[str]:
    return [squeeze(p.get_textpage().get_text_range()) for p in pdfium.PdfDocument(pdf)]


def heading_pages(pdf: bytes, headings: list[tuple[str, int]], first: int = 2) -> dict[int, int]:
    """Search in order, after the title page and the contents (whose dotted lines would match too)."""
    texts, at, found = page_texts(pdf), first, {}
    intro = squeeze(headings[0][0])
    at = next((i for i in range(first, len(texts)) if texts[i].startswith(intro) or intro in texts[i][:80]), first)
    for n, (text, _) in enumerate(headings):
        want = squeeze(text)
        page = next((i for i in range(at, len(texts)) if want in texts[i]), None)
        if page is not None:
            found[n], at = page + 1, page
    return found


def render(work: Work) -> Result:
    w = replace(work, pages={}, total=0)
    for _ in range(4):
        b = Builder(w)
        data = b.build()
        pdf = to_pdf(data, suffix="docx")
        pages, total = heading_pages(pdf, b.headings), len(pdfium.PdfDocument(pdf))
        if pages == w.pages and total == w.total:
            break
        w = replace(w, pages=pages, total=total)
    return Result(data, pdf, total)


def inspect(docx: bytes, pdf: bytes) -> list[str]:
    """What must be true before a student gets the file."""
    problems, doc = [], Document(io.BytesIO(docx))
    heads = [(p.text, int(p.style.name[-1])) for p in doc.paragraphs if p.style.name in ("Heading 1", "Heading 2")]
    found, texts = heading_pages(pdf, heads), page_texts(pdf)
    problems += [f"sarlavha topilmadi: {heads[i][0][:40]}" for i in range(len(heads)) if i not in found]
    toc = [p.text for p in doc.paragraphs if "\t" in p.text and p.text.rsplit("\t", 1)[1].isdigit()]
    if len(toc) != len(heads):
        problems.append(f"mundarijada {len(toc)} band, matnda {len(heads)}")
    problems += [f"mundarija beti noto‘g‘ri: {t[:40]}" for i, t in enumerate(toc) if found.get(i) != int(t.rsplit("\t", 1)[1])]
    problems += [f"{i + 1}-bet bo‘sh" for i, t in enumerate(texts) if len(t) < 5]
    if squeeze(texts[1]) and squeeze(heads[0][0]) not in texts[1]:
        problems.append("mundarija ikkinchi betda emas")
    if len(texts) < 5:
        problems.append("fayl juda qisqa")
    return problems
