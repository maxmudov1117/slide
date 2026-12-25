import os
import tempfile

_d = tempfile.mkdtemp()
os.environ.update(DEV_MODE="true", DATABASE_URL=f"sqlite:///{_d}/t.db", DATA_DIR=_d, BOT_TOKEN="", ANTHROPIC_API_KEY="",
                  ADMIN_TELEGRAM_IDS="900", CARD_NUMBER="0000 0000 0000 0000", CARD_HOLDER="TEST", RUN_WORKER_IN_API="false")

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from app.db import Base, engine  # noqa: E402
from app.main import app  # noqa: E402


@pytest.fixture
def api():
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)
    with TestClient(app) as c:
        yield c


@pytest.fixture
def login(api):
    def go(tid, start=None):
        r = api.post("/auth/dev", json={"telegram_id": tid, "name": f"U{tid}", "start": start})
        return {"Authorization": "Bearer " + r.json()["token"]}
    return go
