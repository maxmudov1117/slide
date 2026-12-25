from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

ROOT = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=ROOT / ".env", extra="ignore")

    dev_mode: bool = False
    secret_key: str = ""
    database_url: str = f"sqlite:///{ROOT / 'data' / 'yopdim.db'}"
    data_dir: Path = ROOT / "data"

    bot_token: str = ""
    bot_username: str = "yopdimbot"
    webapp_url: str = "http://localhost:5173"
    admin_telegram_ids: str = ""

    card_number: str = ""
    card_holder: str = ""

    anthropic_api_key: str = ""
    ai_model_free: str = "claude-haiku-5-5"
    ai_model_paid: str = "claude-sonnet-5-6"
    ai_daily_budget_usd: float = 5.0

    run_worker_in_api: bool = False

    @property
    def admin_ids(self) -> set[int]:
        return {int(x) for x in self.admin_telegram_ids.replace(" ", "").split(",") if x}

    def check(self) -> None:
        if self.dev_mode:
            self.secret_key = self.secret_key or "dev-only-secret"
            return
        if len(self.secret_key) < 32 or self.secret_key.startswith("change-me"):
            raise RuntimeError("SECRET_KEY must be a random string of at least 32 characters")
        if not self.bot_token:
            raise RuntimeError("BOT_TOKEN is required")


@lru_cache
def get_settings() -> Settings:
    s = Settings()
    s.check()
    s.data_dir.mkdir(parents=True, exist_ok=True)
    return s
