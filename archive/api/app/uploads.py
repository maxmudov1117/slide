import io
import zipfile

from docx import Document
from pypdf import PdfReader

MAX_BYTES = 10 * 1024 * 1024
MAX_CHARS = 150_000


class UploadError(Exception):
    def __init__(self, code: str):
        self.code = code
        super().__init__(code)


def receipt_type(data: bytes) -> str:
    """File type from the content itself, never from the name."""
    if data.startswith(b"\xff\xd8\xff"):
        return "jpg"
    if data.startswith(b"\x89PNG\r\n\x1a\n"):
        return "png"
    if data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        return "webp"
    if data.startswith(b"%PDF-"):
        return "pdf"
    raise UploadError("bad_file")


def extract_text(data: bytes) -> str:
    try:
        if data.startswith(b"%PDF-"):
            reader = PdfReader(io.BytesIO(data))
            if len(reader.pages) > 200:
                raise UploadError("too_long")
            text = "\n".join(p.extract_text() or "" for p in reader.pages)
        elif data.startswith(b"PK"):
            with zipfile.ZipFile(io.BytesIO(data)) as z:
                if sum(i.file_size for i in z.infolist()) > 100 * 1024 * 1024:
                    raise UploadError("too_long")
            doc = Document(io.BytesIO(data))
            text = "\n".join(p.text for p in doc.paragraphs)
            for t in doc.tables:
                text += "\n" + "\n".join(" | ".join(c.text for c in r.cells) for r in t.rows)
        else:
            raise UploadError("bad_file")
    except UploadError:
        raise
    except Exception as e:  # parsers raise many types on broken files
        raise UploadError("bad_file") from e
    text = "\n".join(line.strip() for line in text.splitlines() if line.strip()).replace("\x00", "")
    if len(text) < 500:
        raise UploadError("no_text")
    if len(text) > MAX_CHARS:
        raise UploadError("too_long")
    return text
