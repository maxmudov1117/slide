from sqlalchemy import select
from sqlalchemy.orm import Session

from .billing import add_credit
from .models import Event, User
from .security import tg_hash


def upsert_user(db: Session, telegram_id: int, name: str, username: str | None, lang: str | None, start: str | None) -> User:
    """Create on first contact, refresh the name later. Caller commits."""
    h = tg_hash(telegram_id)
    user = db.scalar(select(User).where(User.tg_hash == h))
    if user:
        user.telegram_id, user.name, user.username = telegram_id, name[:200], username
        return user
    user = User(tg_hash=h, telegram_id=telegram_id, name=name[:200], username=username,
                lang="ru" if (lang or "").startswith("ru") else "uz")
    if start and start.startswith("ref_"):
        inviter = db.get(User, start[4:36])
        if inviter:
            user.referred_by, user.source = inviter.id, "referral"
    elif start and start.startswith("src_"):
        user.source = start[4:64]
    db.add(user)
    db.flush()
    add_credit(db, user.id, "free", 1, f"signup:{user.id}")
    db.add(Event(user_id=user.id, name="signup", data={"source": user.source}))
    return user
