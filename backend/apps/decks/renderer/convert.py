import logging
import subprocess
import tempfile
from pathlib import Path

import pypdfium2 as pdfium

log = logging.getLogger(__name__)


class ConvertError(Exception):
    pass


def to_pdf(pptx: bytes, timeout: int = 90, attempts: int = 2, suffix: str = "pptx") -> bytes:
    """LibreOffice very occasionally dies at start-up; a second run with a clean profile succeeds."""
    reason = ""
    for n in range(attempts):
        with tempfile.TemporaryDirectory() as d:
            src, out = Path(d) / f"deck.{suffix}", Path(d) / "deck.pdf"
            src.write_bytes(pptx)
            try:
                r = subprocess.run(["soffice", f"-env:UserInstallation=file://{d}/profile", "--headless", "--convert-to", "pdf",
                                    "--outdir", d, str(src)], capture_output=True, text=True, timeout=timeout)
                if r.returncode == 0 and out.exists():
                    return out.read_bytes()
                reason = f"exit {r.returncode}: {r.stderr.strip()[-300:]}"
            except subprocess.TimeoutExpired:
                reason = f"timeout after {timeout}s"
        log.warning("pdf conversion failed, attempt %s: %s", n + 1, reason)
    raise ConvertError(reason)


def to_png(pdf: bytes, folder: Path, width: int = 1280) -> list[Path]:
    folder.mkdir(parents=True, exist_ok=True)
    doc, out = pdfium.PdfDocument(pdf), []
    for i, page in enumerate(doc, 1):
        file = folder / f"{i:02}.png"
        page.render(scale=width / page.get_width()).to_pil().save(file)
        out.append(file)
    return out
