"""One settings file; everything that differs between machines comes from the environment."""

import os
from pathlib import Path

from celery.schedules import crontab

BASE_DIR = Path(__file__).resolve().parent.parent


def flag(name: str, default: bool = False) -> bool:
    return os.environ.get(name, str(default)).lower() in ("1", "true", "yes")


def items(name: str) -> list[str]:
    return [x.strip() for x in os.environ.get(name, "").split(",") if x.strip()]


# Test mode: browser sign-in without Telegram, demo AI text and "I am the admin" buttons. Never on a public server.
TEST_MODE = flag("TEST_MODE")
DEBUG = False
SECRET_KEY = os.environ.get("DJANGO_SECRET_KEY", "test-mode-only-secret-key-0123456789" if TEST_MODE else "")
if not TEST_MODE and len(SECRET_KEY) < 32:
    raise RuntimeError("DJANGO_SECRET_KEY must have at least 32 characters")
ALLOWED_HOSTS = [*items("ALLOWED_HOSTS"), "127.0.0.1", *(["localhost", "web", "testserver"] if TEST_MODE else [])]  # 127.0.0.1: the health check
CSRF_TRUSTED_ORIGINS = items("CSRF_TRUSTED_ORIGINS")
SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
SESSION_COOKIE_SECURE = CSRF_COOKIE_SECURE = not TEST_MODE

INSTALLED_APPS = [
    "apps.panel.apps.PanelConfig", "apps.panel.apps.PanelAdminConfig", "django.contrib.auth", "django.contrib.contenttypes", "django.contrib.sessions",
    "django.contrib.messages", "django.contrib.staticfiles", "django.contrib.postgres", "django_otp", "django_otp.plugins.otp_totp",
    "rest_framework", "drf_spectacular", "apps.accounts", "apps.catalog", "apps.orders", "apps.decks", "apps.bots",
]
MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware", "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware", "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware", "django_otp.middleware.OTPMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware", "django.middleware.clickjacking.XFrameOptionsMiddleware",
]
TEMPLATES = [{
    "BACKEND": "django.template.backends.django.DjangoTemplates", "APP_DIRS": True,
    "OPTIONS": {"context_processors": ["django.template.context_processors.request", "django.contrib.auth.context_processors.auth",
                                       "django.contrib.messages.context_processors.messages"]},
}]
ROOT_URLCONF = "config.urls"
WSGI_APPLICATION = "config.wsgi.application"
ADMIN_URL = os.environ.get("ADMIN_URL", "boshqaruv/")
ADMIN_OTP = flag("ADMIN_OTP", not TEST_MODE)

DATABASES = {"default": {
    "ENGINE": "django.db.backends.postgresql", "NAME": os.environ.get("POSTGRES_DB", "yopdim"), "USER": os.environ.get("POSTGRES_USER", "yopdim"),
    "PASSWORD": os.environ.get("POSTGRES_PASSWORD", "yopdim"), "HOST": os.environ.get("POSTGRES_HOST", "postgres"),
    "PORT": os.environ.get("POSTGRES_PORT", "5432"), "CONN_MAX_AGE": 60, "CONN_HEALTH_CHECKS": True,
}}
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"
REDIS_URL = os.environ.get("REDIS_URL", "redis://redis:6379/0")
CACHES = {"default": {"BACKEND": "django.core.cache.backends.redis.RedisCache", "LOCATION": REDIS_URL}}

USE_TZ = True
TIME_ZONE = "Asia/Tashkent"
LANGUAGE_CODE = "uz"
STATIC_URL = "/static/"
STATIC_ROOT = BASE_DIR / "static"
MEDIA_ROOT = Path(os.environ.get("MEDIA_ROOT", BASE_DIR / "media"))
THEMES_DIR = BASE_DIR / "themes"

REST_FRAMEWORK = {
    "DEFAULT_AUTHENTICATION_CLASSES": ["apps.accounts.auth.CustomerAuthentication"],
    "DEFAULT_PERMISSION_CLASSES": ["apps.accounts.auth.IsCustomer"],
    "DEFAULT_RENDERER_CLASSES": ["rest_framework.renderers.JSONRenderer"],
    "DEFAULT_THROTTLE_CLASSES": ["apps.accounts.auth.CustomerThrottle"],
    "DEFAULT_THROTTLE_RATES": {"customer": "60/min", "auth": "20/min"},
    "DEFAULT_SCHEMA_CLASS": "drf_spectacular.openapi.AutoSchema",
    "EXCEPTION_HANDLER": "apps.accounts.errors.handler",
    "UNAUTHENTICATED_USER": None,
    "NUM_PROXIES": int(os.environ.get("NUM_PROXIES", "1")),  # how many of our own proxies are in front; a client cannot fake its address
}
SPECTACULAR_SETTINGS = {"TITLE": "Yopdim API", "VERSION": "1.0", "SERVE_PERMISSIONS": ["rest_framework.permissions.AllowAny"]}

CELERY_BROKER_URL = REDIS_URL
CELERY_TASK_IGNORE_RESULT = True
CELERY_TASK_ACKS_LATE = True
CELERY_TASK_REJECT_ON_WORKER_LOST = True
CELERY_WORKER_PREFETCH_MULTIPLIER = 1
CELERY_BROKER_CONNECTION_RETRY_ON_STARTUP = True
CELERY_BROKER_TRANSPORT_OPTIONS = {"visibility_timeout": 1800}  # longer than any task, so nothing runs twice at once
CELERY_TASK_DEFAULT_QUEUE = "notify"
CELERY_TASK_ROUTES = {
    "apps.orders.tasks.generate_outline": {"queue": "outline"}, "apps.orders.tasks.generate_deck": {"queue": "slides"},
    "apps.orders.tasks.generate_work": {"queue": "works"}, "apps.orders.tasks.find_sources": {"queue": "outline"}, "apps.orders.tasks.read_material": {"queue": "convert"}, "apps.orders.tasks.convert_pdf": {"queue": "convert"},
}
CELERY_TIMEZONE = TIME_ZONE
CELERY_BEAT_SCHEDULE = {
    "expire-orders": {"task": "apps.orders.tasks.expire_orders", "schedule": 600},
    "rotate-subscriptions": {"task": "apps.orders.tasks.rotate_subscriptions", "schedule": 60},
    "remind-subscribers": {"task": "apps.orders.tasks.remind_subscribers", "schedule": 900},
    "remind-pending": {"task": "apps.orders.tasks.remind_pending", "schedule": 300},
    "rescue-stuck": {"task": "apps.orders.tasks.rescue_stuck", "schedule": 60},
    "watch": {"task": "apps.orders.tasks.watch", "schedule": 300},
    "delete-old-files": {"task": "apps.orders.tasks.delete_old_files", "schedule": crontab(hour=4, minute=0)},
}

CUSTOMER_BOT_TOKEN = os.environ.get("CUSTOMER_BOT_TOKEN", "")
ADMIN_BOT_TOKEN = os.environ.get("ADMIN_BOT_TOKEN", "")
WEBHOOK_SECRET = os.environ.get("WEBHOOK_SECRET", "")
MINIAPP_URL = os.environ.get("MINIAPP_URL", "http://localhost:5190")
PUBLIC_URL = os.environ.get("PUBLIC_URL", "")  # https address for Telegram webhooks

AI_PROVIDER = os.environ.get("AI_PROVIDER", "demo" if TEST_MODE else "gemini")
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "")
GEMINI_MODELS = {
    "outline": os.environ.get("GEMINI_MODEL_OUTLINE", "gemini-3.5-flash-lite,gemini-helium"),
    "content": os.environ.get("GEMINI_MODEL_CONTENT", "gemini-helium,gemini-4-hydrogen,gemini-3.5-flash-lite"),
}
AI_PRICES = {  # USD per million tokens: input, output (aistudio.google.com/docs/pricing, 2026-12-24)
    "gemini-3.5-flash-lite": (0.30, 2.50), "gemini-helium": (1.50, 7.50), "gemini-4-hydrogen": (1.50, 7.50), "gemini-4-neon": (3.0, 15.0), "demo": (0.0, 0.0),
}

LOGGING = {
    "version": 1, "disable_existing_loggers": False,
    "formatters": {"line": {"format": "{asctime} {levelname} {name} {message}", "style": "{"}},
    "handlers": {"console": {"class": "logging.StreamHandler", "formatter": "line"}},
    "root": {"handlers": ["console"], "level": "INFO"},
    "loggers": {"httpx": {"level": "WARNING"}, "httpx2": {"level": "WARNING"}},  # request lines contain the bot token
}
