"""Pictures of the themes for the Mini App, taken from real rendered decks: python -m tools.previews out_dir [code ...]"""

import json
import os
import sys
import tempfile
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
TOPIC = {
    "tabiat_02": "Ekologiya", "tabiat_03": "Kimyo", "tabiat_04": "", "tabiat_05": "Tibbiyot", "akademik_02": "Huquq", "akademik_03": "Pedagogika", "akademik_04": "Matematika", "akademik_05": "Bank ishi",
    "minimal_02": "Psixologiya", "minimal_03": "Menejment", "minimal_04": "Psixologiya", "minimal_05": "Marketing", "tech_02": "Dasturlash", "tech_03": "Kimyo", "tech_04": "Fizika", "tech_05": "Matematika",
    "tarixiy_02": "Tarix", "tarixiy_03": "Tarix", "tarixiy_04": "Tarix", "tarixiy_05": "Tarix", "ijodiy_02": "Marketing", "ijodiy_03": "Menejment", "ijodiy_04": "Pedagogika", "ijodiy_05": "Marketing",
    "tabiat_06": "Ekologiya", "akademik_06": "Huquq", "minimal_06": "Psixologiya", "tech_06": "Bank ishi", "tarixiy_06": "Tarix", "ijodiy_06": "Pedagogika",
    "tabiat_07": "Ekologiya", "akademik_07": "Bank ishi", "minimal_07": "Psixologiya", "tech_07": "Fizika", "tarixiy_07": "Tarix", "ijodiy_07": "Pedagogika"}
SHOTS = {"title": ["title"], "columns": ["two_column", "comparison"], "data": ["chart", "table"], "summary": ["summary"]}


def one(job):
    import django

    django.setup()
    from PIL import Image

    from apps.decks.renderer.convert import to_png
    from apps.decks.schema import Deck
    from apps.decks.services import render_deck
    from tests.fixtures.topics import load

    code, out = job
    data = next((t for t in load() if t["subject"] == TOPIC[code]), None) or json.loads(Path("tests/fixtures/fotosintez.json").read_text())
    r = render_deck(code, Deck.model_validate(data), Path("tests/fixtures"))
    kinds, folder = [s.layout for s in r.deck.slides], Path(out) / code
    folder.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        pages = to_png(r.pdf, Path(tmp), 960)
        for shot, wanted in SHOTS.items():
            image = Image.open(pages[next(kinds.index(k) for k in wanted if k in kinds)]).convert("RGB")
            image.resize((960, 540)).save(folder / f"{shot}.webp", quality=82, method=6)
            image.resize((320, 180), Image.LANCZOS).save(folder / f"{shot}-s.webp", quality=80, method=6)
    return code, r.problems


if __name__ == "__main__":
    with ProcessPoolExecutor(5) as pool:
        for code, problems in pool.map(one, [(c, sys.argv[1]) for c in sys.argv[2:] or TOPIC]):
            print(code, problems or "ok")
