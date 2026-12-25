import copy
import io
import json
import re
import subprocess
from pathlib import Path

import pytest
from pptx import Presentation
from pydantic import ValidationError

from apps.decks.renderer import theme as theme_mod
from apps.decks.renderer.checks import inspect
from apps.decks.renderer.convert import to_png
from apps.decks.renderer.pptx import Overflow, PptxRenderer
from apps.decks.renderer.theme import Theme, ThemeError
from apps.decks.schema import LAYOUTS, Deck, unsourced_numbers
from apps.decks.services import render_deck
from tests.fixtures.make_limits import WORDS
from tests.fixtures.make_limits import deck as limits
from tests.fixtures.topics import load as load_topics

FIX = Path(__file__).parent / "fixtures"
SAMPLE = json.loads((FIX / "fotosintez.json").read_text())
TOPICS = load_topics()
THEMES = [p.parent.name for p in (FIX.parent.parent / "themes").glob("*/theme.json")]
assert len(THEMES) == 42 and len(TOPICS) == 20


def deck(**changes):
    return Deck.model_validate({**copy.deepcopy(SAMPLE), **changes})


def with_slides(*slides):
    s = copy.deepcopy(SAMPLE["slides"])
    return deck(slides=[s[0], *slides, s[1], s[3], s[11]][: 4 + len(slides)])


# ── schema ───────────────────────────────────────────────────────────────

def test_sample_covers_every_layout():
    assert {s["layout"] for s in SAMPLE["slides"]} == set(LAYOUTS)


@pytest.mark.parametrize("bad", [
    {"layout": "text", "title": "A", "items": ["bitta"]},
    {"layout": "text", "title": "x" * 71, "items": ["a", "b"]},
    {"layout": "table", "title": "A", "rows": [["a", "b"], ["c"]]},
    {"layout": "table", "title": "A", "rows": [["a", "b", "c", "x" * 29]] * 2},
    {"layout": "chart", "title": "A", "kind": "bar", "points": [{"label": "a", "value": 1}, {"label": "b", "value": 2}]},
    {"layout": "quote", "text": "Matn", "author": "A"},
    {"layout": "text", "title": "A", "items": ["a", "b"], "color": "red"},
    {"layout": "noma'lum", "title": "A"},
])
def test_schema_refuses(bad):
    with pytest.raises(ValidationError):
        with_slides(bad)


def test_three_same_layouts_in_a_row_are_refused():
    t = {"layout": "text", "title": "A", "items": ["a", "b"]}
    with pytest.raises(ValidationError, match="repeat"):
        with_slides(t, t, t)


def test_numbers_without_source_are_reported():
    d = with_slides({"layout": "text", "title": "Bozor", "items": ["Ulushi 45 foiz", "O‘sish 12% [manba kerak]", "1991-yilda boshlangan"]})
    assert unsourced_numbers(d) == [(2, "Ulushi 45 foiz")]


# ── rendering ────────────────────────────────────────────────────────────

@pytest.mark.parametrize("code", THEMES)
@pytest.mark.parametrize("lang", WORDS)
def test_longest_allowed_text_fits(code, lang):
    render_deck(code, Deck.model_validate(limits(lang)), FIX, pdf=False)


@pytest.mark.parametrize("code", THEMES)
@pytest.mark.parametrize("lang", WORDS)
def test_titles_still_fit_when_theme_font_is_missing(code, lang, monkeypatch):
    """PowerPoint replaces an unknown font; Arial Bold stands in for that here."""
    real, major = theme_mod.load_font, Theme.load(code).fonts["major"]
    arial = "LiberationSans-Bold.ttf" if major.get("bold", True) else "LiberationSans-Regular.ttf"
    monkeypatch.setattr(theme_mod, "load_font", lambda f: real(arial if f in major["files"].values() else f))
    render_deck(code, Deck.model_validate(limits(lang)), FIX, pdf=False)


@pytest.mark.parametrize("code", THEMES)
def test_pptx_is_editable(code):
    prs = Presentation(io.BytesIO(render_deck(code, deck(), FIX, pdf=False).pptx))
    by = {s["layout"]: prs.slides[i] for i, s in enumerate(SAMPLE["slides"])}
    names = lambda s: {x.name: x for x in s.shapes}  # noqa: E731
    assert names(by["table"])["table"].table.cell(1, 1).text_frame.text == "Tilakoid membranasi"
    chart = names(by["chart"])["chart"].chart
    assert list(chart.plots[0].series[0].values) == [0, 35, 70, 92, 95]
    assert chart.part.chart_workbook.xlsx_part is not None  # "Edit data" works in PowerPoint
    pictures = [x for s in prs.slides for x in s.shapes if x.shape_type == 13 or x.name == "image"]
    assert len(pictures) == 1  # only the requested photo; text, tables and charts are never pictures
    assert by["text"].shapes.title.text_frame.text == "Fotosintez nima?"
    assert "xlorofill" in by["text"].notes_slide.notes_text_frame.text
    for s in prs.slides:
        ids = [x.shape_id for x in s.shapes]
        assert len(ids) == len(set(ids))
        for x in s.shapes:
            if x.has_text_frame:
                assert x.text_frame.text.strip() or x.name == "slide_number", f"empty placeholder {x.name}"


def test_text_never_leaves_its_letters_behind():
    d = with_slides({"layout": "text", "title": "Oʻzbek G‘oya Ў Қ Ғ Ҳ", "items": ["CO₂ va ma’no", "Ҳужжат, ғоя, қоида, ўқиш", "Ёж, щука, объём"]})
    slide = Presentation(io.BytesIO(render_deck("tabiat_01", d, FIX, pdf=False).pptx)).slides[1]
    text = " ".join(x.text_frame.text for x in slide.shapes if x.has_text_frame)
    for part in ("Oʻzbek G‘oya Ў Қ Ғ Ҳ", "CO₂", "Ҳужжат, ғоя, қоида, ўқиш", "объём"):
        assert part in text


# ── text that does not fit ───────────────────────────────────────────────

LONG = {"layout": "text", "title": "Uzun", "items": ["W" * 12 + " " + "MMMM WWWW " * 9] * 5}


def test_overflow_is_shortened_first():
    calls = []

    def shorten(slide, field):
        calls.append(field)
        return slide.model_copy(update={"items": ["Qisqa band", "Yana bir band"]})

    r = render_deck("tabiat_01", with_slides(LONG), FIX, pdf=False, shorten=shorten)
    assert calls == ["items"] and len(r.deck.slides) == 5


def test_overflow_is_split_when_not_shortened():
    r = render_deck("tabiat_01", with_slides(LONG), FIX, pdf=False)
    assert len(r.deck.slides) == 6 and "ikkiga" in r.warnings[0]
    assert r.deck.slides[1].items + r.deck.slides[2].items == [x.strip() for x in LONG["items"]]


def test_overflow_that_cannot_be_split_is_an_error():
    bad = {"layout": "summary", "title": "X", "items": ["W" * 60, "b"]}
    with pytest.raises(Overflow):
        render_deck("tabiat_01", with_slides(bad), FIX, pdf=False)


def test_at_most_two_slides_are_added():
    sep = {"layout": "section", "number": "1", "title": "B"}
    with pytest.raises(Overflow):
        render_deck("tabiat_01", with_slides(LONG, sep, LONG, sep, LONG), FIX, pdf=False)


# ── safety ───────────────────────────────────────────────────────────────

@pytest.mark.parametrize("path", ["../../manage.py", "/etc/passwd", "yoq.png"])
def test_images_come_only_from_the_media_folder(path):
    s = copy.deepcopy(SAMPLE["slides"][4]) | {"image": path}
    with pytest.raises(FileNotFoundError):
        render_deck("tabiat_01", with_slides(s), FIX, pdf=False)


@pytest.mark.parametrize("code", ["../tabiat_01", "yoq", ""])
def test_unknown_theme(code):
    with pytest.raises(ThemeError):
        Theme.load(code)


# ── the real converter ───────────────────────────────────────────────────

@pytest.mark.parametrize("code", THEMES)
def test_pdf_and_png(code, tmp_path):
    r = render_deck(code, deck(), FIX)
    pages = to_png(r.pdf, tmp_path / "png", 640)
    assert len(pages) == 12
    (tmp_path / "d.pdf").write_bytes(r.pdf)
    fonts = subprocess.run(["pdffonts", str(tmp_path / "d.pdf")], capture_output=True, text=True, check=True).stdout
    used = set(re.findall(r"\+([A-Za-z0-9]+)", fonts))
    # DejaVu would mean that a theme font is missing on the server
    assert not any("DejaVu" in x for x in used), used
    major = Theme.load(code).fonts["major"]  # an Office font is printed with its free twin
    first = major["files"]["bold"].split("-")[0] if major["files"]["bold"].startswith(("Liberation", "Carlito")) else major["name"].split()[0]
    assert any(x.startswith(first) for x in used), used
    text = subprocess.run(["pdftotext", str(tmp_path / "d.pdf"), "-"], capture_output=True, text=True, check=True).stdout
    assert "Yorug‘lik bosqichi" in text and "Glyukoza" in text


@pytest.mark.parametrize("code", THEMES)
@pytest.mark.parametrize("topic", TOPICS, ids=lambda t: t["subject"])
def test_twenty_topics_fit_every_theme(code, topic):
    r = render_deck(code, Deck.model_validate(topic), FIX, pdf=False)
    assert len(r.deck.slides) == len(topic["slides"]) and not r.warnings


def test_free_look_carries_the_name_over_every_slide(tmp_path):
    from PIL import Image, ImageChops

    from apps.decks.renderer.preview import pictures

    for code in ("minimal_01", "tech_07", "tarixiy_07"):  # light, dark and a photo
        pdf = render_deck(code, deck(), FIX).pdf
        shown, clean = pictures(pdf), to_png(pdf, tmp_path / code, 1080)
        assert len(shown) == len(clean) == 12
        for a, b in zip(shown, clean, strict=True):
            a, b = Image.open(io.BytesIO(a)).convert("L"), Image.open(b).convert("L")
            w, h = a.size
            for x in range(3):
                for y in range(2):  # no part of a slide is left without the name
                    part = (x * w // 3, y * h // 2, (x + 1) * w // 3, (y + 1) * h // 2)
                    changed = ImageChops.difference(a.crop(part), b.crop(part)).point(lambda v: 255 * (v > 25)).histogram()[255]
                    assert changed > w * h / 6 * .01, (code, x, y, changed)


def test_check_notices_text_outside_its_box():
    r = render_deck("tabiat_01", deck(), FIX)
    prs = Presentation(io.BytesIO(r.pptx))
    prs.slides[3].shapes.title.height = 100000
    prs.slides[3].shapes.title.top = 6000000
    b = io.BytesIO()
    prs.save(b)
    assert not r.problems and inspect(b.getvalue(), r.pdf)


@pytest.mark.django_db
def test_every_theme_in_the_catalogue_has_its_files():
    from apps.catalog.models import Theme as Row

    pictures = FIX.parent.parent.parent / "miniapp/public/themes"
    assert {t.package_key for t in Row.objects.all()} == set(THEMES)
    if pictures.exists():  # the app's folder is not in the server image
        assert {p.name for p in pictures.iterdir() if p.is_dir()} == set(THEMES)


def test_every_photo_names_its_author_and_licence():
    folder = FIX.parent.parent / "tools/photos"
    rows = (folder / "LICENSES.md").read_text()
    photos = {p.name for p in folder.glob("*.jpg")}
    assert photos and all(f"| {p} | " in rows for p in photos)
    for code in THEMES:
        template = Presentation(str(folder.parent.parent / "themes" / code / "template.pptx"))
        if any(x.shape_type == 13 for lay in template.slide_layouts for x in lay.shapes):
            assert "- Surat: " in (folder.parent.parent / "themes" / code / "LICENSES.md").read_text()


def test_table_layout_keeps_its_background(tmp_path):
    """LibreOffice drops the background of a layout named exactly 'table'."""
    from PIL import Image

    pages = to_png(render_deck("tabiat_01", deck(), FIX).pdf, tmp_path, 320)
    assert Image.open(pages[7]).convert("RGB").getpixel((300, 170)) == (0xF5, 0xF1, 0xE4)


def test_renderer_reads_boxes_from_the_template():
    r = PptxRenderer(Theme.load("tabiat_01"), deck(), FIX)
    assert set(LAYOUTS) <= set(r.layouts)
