import hashlib
import hmac
import io
import json
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta
from urllib.parse import urlencode

import pytest
from docx import Document
from pptx import Presentation
from sqlalchemy import select, update

from app import ai, billing, bot, build, security, worker
from app.config import get_settings
from app.db import SessionLocal
from app.models import Ledger, Order, Project, User, now
from app.themes import THEMES

PNG = b"\x89PNG\r\n\x1a\n" + b"0" * 100


def make(api, h, kind="deck", n=10, finish=True):
    p = api.post("/projects", headers=h, json={"topic": "Raqamli marketing asoslari", "kind": kind, "slides_count": n}).json()
    if kind == "defense":
        d = Document()
        d.add_paragraph("Kichik biznesda raqamli marketing samaradorligi tahlili. " * 30)
        b = io.BytesIO()
        d.save(b)
        assert api.post(f"/projects/{p['id']}/source", headers=h, files={"file": ("ish.docx", b.getvalue())}).status_code == 200
    r = api.post(f"/projects/{p['id']}/outline", headers=h)
    if r.status_code != 200:
        return p, r
    r = api.post(f"/projects/{p['id']}/generate", headers=h)
    if finish and r.status_code == 200:
        assert worker.run_one()
    return p, r


def credits(api, h):
    return api.get("/me", headers=h).json()["credits"]


def pay(api, h, admin, package="one"):
    o = api.post("/orders", headers=h, json={"package": package, "method": "card"}).json()
    api.post(f"/orders/{o['id']}/receipt", headers=h, files={"file": ("c.png", PNG + str(o["id"]).encode())})
    assert api.post(f"/admin/orders/{o['id']}/approve", headers=admin).status_code == 200
    return o


def test_first_deck_free_second_needs_payment(api, login):
    h = login(1)
    assert credits(api, h) == {"free": 1, "deck": 0, "defense": 0}
    p, r = make(api, h)
    assert r.status_code == 200
    done = api.get(f"/projects/{p['id']}", headers=h).json()
    assert done["status"] == "ready" and len(done["slides"]) == 10 and done["charge"] == "free"
    _, r = make(api, h)
    assert r.status_code == 402 and r.json()["code"] == "no_credits"


def test_free_deck_is_not_given_again_after_deleting_account(api, login):
    h = login(1)
    make(api, h)
    assert api.delete("/me", headers=h).status_code == 204
    assert api.get("/me", headers=h).status_code == 401
    assert credits(api, login(1))["free"] == 0


def test_free_deck_limits(api, login):
    h = login(1)
    _, r = make(api, h, n=15)
    assert r.status_code == 402
    assert credits(api, h)["free"] == 1
    p = api.post("/projects", headers=h, json={"topic": "Mavzu nomi"}).json()
    assert api.patch(f"/projects/{p['id']}", headers=h, json={"theme": "anor"}).status_code == 402


def test_double_generate_charges_once(api, login):
    h = login(1)
    p, _ = make(api, h, finish=False)
    with ThreadPoolExecutor(8) as ex:
        codes = list(ex.map(lambda _: api.post(f"/projects/{p['id']}/generate", headers=h).status_code, range(8)))
    assert set(codes) == {200}
    assert credits(api, h)["free"] == 0


def test_parallel_projects_cannot_overspend(api, login):
    h = login(1)
    ids = []
    for _ in range(4):
        p = api.post("/projects", headers=h, json={"topic": "Mavzu nomi"}).json()
        api.post(f"/projects/{p['id']}/outline", headers=h)
        ids.append(p["id"])
    with ThreadPoolExecutor(4) as ex:
        codes = sorted(ex.map(lambda i: api.post(f"/projects/{i}/generate", headers=h).status_code, ids))
    assert codes == [200, 402, 402, 402]
    assert credits(api, h)["free"] == 0


def test_failed_generation_refunds_and_can_retry(api, login, monkeypatch):
    h = login(1)
    monkeypatch.setattr(worker, "generate", lambda d: (_ for _ in ()).throw(ai.AiError("ai_busy")))
    p, _ = make(api, h)
    got = api.get(f"/projects/{p['id']}", headers=h).json()
    assert (got["status"], got["error"]) == ("failed", "ai_busy")
    assert credits(api, h)["free"] == 1
    monkeypatch.undo()
    assert api.post(f"/projects/{p['id']}/generate", headers=h).status_code == 200
    worker.run_one()
    assert api.get(f"/projects/{p['id']}", headers=h).json()["status"] == "ready"
    assert credits(api, h)["free"] == 0


def test_stuck_generation_is_refunded_once(api, login):
    h = login(1)
    p, _ = make(api, h, finish=False)
    with SessionLocal() as db:
        db.execute(update(Project).values(status="generating", started_at=now() - timedelta(hours=1)))
        db.commit()
    worker.rescue_stuck()
    worker.rescue_stuck()
    assert credits(api, h)["free"] == 1


def test_receipt_approval_and_double_tap(api, login):
    h, admin = login(1), login(900)
    o = api.post("/orders", headers=h, json={"package": "five", "method": "card"}).json()
    assert 19_001 <= o["amount"] <= 19_199 and o["card_number"]
    r = api.post(f"/orders/{o['id']}/receipt", headers=h, files={"file": ("chek.png", PNG)})
    assert r.json()["status"] == "review"
    with ThreadPoolExecutor(6) as ex:
        res = list(ex.map(lambda _: bot.decide(o["id"], 900, None), range(6)))
    assert res.count(True) == 1
    assert credits(api, h)["deck"] == 5
    assert api.post(f"/admin/orders/{o['id']}/approve", headers=admin).status_code == 409
    assert api.post(f"/admin/orders/{o['id']}/reject", headers=admin, json={"reason": "other"}).status_code == 409
    assert credits(api, h)["deck"] == 5


def test_rejected_receipt_can_be_sent_again(api, login):
    h, admin = login(1), login(900)
    o = api.post("/orders", headers=h, json={"package": "one", "method": "card"}).json()
    url = f"/orders/{o['id']}/receipt"
    api.post(url, headers=h, files={"file": ("a.png", PNG)})
    assert api.post(url, headers=h, files={"file": ("a.png", PNG)}).status_code == 409
    api.post(f"/admin/orders/{o['id']}/reject", headers=admin, json={"reason": "wrong_amount"})
    assert api.get(f"/orders/{o['id']}", headers=h).json()["reject_reason"] == "wrong_amount"
    assert api.post(url, headers=h, files={"file": ("a.png", PNG)}).json()["status"] == "review"
    assert not api.get("/admin/orders", headers=admin).json()[0]["seen_before"]


def test_reused_receipt_is_flagged_and_bad_file_refused(api, login):
    a, b, admin = login(1), login(2), login(900)
    for h in (a, b):
        o = api.post("/orders", headers=h, json={"package": "one", "method": "card"}).json()
        assert api.post(f"/orders/{o['id']}/receipt", headers=h, files={"file": ("x.png", b"<html>")}).status_code == 422
        api.post(f"/orders/{o['id']}/receipt", headers=h, files={"file": ("a.png", PNG)})
    assert [x["seen_before"] for x in api.get("/admin/orders", headers=admin).json()] == [False, True]


def test_open_orders_never_share_an_amount(api, login):
    with SessionLocal() as db:
        amounts = []
        for i in range(199):
            u = User(tg_hash=str(i), telegram_id=5000 + i)
            db.add(u)
            db.flush()
            amounts.append(billing.create_order(db, u, "one", "card").amount)
        assert len(set(amounts)) == 199
        extra = User(tg_hash="x", telegram_id=1)
        db.add(extra)
        db.flush()
        with pytest.raises(billing.BillingError):
            billing.create_order(db, extra, "one", "card")
        db.execute(update(Order).values(expires_at=now() - timedelta(minutes=1)))
        assert billing.create_order(db, extra, "one", "card").id
        db.commit()


def test_stars_payment_checks_everything(api, login):
    login(1)
    with SessionLocal() as db:
        u = db.scalar(select(User))
        o = billing.create_order(db, u, "one", "stars")
        db.commit()
        assert billing.complete_stars(db, o.id, 2, 35, "c") is None
        assert billing.complete_stars(db, o.id, 1, 1, "c") is None
        assert billing.complete_stars(db, o.id, 1, 35, "c")
        db.commit()
        assert billing.complete_stars(db, o.id, 1, 35, "c") is None
        assert billing.balances(db, u.id)["deck"] == 1


def test_people_cannot_touch_each_other(api, login):
    a, b = login(1), login(2)
    p, _ = make(api, a)
    o = api.post("/orders", headers=a, json={"package": "one", "method": "card"}).json()
    for method, url in [("get", f"/projects/{p['id']}"), ("delete", f"/projects/{p['id']}"), ("get", f"/orders/{o['id']}"),
                        ("post", f"/projects/{p['id']}/files/pptx/link"), ("post", f"/projects/{p['id']}/generate")]:
        assert getattr(api, method)(url, headers=b).status_code == 404
    assert api.get("/admin/stats", headers=b).status_code == 403
    assert api.post(f"/admin/orders/{o['id']}/approve", headers=b).status_code == 403
    assert api.get("/me").status_code == 401


def test_referral_pays_inviter_once(api, login):
    inviter = login(1)
    uid = api.get("/me", headers=inviter).json()["id"]
    friend, admin = login(2, f"ref_{uid}"), login(900)
    assert credits(api, inviter)["deck"] == 0
    make(api, friend)
    assert credits(api, inviter)["deck"] == 1
    pay(api, friend, admin)
    make(api, friend)
    assert credits(api, inviter)["deck"] == 1


def test_defense_kit(api, login):
    h, admin = login(1), login(900)
    _, r = make(api, h, kind="defense")
    assert r.status_code == 402
    pay(api, h, admin, "defense")
    p, r = make(api, h, kind="defense")
    got = api.get(f"/projects/{p['id']}", headers=h).json()
    assert got["status"] == "ready" and len(got["qa"]) == 10 and got["speech"]
    link = api.post(f"/projects/{p['id']}/files/docx/link", headers=h).json()["url"]
    assert api.get(link).content[:2] == b"PK"
    assert credits(api, h)["defense"] == 0


def test_files_edit_and_watermark(api, login):
    h = login(1)
    p, _ = make(api, h)
    url = f"/projects/{p['id']}"

    def deck():
        return Presentation(io.BytesIO(api.get(api.post(f"{url}/files/pptx/link", headers=h).json()["url"]).content))

    d = deck()
    assert len(d.slides) == 10
    assert any(s.has_text_frame and s.text_frame.text == "Yopdim" for s in d.slides[9].shapes)
    s = api.get(url, headers=h).json()["slides"][4]
    s["title"] = "Yangi sarlavha"
    assert api.patch(f"{url}/slides/4", headers=h, json=s).status_code == 200
    assert deck().slides[4].shapes.title.text_frame.text == "Yangi sarlavha"
    codes = [api.post(f"{url}/slides/4/regenerate", headers=h).status_code for _ in range(4)]
    assert codes == [200, 200, 200, 429]
    assert api.get("/files/bad.token").status_code == 404


def test_every_theme_and_layout_stays_on_the_slide():
    long = "Oʻzbekiston iqtisodiyotida raqamli texnologiyalarni joriy etishning asosiy yoʻnalishlari va istiqbollari haqida"
    slides = [
        {"layout": "title", "title": long, "bullets": [long]}, {"layout": "agenda", "title": "Reja", "bullets": [long] * 8},
        {"layout": "bullets", "title": long, "bullets": [long * 2] * 8},
        {"layout": "two_columns", "title": "A", "columns": [{"heading": long[:60], "items": [long] * 5}] * 2},
        {"layout": "table", "title": "B", "table": [["Mezon", "X", "Y", "Z"], *[[long[:80]] * 4] * 6]},
        {"layout": "steps", "title": "C", "bullets": [f"Bosqich nomi: {long}"] * 5}]
    slides = [worker.tidy(ai.Slide(**s)) for s in slides]
    for t in THEMES:
        d = Presentation(io.BytesIO(build.build_pptx(slides, t["id"], {"full_name": "A B"}, True)))
        for s in d.slides:
            for sh in s.shapes:
                assert sh.left >= 0 and sh.top >= 0
                assert sh.left + sh.width <= d.slide_width + 10 and sh.top + sh.height <= d.slide_height + 10, (t["id"], sh.name)


def test_telegram_signature(monkeypatch):
    monkeypatch.setattr(get_settings(), "bot_token", "1:TEST")
    f = {"auth_date": str(int(time.time())), "user": json.dumps({"id": 7, "first_name": "A"}), "start_param": "ref_x"}
    check = "\n".join(f"{k}={f[k]}" for k in sorted(f))
    key = hmac.new(b"WebAppData", b"1:TEST", hashlib.sha256).digest()
    good = f | {"hash": hmac.new(key, check.encode(), hashlib.sha256).hexdigest()}
    assert security.verify_init_data(urlencode(good))[0]["id"] == 7
    for bad in (good | {"user": '{"id": 8}'}, f, good | {"hash": ""}):
        with pytest.raises(security.AuthError):
            security.verify_init_data(urlencode(bad))
    with pytest.raises(security.AuthError):
        security.unsign(security.sign({"p": "file"}, 60), "session")
    with pytest.raises(security.AuthError):
        security.unsign(security.sign({"p": "session"}, -1), "session")


def test_daily_ai_budget_blocks_calls(api, monkeypatch):
    monkeypatch.setattr(get_settings(), "ai_daily_budget_usd", 0.0)
    monkeypatch.setattr(get_settings(), "anthropic_api_key", "test")
    with pytest.raises(ai.AiError, match="ai_limit"):
        ai.ClaudeProvider().outline({"id": "x", "kind": "deck", "topic": "t", "extra": "", "lang": "uz", "style": "simple",
                                     "slides_count": 10})


def test_ledger_never_goes_negative(api, login):
    h = login(1)
    make(api, h)
    make(api, h)
    with SessionLocal() as db:
        assert sum(x.delta for x in db.scalars(select(Ledger))) == 0
