import uuid
from datetime import UTC, datetime

from sqlalchemy import JSON, BigInteger, Boolean, DateTime, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy.types import TypeDecorator

from .db import Base


def now() -> datetime:
    return datetime.now(UTC)


def new_id() -> str:
    return uuid.uuid4().hex


class UTCDateTime(TypeDecorator):
    """SQLite drops time zones; always hand back aware UTC values."""

    impl = DateTime(timezone=True)
    cache_ok = True

    def process_result_value(self, value, dialect):
        return value.replace(tzinfo=UTC) if value is not None and value.tzinfo is None else value


class User(Base):
    __tablename__ = "users"
    id: Mapped[str] = mapped_column(String(32), primary_key=True, default=new_id)
    # The hash outlives account deletion so the free deck cannot be claimed twice.
    tg_hash: Mapped[str] = mapped_column(String(64), unique=True)
    telegram_id: Mapped[int | None] = mapped_column(BigInteger, unique=True, nullable=True)
    name: Mapped[str] = mapped_column(String(200), default="")
    username: Mapped[str | None] = mapped_column(String(64), nullable=True)
    lang: Mapped[str] = mapped_column(String(2), default="uz")
    profile: Mapped[dict] = mapped_column(JSON, default=dict)
    source: Mapped[str | None] = mapped_column(String(64), nullable=True)
    referred_by: Mapped[str | None] = mapped_column(String(32), nullable=True)
    blocked: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[datetime] = mapped_column(UTCDateTime, default=now)


class Project(Base):
    __tablename__ = "projects"
    id: Mapped[str] = mapped_column(String(32), primary_key=True, default=new_id)
    user_id: Mapped[str] = mapped_column(ForeignKey("users.id"), index=True)
    kind: Mapped[str] = mapped_column(String(10), default="deck")  # deck | defense
    topic: Mapped[str] = mapped_column(String(200))
    lang: Mapped[str] = mapped_column(String(2), default="uz")
    slides_count: Mapped[int] = mapped_column(Integer, default=10)
    style: Mapped[str] = mapped_column(String(20), default="academic")
    extra: Mapped[str] = mapped_column(String(500), default="")
    theme: Mapped[str] = mapped_column(String(20), default="klassik")
    source_name: Mapped[str | None] = mapped_column(String(200), nullable=True)
    source_text: Mapped[str | None] = mapped_column(Text, nullable=True)
    outline: Mapped[list] = mapped_column(JSON, default=list)
    outline_runs: Mapped[int] = mapped_column(Integer, default=0)
    slides: Mapped[list] = mapped_column(JSON, default=list)
    speech: Mapped[list] = mapped_column(JSON, default=list)
    qa: Mapped[list] = mapped_column(JSON, default=list)
    # draft | queued | generating | ready | failed
    status: Mapped[str] = mapped_column(String(12), default="draft", index=True)
    error: Mapped[str | None] = mapped_column(String(40), nullable=True)
    charge: Mapped[str | None] = mapped_column(String(10), nullable=True)  # free | deck | defense
    attempt: Mapped[int] = mapped_column(Integer, default=0)
    regens: Mapped[int] = mapped_column(Integer, default=0)
    rating: Mapped[int | None] = mapped_column(Integer, nullable=True)
    started_at: Mapped[datetime | None] = mapped_column(UTCDateTime, nullable=True)
    created_at: Mapped[datetime] = mapped_column(UTCDateTime, default=now)


class Ledger(Base):
    """Append-only credits. Balance is always the sum of deltas."""

    __tablename__ = "credit_ledger"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[str] = mapped_column(ForeignKey("users.id"), index=True)
    kind: Mapped[str] = mapped_column(String(10))  # free | deck | defense
    delta: Mapped[int] = mapped_column(Integer)
    ref: Mapped[str] = mapped_column(String(100), unique=True)
    created_at: Mapped[datetime] = mapped_column(UTCDateTime, default=now)


class Order(Base):
    __tablename__ = "orders"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[str] = mapped_column(ForeignKey("users.id"), index=True)
    package: Mapped[str] = mapped_column(String(20))
    kind: Mapped[str] = mapped_column(String(10))
    credits: Mapped[int] = mapped_column(Integer)
    method: Mapped[str] = mapped_column(String(10))  # card | stars
    amount: Mapped[int] = mapped_column(Integer)  # so'm for card, stars for stars
    # Equals amount while a card order is open: no two open orders share a sum.
    amount_lock: Mapped[int | None] = mapped_column(Integer, unique=True, nullable=True)
    # created | review | approved | rejected | expired
    status: Mapped[str] = mapped_column(String(10), default="created", index=True)
    receipt_file: Mapped[str | None] = mapped_column(String(100), nullable=True)
    receipt_hash: Mapped[str | None] = mapped_column(String(64), nullable=True, index=True)
    receipt_seen_before: Mapped[bool] = mapped_column(Boolean, default=False)
    admin_notified: Mapped[bool] = mapped_column(Boolean, default=False)
    reject_reason: Mapped[str | None] = mapped_column(String(20), nullable=True)
    external_id: Mapped[str | None] = mapped_column(String(200), nullable=True, unique=True)
    reviewed_by: Mapped[int | None] = mapped_column(BigInteger, nullable=True)
    reviewed_at: Mapped[datetime | None] = mapped_column(UTCDateTime, nullable=True)
    expires_at: Mapped[datetime] = mapped_column(UTCDateTime)
    created_at: Mapped[datetime] = mapped_column(UTCDateTime, default=now)


class AiUsage(Base):
    __tablename__ = "ai_usage"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    project_id: Mapped[str | None] = mapped_column(String(32), nullable=True)
    model: Mapped[str] = mapped_column(String(50))
    input_tokens: Mapped[int] = mapped_column(Integer)
    output_tokens: Mapped[int] = mapped_column(Integer)
    cost_usd: Mapped[float] = mapped_column(Float)
    created_at: Mapped[datetime] = mapped_column(UTCDateTime, default=now, index=True)


class Event(Base):
    __tablename__ = "events"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[str | None] = mapped_column(String(32), nullable=True, index=True)
    name: Mapped[str] = mapped_column(String(40), index=True)
    data: Mapped[dict] = mapped_column(JSON, default=dict)
    created_at: Mapped[datetime] = mapped_column(UTCDateTime, default=now, index=True)
