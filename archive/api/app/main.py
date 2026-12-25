import logging
import secrets
import threading
from contextlib import asynccontextmanager
from datetime import timedelta
from typing import Annotated, Literal
from urllib.parse import quote

from fastapi import Depends, FastAPI, File, Header, HTTPException, Request, Response, UploadFile
from fastapi.responses import FileResponse, JSONResponse
from pydantic import BaseModel, Field
from sqlalchemy import delete, func, select, update
from sqlalchemy.orm import Session

from . import billing, build, telegram, worker
from .ai import AiError, Slide, get_provider
from .config import get_settings
from .db import Base, engine, get_db
from .models import AiUsage, Event, Order, Project, User, now
from .security import AuthError, sign, unsign, verify_init_data, verify_widget
from .themes import BY_ID, THEMES
from .uploads import MAX_BYTES, UploadError, extract_text, receipt_type
from .users import upsert_user

settings = get_settings()
logging.basicConfig(level=logging.INFO)
logging.getLogger("httpx").setLevel(logging.WARNING)
log = logging.getLogger("yopdim.api")


@asynccontextmanager
async def lifespan(_: FastAPI):
    Base.metadata.create_all(engine)
    stop = threading.Event()
    if settings.run_worker_in_api:
        threading.Thread(target=worker.loop, args=(stop,), daemon=True).start()
    yield
    stop.set()


app = FastAPI(title="Yopdim API", lifespan=lifespan, root_path="/api" if not settings.dev_mode else "",
              docs_url="/docs" if settings.dev_mode else None, openapi_url="/openapi.json" if settings.dev_mode else None)


class ApiError(Exception):
    def __init__(self, status: int, code: str):
        self.status, self.code = status, code


@app.exception_handler(ApiError)
async def _api_error(_: Request, e: ApiError):
    return JSONResponse({"code": e.code}, e.status)


@app.exception_handler(AiError)
async def _ai_error(_: Request, e: AiError):
    return JSONResponse({"code": e.code}, 503)


@app.exception_handler(billing.BillingError)
async def _billing_error(_: Request, e: billing.BillingError):
    return JSONResponse({"code": e.code}, 402 if e.code == "no_credits" else 409)


@app.exception_handler(UploadError)
async def _upload_error(_: Request, e: UploadError):
    return JSONResponse({"code": e.code}, 422)


Db = Annotated[Session, Depends(get_db)]


def current_user(db: Db, authorization: Annotated[str, Header()] = "") -> User:
    try:
        data = unsign(authorization.removeprefix("Bearer "), "session")
    except AuthError as e:
        raise ApiError(401, "unauthorized") from e
    user = db.get(User, data["u"])
    if not user or user.telegram_id is None:
        raise ApiError(401, "unauthorized")
    if user.blocked:
        raise ApiError(403, "blocked")
    db.commit()
    return user


Me = Annotated[User, Depends(current_user)]


def admin_user(user: Me) -> User:
    if user.telegram_id not in settings.admin_ids:
        raise ApiError(403, "forbidden")
    return user


Admin = Annotated[User, Depends(admin_user)]


def limit(db: Session, user: User, name: str, count: int, window: timedelta) -> None:
    used = db.scalar(select(func.count()).select_from(Event).where(
        Event.user_id == user.id, Event.name == name, Event.created_at > now() - window))
    if used >= count:
        raise ApiError(429, "rate_limited")
    db.add(Event(user_id=user.id, name=name))


async def read_upload(file: UploadFile) -> bytes:
    data = await file.read(MAX_BYTES + 1)
    if len(data) > MAX_BYTES:
        raise UploadError("too_big")
    if not data:
        raise UploadError("bad_file")
    return data


# ── Sign-in ──────────────────────────────────────────────────────────────

class InitData(BaseModel):
    init_data: str = Field(max_length=8000)


class DevLogin(BaseModel):
    telegram_id: int = 1
    name: str = "Dilnoza Karimova"
    start: str | None = None


def session_for(db: Session, user: User) -> dict:
    db.commit()
    return {"token": sign({"p": "session", "u": user.id}, 12 * 3600)}


@app.post("/auth/telegram")
def auth_telegram(body: InitData, db: Db):
    try:
        u, start = verify_init_data(body.init_data)
    except AuthError as e:
        raise ApiError(401, "unauthorized") from e
    name = " ".join(x for x in (u.get("first_name"), u.get("last_name")) if x)
    return session_for(db, upsert_user(db, int(u["id"]), name, u.get("username"), u.get("language_code"), start))


@app.post("/auth/widget")
def auth_widget(body: dict[str, str | int], db: Db):
    try:
        u = verify_widget(body)
        uid = int(u["id"])
    except (AuthError, KeyError, ValueError) as e:
        raise ApiError(401, "unauthorized") from e
    name = " ".join(x for x in (u.get("first_name"), u.get("last_name")) if x)
    return session_for(db, upsert_user(db, uid, name, u.get("username"), None, None))


if settings.dev_mode:
    @app.post("/auth/dev")
    def auth_dev(body: DevLogin, request: Request, db: Db):
        if request.client.host not in ("127.0.0.1", "::1", "testclient"):
            raise ApiError(403, "forbidden")
        return session_for(db, upsert_user(db, body.telegram_id, body.name, None, "uz", body.start))


@app.get("/config")
def config():
    return {"bot": settings.bot_username, "dev": settings.dev_mode, "themes": THEMES, "pdf": bool(build.soffice()),
            "packages": [{"id": k, **v} for k, v in billing.PACKAGES.items()]}


@app.get("/health")
def health(db: Db):
    db.execute(select(1))
    return {"ok": True}


# ── Profile ──────────────────────────────────────────────────────────────

class ProfileIn(BaseModel):
    lang: Literal["uz", "ru"] | None = None
    profile: dict[Literal["full_name", "university", "faculty", "group", "teacher", "city"],
                  Annotated[str, Field(max_length=120)]] | None = None


@app.get("/me")
def me(user: Me, db: Db):
    return {"id": user.id, "name": user.name, "username": user.username, "lang": user.lang, "profile": user.profile,
            "credits": billing.balances(db, user.id), "admin": user.telegram_id in settings.admin_ids,
            "invite": f"https://t.me/{settings.bot_username}?start=ref_{user.id}"}


@app.patch("/me")
def patch_me(body: ProfileIn, user: Me, db: Db):
    if body.lang:
        user.lang = body.lang
    if body.profile is not None:
        user.profile = {k: v.strip() for k, v in body.profile.items() if v.strip()}
        for pid in db.scalars(select(Project.id).where(Project.user_id == user.id)):
            drop_files(pid)
    db.commit()
    return me(user, db)


@app.delete("/me", status_code=204)
def delete_me(user: Me, db: Db):
    if db.scalar(select(Order.id).where(Order.user_id == user.id, Order.status == "review").limit(1)):
        raise ApiError(409, "order_in_review")
    for pid in db.scalars(select(Project.id).where(Project.user_id == user.id)).all():
        drop_files(pid)
    db.execute(delete(Project).where(Project.user_id == user.id))
    user.telegram_id, user.name, user.username, user.profile = None, "", None, {}
    db.commit()


# ── Projects ─────────────────────────────────────────────────────────────

class ProjectIn(BaseModel):
    kind: Literal["deck", "defense"] = "deck"
    topic: str = Field(min_length=5, max_length=200)
    lang: Literal["uz", "ru", "en"] = "uz"
    slides_count: Literal[8, 10, 12, 15, 20] = 10
    style: Literal["academic", "simple", "creative"] = "academic"
    extra: str = Field(default="", max_length=500)


class ProjectPatch(BaseModel):
    outline: list[Annotated[str, Field(min_length=1, max_length=150)]] | None = Field(default=None, min_length=5, max_length=22)
    theme: str | None = None
    rating: Literal[-1, 1] | None = None


def own(db: Session, user: User, pid: str) -> Project:
    p = db.get(Project, pid)
    if not p or p.user_id != user.id:
        raise ApiError(404, "not_found")
    return p


def view(p: Project, full: bool = True) -> dict:
    out = {k: getattr(p, k) for k in ("id", "kind", "topic", "lang", "slides_count", "style", "theme", "status",
                                      "error", "charge", "source_name", "created_at", "rating")}
    if full:
        out |= {"outline": p.outline, "slides": p.slides, "speech": p.speech, "qa": p.qa,
                "outline_left": 3 - p.outline_runs, "regens_left": 3 - p.regens}
    return out


@app.get("/projects")
def projects(user: Me, db: Db):
    rows = db.scalars(select(Project).where(Project.user_id == user.id).order_by(Project.created_at.desc()).limit(100))
    return [view(p, full=False) for p in rows]


@app.post("/projects", status_code=201)
def create_project(body: ProjectIn, user: Me, db: Db):
    limit(db, user, "project", 30, timedelta(days=1))
    data = body.model_dump()
    data["topic"] = " ".join(data["topic"].split())
    if len(data["topic"]) < 5:
        raise ApiError(422, "topic_short")
    p = Project(user_id=user.id, **data)
    db.add(p)
    db.commit()
    return view(p)


@app.get("/projects/{pid}")
def get_project(pid: str, user: Me, db: Db):
    return view(own(db, user, pid))


@app.delete("/projects/{pid}", status_code=204)
def delete_project(pid: str, user: Me, db: Db):
    p = own(db, user, pid)
    if p.status in ("queued", "generating"):
        raise ApiError(409, "in_progress")
    drop_files(pid)
    db.delete(p)
    db.commit()


@app.post("/projects/{pid}/source")
async def upload_source(pid: str, user: Me, db: Db, file: Annotated[UploadFile, File()]):
    p = own(db, user, pid)
    if p.kind != "defense" or p.status not in ("draft", "failed"):
        raise ApiError(409, "wrong_state")
    p.source_text = extract_text(await read_upload(file))
    p.source_name = (file.filename or "file")[:200]
    db.commit()
    return view(p)


@app.post("/projects/{pid}/outline")
def outline(pid: str, user: Me, db: Db):
    p = own(db, user, pid)
    if p.status not in ("draft", "failed"):
        raise ApiError(409, "wrong_state")
    if p.kind == "defense":
        if not p.source_text:
            raise ApiError(422, "no_source")
        if billing.balances(db, user.id)["defense"] <= 0:
            raise billing.BillingError("no_credits")
    if p.outline_runs >= 3:
        raise ApiError(429, "outline_limit")
    limit(db, user, "outline", 10, timedelta(days=1))
    p.outline_runs += 1
    db.commit()  # do not hold a transaction while the model writes
    try:
        titles = [t.strip()[:150] for t in get_provider().outline(worker.as_dict(p)) if t.strip()]
        if not 5 <= len(titles) <= 22:
            raise AiError("ai_bad_output")
    except AiError:
        p.outline_runs -= 1
        db.commit()
        raise
    p.outline = titles
    db.commit()
    return view(p)


@app.patch("/projects/{pid}")
def patch_project(pid: str, body: ProjectPatch, user: Me, db: Db):
    p = own(db, user, pid)
    if body.outline is not None:
        if p.status not in ("draft", "failed"):
            raise ApiError(409, "wrong_state")
        if len(body.outline) > p.slides_count + 2:
            raise ApiError(422, "too_many_slides")
        p.outline = body.outline
    if body.theme is not None:
        theme = BY_ID.get(body.theme)
        if not theme:
            raise ApiError(422, "bad_theme")
        if theme["premium"] and (p.charge == "free" or not has_paid(db, user, p)):
            raise ApiError(402, "premium_theme")
        p.theme = body.theme
        drop_files(pid)
    if body.rating is not None:
        p.rating = body.rating
    db.commit()
    return view(p)


def has_paid(db: Session, user: User, p: Project) -> bool:
    if p.status in ("ready", "queued", "generating"):
        return p.charge in ("deck", "defense")
    c = billing.balances(db, user.id)
    return c["deck"] > 0 or c["defense"] > 0


@app.post("/projects/{pid}/generate")
def generate(pid: str, user: Me, db: Db):
    p = own(db, user, pid)
    if p.status in ("queued", "generating", "ready"):
        return view(p)  # a repeated tap must not charge twice
    if not p.outline:
        raise ApiError(409, "no_outline")
    get_provider()
    claimed = db.execute(update(Project).where(Project.id == pid, Project.status.in_(("draft", "failed")))
                         .values(status="queued", error=None, started_at=now()))
    if claimed.rowcount == 1:
        db.refresh(p)
        wants_premium = BY_ID[p.theme]["premium"]
        if billing.reserve(db, user, p) == "free" and wants_premium:
            db.rollback()
            raise ApiError(402, "premium_theme")
    db.commit()
    db.refresh(p)
    return view(p)


@app.patch("/projects/{pid}/slides/{index}")
def edit_slide(pid: str, index: int, body: Slide, user: Me, db: Db):
    p = own(db, user, pid)
    if p.status != "ready" or not 0 <= index < len(p.slides):
        raise ApiError(409, "wrong_state")
    if not body.title.strip():
        raise ApiError(422, "empty_title")
    p.slides = [*p.slides[:index], worker.tidy(body), *p.slides[index + 1:]]
    drop_files(pid)
    db.commit()
    return view(p)


@app.post("/projects/{pid}/slides/{index}/regenerate")
def regenerate(pid: str, index: int, user: Me, db: Db):
    p = own(db, user, pid)
    if p.status != "ready" or not 0 <= index < len(p.slides) or p.slides[index]["layout"] in ("title", "references"):
        raise ApiError(409, "wrong_state")
    got = db.execute(update(Project).where(Project.id == pid, Project.regens < 3).values(regens=Project.regens + 1))
    db.commit()
    if got.rowcount != 1:
        raise ApiError(429, "regen_limit")
    db.refresh(p)
    data = worker.as_dict(p)
    db.commit()
    try:
        fresh = worker.tidy(get_provider().slide(data, index))
    except AiError:
        db.execute(update(Project).where(Project.id == pid).values(regens=Project.regens - 1))
        db.commit()
        raise
    db.refresh(p)
    p.slides = [*p.slides[:index], fresh, *p.slides[index + 1:]]
    drop_files(pid)
    db.commit()
    return view(p)


# ── Files ────────────────────────────────────────────────────────────────

MIME = {"pptx": "application/vnd.openxmlformats-officedocument.presentationml.presentation", "pdf": "application/pdf",
        "docx": "application/vnd.openxmlformats-officedocument.wordprocessingml.document"}


def drop_files(pid: str) -> None:
    for ext in MIME:
        (settings.data_dir / "files" / f"{pid}.{ext}").unlink(missing_ok=True)


def make_file(p: Project, user: User, ext: str) -> bytes:
    path = settings.data_dir / "files" / f"{p.id}.{ext}"
    if path.exists():
        return path.read_bytes()
    if ext == "docx":
        data = build.build_docx(p.topic, p.lang, p.speech, p.qa)
    elif ext == "pdf":
        if not build.soffice():
            raise ApiError(503, "pdf_unavailable")
        data = build.to_pdf(make_file(p, user, "pptx"))
    else:
        notes = {x["slide"]: x["text"] for x in p.speech}
        data = build.build_pptx(p.slides, p.theme, user.profile, p.charge == "free", notes)
    path.parent.mkdir(exist_ok=True)
    path.write_bytes(data)
    return data


def ready_file(db: Session, user: User, pid: str, ext: str) -> tuple[Project, str]:
    p = own(db, user, pid)
    if ext not in MIME or p.status != "ready" or (ext == "docx" and not p.qa):
        raise ApiError(404, "not_found")
    safe = "".join(c if c.isalnum() or c in " -_" else "" for c in p.topic).strip()[:60] or "Yopdim"
    return p, f"{safe}.{ext}"


@app.post("/projects/{pid}/files/{ext}/link")
def file_link(pid: str, ext: str, user: Me, db: Db):
    p, name = ready_file(db, user, pid, ext)
    make_file(p, user, ext)
    return {"url": f"/files/{sign({'p': 'file', 'id': pid, 'x': ext, 'u': user.id}, 600)}", "name": name}


@app.post("/projects/{pid}/files/{ext}/send")
def file_send(pid: str, ext: str, user: Me, db: Db):
    p, name = ready_file(db, user, pid, ext)
    limit(db, user, "send_file", 30, timedelta(hours=1))
    db.commit()
    if not telegram.send_file(user, name, make_file(p, user, ext)):
        raise ApiError(503, "send_failed")
    return {"ok": True}


@app.get("/files/{token}")
def download(token: str, db: Db):
    try:
        t = unsign(token, "file")
    except AuthError as e:
        raise HTTPException(404) from e
    user = db.get(User, t["u"])
    p, name = ready_file(db, user, t["id"], t["x"])
    return Response(make_file(p, user, t["x"]), media_type=MIME[t["x"]], headers={
        "Content-Disposition": f"attachment; filename*=UTF-8''{quote(name)}", "Cache-Control": "private, no-store"})


# ── Orders ───────────────────────────────────────────────────────────────

class OrderIn(BaseModel):
    package: Literal["one", "five", "defense"]
    method: Literal["card", "stars"]


def order_view(o: Order) -> dict:
    out = {k: getattr(o, k) for k in ("id", "package", "credits", "method", "amount", "status", "reject_reason",
                                      "created_at", "expires_at")}
    if o.method == "card" and o.status in ("created", "rejected"):
        out |= {"card_number": settings.card_number, "card_holder": settings.card_holder}
    return out


def own_order(db: Session, user: User, oid: int) -> Order:
    o = db.get(Order, oid)
    if not o or o.user_id != user.id:
        raise ApiError(404, "not_found")
    return o


@app.get("/orders")
def orders(user: Me, db: Db):
    return [order_view(o) for o in db.scalars(
        select(Order).where(Order.user_id == user.id).order_by(Order.id.desc()).limit(50))]


@app.post("/orders", status_code=201)
def create_order(body: OrderIn, user: Me, db: Db):
    limit(db, user, "order", 20, timedelta(days=1))
    o = billing.create_order(db, user, body.package, body.method)
    db.commit()
    out = order_view(o)
    if body.method == "stars":
        titles = {"one": "1 ta taqdimot", "five": "5 ta taqdimot", "defense": "Himoya to‘plami"}
        link = telegram.stars_link(o, titles[o.package])
        if not link:
            raise ApiError(503, "stars_unavailable")
        out["invoice"] = link
    return out


@app.get("/orders/{oid}")
def get_order(oid: int, user: Me, db: Db):
    return order_view(own_order(db, user, oid))


@app.post("/orders/{oid}/receipt")
async def upload_receipt(oid: int, user: Me, db: Db, file: Annotated[UploadFile, File()]):
    o = own_order(db, user, oid)
    if o.method != "card":
        raise ApiError(409, "order_closed")
    limit(db, user, "receipt", 10, timedelta(hours=1))
    data = await read_upload(file)
    name = f"{oid}-{secrets.token_hex(8)}.{receipt_type(data)}"
    folder = settings.data_dir / "receipts"
    folder.mkdir(exist_ok=True)
    billing.attach_receipt(db, o, data, name)
    (folder / name).write_bytes(data)
    db.commit()
    db.refresh(o)
    return order_view(o)


# ── Admin ────────────────────────────────────────────────────────────────

class RejectIn(BaseModel):
    reason: Literal["not_received", "wrong_amount", "unreadable", "other"]


@app.get("/admin/stats")
def stats(_: Admin, db: Db):
    day = now().replace(hour=0, minute=0, second=0, microsecond=0)

    def block(since):
        ev = dict(db.execute(select(Event.name, func.count()).where(
            Event.created_at >= since, Event.name.in_(("signup", "ready", "failed"))).group_by(Event.name)).all())
        paid = db.execute(select(func.count(), func.coalesce(func.sum(Order.amount), 0), func.count(Order.user_id.distinct())).where(
            Order.status == "approved", Order.method == "card", Order.reviewed_at >= since)).one()
        ai = db.scalar(select(func.coalesce(func.sum(AiUsage.cost_usd), 0.0)).where(AiUsage.created_at >= since))
        return {"signups": ev.get("signup", 0), "ready": ev.get("ready", 0), "failed": ev.get("failed", 0),
                "payments": paid[0], "revenue": int(paid[1]), "payers": paid[2], "ai_usd": round(ai, 3)}

    src = db.execute(select(func.coalesce(User.source, "direct"), func.count()).group_by(User.source)
                     .order_by(func.count().desc()).limit(20)).all()
    return {"today": block(day), "month": block(day - timedelta(days=30)), "sources": [{"name": a, "users": b} for a, b in src]}


@app.get("/admin/orders")
def admin_orders(_: Admin, db: Db):
    rows = db.execute(select(Order, User).join(User, User.id == Order.user_id).where(Order.status == "review")
                      .order_by(Order.id)).all()
    return [{"id": o.id, "package": o.package, "amount": o.amount, "seen_before": o.receipt_seen_before,
             "created_at": o.created_at, "user": u.name, "username": u.username,
             "receipt": f"/admin/receipts/{sign({'p': 'receipt', 'o': o.id}, 900)}"} for o, u in rows]


@app.get("/admin/receipts/{token}")
def receipt_file(token: str, db: Db):
    try:
        o = db.get(Order, unsign(token, "receipt")["o"])
    except AuthError as e:
        raise HTTPException(404) from e
    if not o or not o.receipt_file:
        raise HTTPException(404)
    return FileResponse(settings.data_dir / "receipts" / o.receipt_file, headers={
        "Cache-Control": "private, no-store", "X-Content-Type-Options": "nosniff"})


@app.post("/admin/orders/{oid}/approve")
def admin_approve(oid: int, admin: Admin, db: Db):
    o = billing.approve(db, oid, admin.telegram_id)
    db.commit()
    if not o:
        raise ApiError(409, "already_reviewed")
    telegram.notify(db.get(User, o.user_id), "approved", button=True, n=o.credits)
    return {"ok": True}


@app.post("/admin/orders/{oid}/reject")
def admin_reject(oid: int, body: RejectIn, admin: Admin, db: Db):
    o = billing.reject(db, oid, admin.telegram_id, body.reason)
    db.commit()
    if not o:
        raise ApiError(409, "already_reviewed")
    telegram.notify(db.get(User, o.user_id), "rejected", button=True, reason=body.reason)
    return {"ok": True}
