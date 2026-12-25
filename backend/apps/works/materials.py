"""Text from what the student uploads: a department guide, company data, textbook pages. Only the text is kept."""

import io
import re
import zipfile

import pypdfium2 as pdfium
from docx import Document

MAX_BYTES = 10 * 1024 * 1024
MAX_UNPACKED = 80 * 1024 * 1024
MAX_PAGES = 80
KEEP = 20_000  # characters of one file
SEND = 12_000  # characters of all files that go into one AI call


class Unreadable(Exception):
    pass


def kind(data: bytes) -> str | None:
    """By content, not by name."""
    if data[:5] == b"%PDF-":
        return "pdf"
    if data[:4] == b"PK\x03\x04":
        try:
            with zipfile.ZipFile(io.BytesIO(data)) as z:
                return "docx" if "word/document.xml" in z.namelist() and sum(i.file_size for i in z.infolist()) <= MAX_UNPACKED else None
        except zipfile.BadZipFile:
            return None
    return None


def extract(data: bytes) -> str:
    what = kind(data)
    try:
        if what == "docx":
            doc = Document(io.BytesIO(data))
            text = "\n".join([p.text for p in doc.paragraphs] + [" | ".join(c.text for c in r.cells) for t in doc.tables for r in t.rows])
        elif what == "pdf":
            pdf = pdfium.PdfDocument(data)
            text = "\n".join(pdf[i].get_textpage().get_text_range() for i in range(min(len(pdf), MAX_PAGES)))
        else:
            raise Unreadable("type")
    except Unreadable:
        raise
    except Exception as e:  # a broken or protected file of a stranger
        raise Unreadable(type(e).__name__) from e
    text = re.sub(r"[ \t]+", " ", re.sub(r"[^\S\n]*\n\s*\n+", "\n", text.replace("\x00", ""))).strip()
    if len(text) < 40:
        raise Unreadable("no text")  # usually a scan
    return text[:KEEP]


def together(texts: list[str]) -> str:
    """A fair share of every file."""
    return "\n\n".join(t[: SEND // len(texts)] for t in texts) if texts else ""
