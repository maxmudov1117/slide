import io
import threading
from datetime import timedelta

import pytest
from django.db import connection
from django.utils import timezone
from pptx import Presentation

from apps.accounts.errors import ApiError
from apps.accounts.models import SiteSettings
from apps.bots.client import Blocked, RetryLater
from apps.decks.ai import AiError
from apps.decks.renderer.convert import ConvertError
from apps.orders import generation, services, storage, tasks
from apps.orders.models import GeneratedFile, GenerationJob, Order, Outline, Payment
from tests.kit import client, customer, operator, ready, waiting

pytestmark = [pytest.mark.django_db(transaction=True), pytest.mark.usefixtures("quick")]


@pytest.fixture
def op():
    return operator()


@pytest.fixture
def api():
    return client(customer(can_write=True))


@pytest.fixture
def held(monkeypatch):
    """Tasks are collected instead of being run, as if the workers were busy."""
    seen = []
    monkeypatch.setattr(tasks.generate_deck, "delay", lambda *a: seen.append(a))
    monkeypatch.setattr(tasks.generate_deck, "apply_async", lambda a, countdown=0: seen.append((*a, countdown)))
    return seen


@pytest.mark.parametrize("fmt", ["pptx", "pdf"])
def test_t1_whole_way(telegram, op, api, fmt):
    """Form, outline, payment, confirmation, real LibreOffice, file in the chat."""
    o = waiting(api, output_format=fmt, language="ru", slides_count=8)
    services.confirm(o.pk, op)
    o.refresh_from_db()
    sent = telegram.of("customer", "sendDocument")
    name, data = sent[0]["files"]["document"]
    assert o.status == "done" and o.delivered and len(sent) == 1 and name.endswith("." + fmt) and f"SL-{o.number} tayyor" in sent[0]["caption"]
    assert data[:4] == (b"PK\x03\x04" if fmt == "pptx" else b"%PDF")
    if fmt == "pptx":
        slides = Presentation(io.BytesIO(data)).slides
        marks = [s.text_frame.text for s in slides[7].shapes if s.name == "watermark"]
        assert len(slides) == 8 and marks == ["Yopdim"] and not any(s.name == "watermark" for s in slides[0].shapes)
    assert [x.to_status for x in o.log.all()] == ["outline_ready", "awaiting_payment", "queued", "generating", "done"]


def test_edited_outline_is_what_the_file_says(telegram, op, api, no_convert):
    o = ready(api)
    url = f"/api/v1/orders/{o.public_id}/"
    items = api.get(url + "outline/").data["items"]
    items[2]["title"] = "Mening sarlavham"
    items[3:3] = [{"id": f"n{i}", "title": f"Qo‘shimcha {i}", "body": ""} for i in range(4)]
    assert api.patch(url + "outline/", {"items": items}, format="json").status_code == 200
    api.post(url + "checkout/")
    services.confirm(o.pk, op)
    data = storage.read(GeneratedFile.objects.get())
    text = [s.text_frame.text for x in Presentation(io.BytesIO(data)).slides for s in x.shapes if s.has_text_frame]
    assert "Mening sarlavham" in text and "Qo‘shimcha 3" in text


def test_t2_two_operators_at_the_same_moment(telegram, held, api):
    ops, o, out, gate = [operator(900), operator(901)], waiting(api), [], threading.Barrier(2)

    def press(who):
        gate.wait()
        try:
            services.confirm(o.pk, who)
            out.append("ok")
        except ApiError as e:
            out.append(e.code)
        finally:
            connection.close()

    ts = [threading.Thread(target=press, args=(x,)) for x in ops]
    [t.start() for t in ts]
    [t.join() for t in ts]
    assert sorted(out) == ["invalid_transition", "ok"] and len(held) == 1 and Payment.objects.filter(status="confirmed").count() == 1


def test_t3_two_checkouts_at_the_same_moment(telegram, api):
    o, gate = ready(api), threading.Barrier(2)

    def press():
        gate.wait()
        services.checkout(o.pk)
        connection.close()

    ts = [threading.Thread(target=press) for _ in range(2)]
    [t.start() for t in ts]
    [t.join() for t in ts]
    assert Payment.objects.count() == 1


def test_t7_ai_answers_with_broken_json(telegram, op, api, monkeypatch):
    from apps.decks.ai.base import Usage

    class Broken:
        calls = 0

        def ask(self, **_):
            Broken.calls += 1
            return "{", Usage("demo", 1, 1)

    o = waiting(api)
    monkeypatch.setattr(generation, "get_provider", Broken)
    services.confirm(o.pk, op)
    o.refresh_from_db()
    assert o.status == "failed" and Broken.calls == 3 and o.jobs.get().error_code == "ai_invalid" and o.jobs.get().tokens_in == 3
    assert telegram.of("customer", "sendMessage")[-1]["text"].startswith(f"SL-{o.number} tayyorlanmadi")
    card = telegram.of("admin", "editMessageText")[-1]
    assert card["text"].startswith("⚠️") and card["reply_markup"]["inline_keyboard"][0][0]["text"] == "Qayta ishga tushirish"


def test_temporary_trouble_waits_30_and_120_seconds(telegram, op, api, held, monkeypatch, no_convert):
    def busy():
        raise AiError("busy")

    o = waiting(api)
    monkeypatch.setattr(generation, "get_provider", busy)
    services.confirm(o.pk, op)
    for _ in range(3):
        tasks.generate_deck(o.pk)
    assert held == [(o.pk,), (o.pk, 30), (o.pk, 120)]
    o.refresh_from_db()
    assert o.status == "failed" and o.jobs.count() == 3
    monkeypatch.setattr(generation, "get_provider", __import__("apps.decks.ai", fromlist=["x"]).get_provider)
    services.rerun(o.pk, op)
    tasks.generate_deck(o.pk)
    o.refresh_from_db()
    assert o.status == "done" and o.jobs.count() == 4


def test_t9_worker_dies_in_the_middle(telegram, op, api, held, no_convert):
    o = waiting(api)
    services.confirm(o.pk, op)
    dead = generation.claim(o.pk)  # took the job and vanished
    assert generation.claim(o.pk) is None  # a repeated message does not start a second one
    tasks.rescue_stuck()
    assert len(held) == 1
    GenerationJob.objects.filter(pk=dead.pk).update(started_at=timezone.now() - timedelta(minutes=7))
    tasks.rescue_stuck()
    assert len(held) == 2
    tasks.generate_deck(o.pk)
    tasks.generate_deck(o.pk)
    dead.status = "converting"
    dead.save()
    generation.finish(dead.pk)  # and even if the old one comes back
    o.refresh_from_db()
    assert o.status == "done" and GeneratedFile.objects.count() == 1 and len(telegram.of("customer", "sendDocument")) == 1


def test_lost_queue_message_is_sent_again(telegram, op, api, held):
    o = waiting(api)
    services.confirm(o.pk, op)
    held.clear()
    tasks.rescue_stuck()
    assert held == []
    Order.objects.update(queued_at=timezone.now() - timedelta(minutes=3))
    tasks.rescue_stuck()
    assert held == [(o.pk,)]


def test_failed_conversion_does_not_pay_the_ai_again(telegram, op, api, monkeypatch, no_convert):
    asked, tries = [], []
    real = generation.make_slides
    monkeypatch.setattr(generation, "make_slides", lambda *a: asked.append(1) or real(*a))

    def flaky(data, **_):
        tries.append(1)
        if len(tries) == 1:
            raise ConvertError("x")
        return b"%PDF"

    monkeypatch.setattr(generation, "to_pdf", flaky)
    o = waiting(api)
    services.confirm(o.pk, op)
    o.refresh_from_db()
    assert o.status == "done" and len(asked) == 1 and list(o.jobs.values_list("status", "error_code")) == [("failed", "convert"), ("done", "")]


def test_bad_file_is_never_sent(telegram, op, api, monkeypatch, no_convert):
    monkeypatch.setattr(generation, "inspect", lambda *a: ["matn toshgan"])
    o = waiting(api)
    services.confirm(o.pk, op)
    o.refresh_from_db()
    assert o.status == "failed" and o.jobs.count() == 3 and not telegram.of("customer", "sendDocument")


def test_t10_customer_blocked_the_bot(telegram, op, api, no_convert):
    telegram.fail = {"sendDocument": Blocked(), "sendMessage": None}
    o = waiting(api)
    services.confirm(o.pk, op)
    r = api.get(f"/api/v1/orders/{o.public_id}/").data
    assert (r["status"], r["delivered"], r["has_file"]) == ("done", False, True) and not api.get("/api/v1/me/").data["can_write"]
    assert client(o.user).get(api.get(f"/api/v1/orders/{o.public_id}/file/").data["url"]).status_code == 200


def test_file_is_sent_again_after_a_pause(telegram, op, api, no_convert):
    telegram.fail = {"sendDocument": [RetryLater(3), RetryLater(3)]}
    o = waiting(api)
    services.confirm(o.pk, op)
    o.refresh_from_db()
    assert o.status == "done" and not o.delivered  # Telegram's trouble does not undo the order
    telegram.fail = {"sendDocument": [RetryLater(3)]}
    tasks.send_file.apply((o.pk,), throw=False)  # celery repeats it by itself
    o.refresh_from_db()
    assert len(telegram.of("customer", "sendDocument")) == 3 and o.delivered
    tasks.send_file.apply((o.pk,), throw=False)
    assert len(telegram.of("customer", "sendDocument")) == 3


def test_t11_thirty_slides_longest_cyrillic(telegram, op, api):
    o = ready(api, slides_count=30, language="uz-Cyrl", theme="akademik_01", topic="Ҳ" * 90)
    long = "Ўқувчиларнинг ғоявий ҳамкорлиги қандай шаклланади ва ўсади м"[:60]
    items = [{**x, "title": long if 0 < i else "Ғ" * 5 + " " + "ўқиш ҳақида " * 6, "body": ("Қисқача мазмун ҳақида " * 10)[:200].strip()} for i, x in enumerate(o.outline.items)]
    for i, x in enumerate(items):
        x["title"] = x["title"].strip()
        x["id"] = str(i)
    Outline.objects.filter(order=o).update(items=items)
    services.checkout(o.pk)
    services.confirm(o.pk, op)
    o.refresh_from_db()
    assert o.status == "done", list(o.jobs.values_list("error_code", flat=True))


def test_quality_complaint_makes_a_new_file(telegram, op, api, no_convert):
    o = waiting(api)
    services.confirm(o.pk, op)
    services.rerun(o.pk, op)
    o.refresh_from_db()
    assert o.status == "done" and o.files.count() == 2 and len(telegram.of("customer", "sendDocument")) == 2 and Payment.objects.count() == 1


def test_profile_reaches_the_title_but_not_the_ai(telegram, op, api, no_convert, monkeypatch):
    seen = []
    provider = generation.get_provider()
    ask = provider.ask
    monkeypatch.setattr(type(provider), "ask", lambda self, **k: seen.append(str(k)) or ask(**k))
    api.patch("/api/v1/me/", {"profile": {"full_name": "Aziza Karimova", "university": "SamDU", "group": "B-21"}}, format="json")
    o = waiting(api)
    services.confirm(o.pk, op)
    first = Presentation(io.BytesIO(storage.read(GeneratedFile.objects.get()))).slides[0]
    text = " ".join(s.text_frame.text for s in first.shapes if s.has_text_frame)
    assert "Aziza Karimova · B-21" in text and "SamDU" in text
    assert seen and not any(x in " ".join(seen) for x in ("Aziza", "SamDU", "B-21", "aziza"))


def test_old_files_are_deleted(telegram, op, api, no_convert, tmp_path):
    o = waiting(api)
    services.confirm(o.pk, op)
    tasks.delete_old_files()
    assert o.files.count() == 1
    o.files.update(expires_at=timezone.now() - timedelta(minutes=1))
    tasks.delete_old_files()
    assert o.files.count() == 0 and not [p for p in tmp_path.rglob("*") if p.is_file()]


def test_backup_mark():
    from django.core.management import call_command

    call_command("backup_done")
    assert timezone.now() - SiteSettings.load().last_backup_at < timedelta(minutes=1)
    call_command("report")
