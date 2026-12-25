"""One deck by the real AI, with its cost: python -m tools.real_deck theme subject topic [slides] [language]. Costs a few cents."""

import json
import os
import sys
import time
from pathlib import Path

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")

if __name__ == "__main__":
    import django

    django.setup()
    from django.conf import settings
    from PIL import Image

    from apps.decks.ai import Brief, get_provider, make_outline, make_slides, shortener
    from apps.decks.ai.base import Outline, balance_layouts
    from apps.decks.renderer.convert import to_png
    from apps.decks.services import render_deck

    theme, subject, topic = sys.argv[1:4]
    b = Brief(subject, topic, int((sys.argv[4:5] or ["10"])[0]), (sys.argv[5:6] or ["uz-Latn"])[0])
    used, ai, out, start = [], get_provider(), Path("out"), time.time()
    plan = make_outline(ai, b, used.append)
    planned = time.time() - start
    items = [{k: x.model_dump()[k] for k in ("title", "body", "layout")} for x in plan.items]
    deck = make_slides(ai, b, Outline.model_validate({"items": balance_layouts(items)}), used.append)
    r = render_deck(theme, deck, Path("/nonexistent"), shorten=shortener(ai, b, used.append), watermark="Yopdim")
    out.mkdir(exist_ok=True)
    (out / f"ai-{theme}.pptx").write_bytes(r.pptx)
    pages = to_png(r.pdf, out / f"ai-{theme}", 640)
    sheet = Image.new("RGB", (650 * 3, 370 * -(-len(pages) // 3)), "#777")
    for i, p in enumerate(pages):
        sheet.paste(Image.open(p).convert("RGB"), (650 * (i % 3), 370 * (i // 3)))
    sheet.save(out / f"ai-{theme}.png")
    cost = 0
    for u in used:
        a, c = settings.AI_PRICES[u.model]
        cost += (u.input_tokens * a + u.output_tokens * c) / 1e6
        print(u.model, u.input_tokens, u.output_tokens)
    print(f"${cost:.4f}, reja {planned:.0f} s, jami {time.time() - start:.0f} s", r.warnings, r.problems)
    (out / f"ai-{theme}.json").write_text(json.dumps(r.deck.model_dump(), ensure_ascii=False, indent=1))
