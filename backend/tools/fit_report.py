"""Every box that is too small for the longest allowed text, in one run (the test stops at the first): python -m tools.fit_report"""

import os
from pathlib import Path

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")

if __name__ == "__main__":
    import django

    django.setup()
    from apps.decks.renderer import theme as mod
    from apps.decks.renderer.pptx import Overflow, PptxRenderer
    from apps.decks.renderer.theme import Theme
    from apps.decks.schema import Deck
    from tests.fixtures.make_limits import WORDS, deck

    real, found = mod.load_font, {}
    for p in sorted(Path("themes").glob("*/theme.json")):
        theme = Theme.load(p.parent.name)
        major = theme.fonts["major"]
        arial = "LiberationSans-Bold.ttf" if major.get("bold", True) else "LiberationSans-Regular.ttf"
        for lang in WORDS:
            for fake in (False, True):
                mod.load_font = (lambda f, files=tuple(major["files"].values()), a=arial: real(a if f in files else f)) if fake else real
                full = Deck.model_validate(deck(lang))
                for n in range(len(full.slides)):  # the cover goes along: the file takes its name from it
                    part = full.model_copy(update={"slides": [full.slides[0], full.slides[n]]})
                    try:
                        PptxRenderer(theme, part, Path("tests/fixtures")).render()
                    except Overflow as e:
                        key = (theme.path.name, full.slides[n if e.slide == 2 else 0].layout, e.field)
                        found[key] = max(found.get(key, 0), e.need / e.have)
    for k, v in sorted(found.items()):
        print(*k, f"{v:.2f}")
