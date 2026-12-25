import pytest


@pytest.fixture(autouse=True)
def isolated(settings, tmp_path):
    """No Redis, no real folder, tasks run at once, bots have no token unless a test gives them one."""
    from django.core.cache import cache

    from apps.bots import client
    from config.celery import app

    settings.CACHES = {"default": {"BACKEND": "django.core.cache.backends.locmem.LocMemCache"}}
    settings.MEDIA_ROOT = tmp_path
    settings.CUSTOMER_BOT_TOKEN = settings.ADMIN_BOT_TOKEN = ""
    settings.AI_PROVIDER, settings.GEMINI_API_KEY = "demo", ""  # the developer's .env may hold a real, paid key
    client.customer_bot.cache_clear()
    client.admin_bot.cache_clear()
    app.conf.task_always_eager, app.conf.task_eager_propagates = True, True
    cache.clear()
    yield
    cache.clear()


@pytest.fixture(autouse=True)
def seeded(request):
    """Tests with real transactions empty every table afterwards, so prices and themes are put back first."""
    if request.node.get_closest_marker("django_db"):
        request.getfixturevalue("db" if not request.node.get_closest_marker("django_db").kwargs.get("transaction") else "transactional_db")
        from importlib import import_module

        from django.apps import apps

        import_module("apps.catalog.migrations.0002_first_prices_and_themes").fill(apps, None)
        import_module("apps.catalog.migrations.0008_thirty_themes").fill(apps, None)
        import_module("apps.catalog.migrations.0009_six_more_themes").fill(apps, None)
        import_module("apps.catalog.migrations.0010_photo_themes").fill(apps, None)
        import_module("apps.catalog.migrations.0004_work_price").fill(apps, None)
        import_module("apps.catalog.migrations.0006_long_works").widen(apps, None)
        import_module("apps.orders.migrations.0007_first_plans").fill(apps, None)


@pytest.fixture
def telegram(monkeypatch):
    from apps.bots.client import Bot
    from tests.kit import Telegram

    t = Telegram()
    monkeypatch.setattr(Bot, "call", lambda bot, method, **kw: t(bot, method, **kw))
    return t


@pytest.fixture
def quick(monkeypatch):
    """Demo AI without its pauses."""
    from apps.decks.ai import demo

    monkeypatch.setattr(demo.time, "sleep", lambda _: None)


@pytest.fixture
def no_convert(monkeypatch):
    """Skip LibreOffice where the test is about something else."""
    from apps.orders import generation

    monkeypatch.setattr(generation, "to_pdf", lambda data, **_: b"%PDF fake")
    monkeypatch.setattr(generation, "inspect", lambda pptx, pdf: [])
    monkeypatch.setattr(generation, "pictures", lambda pdf: [b"RIFF one", b"RIFF two"])


RECORD = {"title": ["TIJORAT BANKLARIDA KREDIT RISKLARINI <i>BOSHQARISH</i> &amp; tahlil"], "author": [{"family": "BOTIROV", "given": "Shohjahon Ali"}], "issued": {"date-parts": [[2024]]},
          "container-title": ["Young Scientists"], "volume": "4", "issue": "77", "page": "12-18", "DOI": "10.1/x"}


@pytest.fixture(autouse=True)
def crossref(monkeypatch):
    """No test goes to the network; every query finds six records."""
    from apps.works import sources

    asked = []

    class Web:
        def __init__(self, **kw): ...
        def __enter__(self):
            return self

        def __exit__(self, *_): ...
        def get(self, url, params):
            import httpx

            asked.append(params["query.bibliographic"])
            items = [{**RECORD, "title": [f"{RECORD['title'][0]} {len(asked)}-{i}"]} for i in range(6)]
            return httpx.Response(200, json={"message": {"items": items}}, request=httpx.Request("GET", url))

    monkeypatch.setattr(sources.httpx, "Client", Web)
    return asked
