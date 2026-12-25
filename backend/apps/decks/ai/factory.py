from django.conf import settings

from .base import AiError, Provider


def get_provider() -> Provider:
    if settings.AI_PROVIDER == "gemini":
        from .gemini import GeminiProvider

        return GeminiProvider(settings.GEMINI_API_KEY, settings.GEMINI_MODELS)
    if settings.AI_PROVIDER == "demo" and settings.TEST_MODE:
        from .demo import DemoProvider

        return DemoProvider()
    raise AiError("unavailable", f"unknown provider {settings.AI_PROVIDER}")
