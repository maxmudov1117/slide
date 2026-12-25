"""Stage 1 acceptance: 20 topics x every theme, rendered to PDF and checked. Run: python -m tools.acceptance [pages dir or ""] [theme ...]"""

import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")


def one(job):
    import django

    django.setup()
    from apps.decks.renderer.convert import to_png
    from apps.decks.schema import Deck
    from apps.decks.services import render_deck
    from tests.fixtures.topics import load

    n, code, pages = job
    r = render_deck(code, Deck.model_validate(load()[n]), Path("tests/fixtures"))
    if pages:
        to_png(r.pdf, Path(pages) / f"{code}-{n + 1:02}", 480)
    return code, n + 1, len(r.deck.slides), r.problems + r.warnings


if __name__ == "__main__":
    pages = sys.argv[1] if len(sys.argv) > 1 else ""
    codes = sys.argv[2:] or sorted(p.parent.name for p in Path("themes").glob("*/theme.json"))
    start, bad, slides = time.time(), 0, 0
    with ProcessPoolExecutor(4) as pool:
        for code, n, count, problems in pool.map(one, [(n, c, pages) for c in codes for n in range(20)]):
            slides += count
            if problems:
                bad += 1
                print(code, n, problems)
    print(f"{len(codes) * 20} ta taqdimot, {slides} slayd, muammoli: {bad}, {time.time() - start:.0f} s")
    sys.exit(bool(bad))
