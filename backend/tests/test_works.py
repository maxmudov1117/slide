"""Coursework by docs/KURS-ISHI-SHABLONI.txt: the form, the plan, the file."""

import io
import zipfile

import pytest
from docx import Document
from docx.shared import Cm, Pt

from apps.accounts.models import SiteSettings
from apps.decks.ai import AiError
from apps.decks.ai.demo import DemoProvider
from apps.orders import generation, services, storage
from apps.orders.models import GeneratedFile, Order
from apps.works import ai as wai
from apps.works import services as works
from apps.works import sources
from apps.works.render import inspect
from apps.works.schema import Paragraph, Table
from tests.kit import client, customer, operator

pytestmark = [pytest.mark.django_db(transaction=True), pytest.mark.usefixtures("quick")]
V = "/api/v1/orders/"
TITLE = {"university": "Toshkent davlat iqtisodiyot universiteti", "faculty": "Moliya", "direction": "Bank ishi", "course": "3", "group": "BI-31", "name": "Yusupova Madina", "city": "Qarshi"}
FORM = {"product": "coursework", "subject": "Bank ishi", "topic": "Kredit risklarini boshqarish", "slides_count": 25, "output_format": "docx", "work": {"kind": "kurs", "glossary": True, "appendix": "", "title": TITLE}}


@pytest.fixture(autouse=True)
def no_review():
    SiteSettings.load()
    SiteSettings.objects.update(review_works=0)


@pytest.fixture
def api():
    return client(customer(can_write=True))


def order(api, **kw):
    r = api.post(V, {**FORM, **kw}, format="json")
    assert r.status_code == 201, r.data
    assert api.post(f"{V}{r.data['id']}/outline/generate/").status_code == 202
    return Order.objects.get(public_id=r.data["id"])


@pytest.mark.parametrize("change,field", [
    ({"slides_count": 9}, "slides_count"), ({"slides_count": 81}, "slides_count"), ({"output_format": "pptx"}, "output_format"), ({"theme": "tabiat_01"}, "theme"), ({"work": None}, "work"),
    ({"work": {**FORM["work"], "title": {**TITLE, "name": ""}}}, "work"), ({"work": {**FORM["work"], "title": {**TITLE, "course": "9"}}}, "work"), ({"work": {**FORM["work"], "kind": "diplom"}}, "work")])
def test_form_rules(telegram, api, change, field):
    r = api.post(V, {k: v for k, v in {**FORM, **change}.items() if v is not None}, format="json")
    assert r.status_code == 400 and field in r.data["fields"]


def test_slides_do_not_take_coursework_values(telegram, api):
    for bad in ({"output_format": "docx"}, {"slides_count": 40}):
        assert api.post(V, {"subject": "Bio", "topic": "Fotosintez", **bad}, format="json").status_code == 400


def test_plan_follows_the_template(telegram, api):
    o = order(api)
    r = api.get(f"{V}{o.public_id}/outline/").data
    assert [x["kind"] for x in r["items"]] == ["intro", "chapter", *["section"] * 3, "chapter", *["section"] * 3, "end", "glossary", "sources"]
    assert r["amount"] == 25000 and r["items"][0]["title"] == "KIRISH" and r["items"][2]["body"]


def test_plan_edits(telegram, api):
    o, url = order(api), None
    url = f"{V}{o.public_id}/outline/"
    rows = [{k: x[k] for k in ("id", "title", "body")} for x in api.get(url).data["items"]]
    rows[2]["title"], rows[0]["title"] = "Mening bandim", "BOSHQA SO‘Z"
    rows[2], rows[3] = rows[3], rows[2]
    got = api.patch(url, {"items": rows}, format="json").data["items"]
    assert got[3]["title"] == "Mening bandim" and got[0]["title"] == "KIRISH"
    across = rows[:]
    across[2], across[6] = across[6], across[2]
    for bad in (across, rows[:-1], [rows[1], rows[0], *rows[2:]]):
        assert api.patch(url, {"items": bad}, format="json").status_code == 409


def test_what_makes_the_plan_old(telegram, api):
    o = order(api)
    url, w = f"{V}{o.public_id}/", FORM["work"]
    assert api.patch(url, {"slides_count": 33}, format="json").data["status"] == "outline_ready"
    assert api.patch(url, {"work": {**w, "sources": "Karimov A. Bank ishi. 2020"}}, format="json").data["status"] == "outline_ready"
    assert api.patch(url, {"work": {**w, "title": {**TITLE, "group": "BI-32"}}}, format="json").data["status"] == "outline_ready"
    assert api.patch(url, {"work": {**w, "appendix": "10 savolli so‘rovnoma"}}, format="json").data["status"] == "draft"


def test_a_much_longer_work_needs_a_new_plan(telegram, api):
    o = order(api, slides_count=33)
    url = f"{V}{o.public_id}/"
    assert api.get(url).data["amount"] == 33000
    r = api.patch(url, {"slides_count": 56}, format="json").data
    assert (r["status"], r["amount"]) == ("draft", 56000)
    api.post(url + "outline/generate/")
    assert [x["kind"] for x in api.get(url + "outline/").data["items"]].count("section") == 8


def test_whole_way_and_the_template(telegram, api):
    op, o = operator(), order(api)
    pay = api.post(f"{V}{o.public_id}/checkout/").data
    assert pay["number"].startswith("KI-") and pay["amount"] == 25000 and "kurs ishi kerak: 25 bet" in pay["payment"]["message"]
    assert not any(x in pay["payment"]["message"] for x in ("Yusupova", "universiteti", "BI-31"))
    assert "Kurs ishi: 25 bet, DOCX" in telegram.of("admin", "sendMessage")[-1]["text"]
    services.confirm(o.pk, op)
    o.refresh_from_db()
    assert o.status == "done", list(o.jobs.values_list("error_code", flat=True))
    name, data = telegram.of("customer", "sendDocument")[0]["files"]["document"]
    assert name.endswith(f"(KI-{o.number}).docx") and "manbalar" in telegram.of("customer", "sendDocument")[0]["caption"]
    doc = Document(io.BytesIO(data))
    s, n = doc.sections[0], doc.styles["Normal"]
    assert [round(x.cm, 1) for x in (s.left_margin, s.right_margin, s.top_margin, s.bottom_margin, s.page_width, s.page_height)] == [2.5, 1.5, 2.0, 2.0, 21.0, 29.7]
    assert (n.font.name, n.font.size, n.paragraph_format.line_spacing) == ("Times New Roman", Pt(14), 1.5) and abs(n.paragraph_format.first_line_indent - Cm(1.25)) < 1000
    assert s.different_first_page_header_footer
    text = "\n".join(p.text for p in doc.paragraphs)
    for want in ("TOSHKENT DAVLAT IQTISODIYOT UNIVERSITETI", "Yusupova Madinaning", "Bank ishi fanidan", "KURS ISHI", "Kurs ishining maqsadi:", "Kurs ishining vazifalari:", "Kurs ishining tuzilishi:", "GLOSSARIY", "FOYDALANILGAN ADABIYOTLAR"):
        assert want in text, want
    assert "ILOVALAR" not in text and "____" not in text.replace("_" * 28, "")
    body = doc.element.body.xml
    assert body.count("SEQ table") >= 3 and body.count("SEQ figure") >= 3 and "1-jadval." in text and all(t.style.name == "Table Grid" for t in doc.tables)
    assert len(doc.tables) >= 3 and len(doc.inline_shapes) >= 3
    notes = zipfile.ZipFile(io.BytesIO(data)).read("word/footnotes.xml").decode()
    assert 10 <= notes.count("Qarang: ") <= 16 and "[manba kerak]" not in notes and "Botirov S.A." in notes
    assert "Botirov S.A. TIJORAT BANKLARIDA KREDIT RISKLARINI BOSHQARISH &amp; tahlil" not in text and "Botirov S.A. TIJORAT BANKLARIDA KREDIT RISKLARINI BOSHQARISH & tahlil" in text
    assert "// Young Scientists. – 2024. – Vol. 4, № 77. – B. 12-18. – DOI: 10.1/x." in text and "[manba kerak]" not in text.split("FOYDALANILGAN ADABIYOTLAR")[-1]


@pytest.mark.parametrize("kind,pages,lang,extra", [("kurs", 40, "ru", True), ("mustaqil", 10, "uz-Cyrl", False), ("loyiha", 33, "en", False), ("kurs", 56, "uz-Latn", True)])
def test_length_and_languages(kind, pages, lang, extra):
    p, b = DemoProvider(), wai.WorkBrief("Tarix", "Амир Темур давлати ва унинг бошқарув тизими " * 5, pages, lang, kind, "Tarix", "", extra, "Xronologik jadval" if extra else "")
    items = works.plan_items(b, wai.make_plan(p, b))
    done = works.write(p, b, items, {}, lambda d: None, lambda u: None)
    r = works.build(lambda: p, b, items, done, {**TITLE, "department": "K" * 90, "lead": "Rahimov A."}, lambda d: None, lambda u: None)
    assert inspect(r.docx, r.pdf) == [] and abs(r.pages - pages) <= 3


def test_ai_never_sees_the_title_page(telegram, api, monkeypatch):
    seen, ask = [], DemoProvider.ask
    monkeypatch.setattr(DemoProvider, "ask", lambda self, **k: seen.append(str(k)) or ask(self, **k))
    o = order(api)
    api.post(f"{V}{o.public_id}/checkout/")
    services.confirm(o.pk, operator())
    assert len(seen) > 9 and not any(x in " ".join(seen) for x in ("Yusupova", "universiteti", "BI-31", "Qarshi"))


def test_second_attempt_asks_only_for_what_is_missing(telegram, api, monkeypatch):
    kinds, ask, broke = [], DemoProvider.ask, []

    def flaky(self, **k):
        if '"kind": "end"' in k["prompt"] and not broke:
            broke.append(1)
            raise AiError("busy")
        if k["task"] == "content":
            kinds.append(1)
        return ask(self, **k)

    o = order(api)
    api.post(f"{V}{o.public_id}/checkout/")
    monkeypatch.setattr(DemoProvider, "ask", flaky)
    monkeypatch.setattr(works, "SHORT", 99)
    services.confirm(o.pk, operator())
    o.refresh_from_db()
    assert o.status == "done" and o.jobs.count() == 2 and len(kinds) == 10  # terms, 6 sections, glossary, intro, ending; the sources were found with the plan


def test_numbers_without_a_source_are_marked():
    assert Paragraph(type="p", text="Kreditlar 24 % oshdi").loose_number and not Paragraph(type="p", text="Kreditlar oshdi").loose_number
    assert not Paragraph(type="p", text="Kreditlar 24 % oshdi", ref=2).loose_number
    assert Table(type="table", caption="x", rows=[["a", "b"], ["c", "5 mlrd"], ["d", "e"]]).source == "[manba kerak]"


def _brief(own=""):
    return wai.WorkBrief("Bank ishi", "Kredit risklari", 25, "uz-Latn", sources=own)


def test_own_sources_come_as_written(crossref):
    own = "1. Karimov A. Bank ishi: darslik. – Toshkent: Fan, 2020. – 240 b.\n\n2) “Banklar to‘g‘risida”gi Qonun. 2019-yil\n• https://cbu.uz"
    got = works.find_sources(DemoProvider(), _brief(own), [{"title": "A"}], lambda u: None).items
    texts = [x.text for x in got]
    assert "Karimov A. Bank ishi: darslik. – Toshkent: Fan, 2020. – 240 b." in texts and 15 <= len(got) <= 25
    assert {x.group for x in got if x.text in ("https://cbu.uz", "“Banklar to‘g‘risida”gi Qonun. 2019-yil")} == {"web", "law"}
    assert [x.group for x in got] == sorted((x.group for x in got), key=["law", "local", "foreign", "web"].index)


def test_enough_own_sources_need_no_search(crossref):
    works.find_sources(DemoProvider(), _brief("\n".join(f"Muallif {i}. Kitob nomi, 20{i}" for i in range(10, 32))), [{"title": "A"}], lambda u: None)
    assert crossref == []


def test_register_that_is_down_does_not_stop_the_order(monkeypatch):
    def down(*_, **__):
        raise sources.httpx.ConnectError("x")

    monkeypatch.setattr(sources.httpx.Client, "get", down)
    got = works.find_sources(DemoProvider(), _brief(), [{"title": "A"}], lambda u: None).items
    assert [x.group for x in got] == ["law", "law", "web", "web"]


def test_incomplete_records_are_left_out():
    good = {"title": ["Bank tizimi va uning rivoji"], "author": [{"family": "Ali", "given": "B"}], "issued": {"date-parts": [[2020]]}}
    assert sources.reference(good, "ru").text == "Ali B. Bank tizimi va uning rivoji. – 2020."
    for bad in ({"author": []}, {"title": []}, {"issued": {"date-parts": [[None]]}}, {"issued": {"date-parts": [[1990]]}}, {"issued": {"date-parts": [[2099]]}}):
        assert sources.reference({**good, **bad}, "uz-Latn") is None


def test_pdf_deletion_and_free_rule(telegram, api):
    fresh = client(customer(88, free=True))
    assert fresh.post("/api/v1/price/", {"product": "coursework", "slides_count": 10}, format="json").data["amount"] == 10000
    assert fresh.post("/api/v1/price/", {"slides_count": 40}, format="json").status_code == 400
    o = order(api, output_format="pdf", slides_count=10, work={"kind": "mustaqil", "title": TITLE})
    api.post(f"{V}{o.public_id}/checkout/")
    services.confirm(o.pk, operator())
    assert storage.read(GeneratedFile.objects.get(format="pdf"))[:4] == b"%PDF"
    assert api.delete("/api/v1/me/").status_code == 204
    o.refresh_from_db()
    assert "Yusupova" not in str(o.work) and not o.jobs.filter(deck__isnull=False).exists()


def test_long_tasks_are_not_taken_for_lost(telegram, api):
    o = order(api)
    assert generation.job_limit(o) > generation.JOB_LIMIT
