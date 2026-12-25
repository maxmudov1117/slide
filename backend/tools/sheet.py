"""Contact sheet of themes for review: python -m tools.sheet out.png code ... (4 pages of the sample deck each)"""

import json
import os
import sys
import tempfile
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")


def one(job):
    import django

    django.setup()
    from apps.decks.renderer.convert import to_png
    from apps.decks.schema import Deck
    from apps.decks.services import render_deck

    code, folder = job
    r = render_deck(code, Deck.model_validate(json.loads(Path("tests/fixtures/fotosintez.json").read_text())), Path("tests/fixtures"), watermark="Yopdim")
    return code, [str(p) for p in to_png(r.pdf, Path(folder) / code, 480)], r.problems


if __name__ == "__main__":
    from PIL import Image

    out, codes = sys.argv[1], sys.argv[2:]
    pages = [int(x) for x in os.environ.get("PAGES", "1,4,6,12").split(",")]
    with tempfile.TemporaryDirectory() as tmp, ProcessPoolExecutor(5) as pool:
        rows = list(pool.map(one, [(c, tmp) for c in codes]))
        sheet = Image.new("RGB", (490 * len(pages), 280 * len(rows)), "#777")
        for y, (code, files, problems) in enumerate(rows):
            if problems:
                print(code, problems)
            for x, n in enumerate(pages):
                sheet.paste(Image.open(files[n - 1]).convert("RGB"), (490 * x, 280 * y))
        sheet.save(out)
