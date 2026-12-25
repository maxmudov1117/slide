"""Gemini through the Interactions API (google-genai). Docs: https://ai.google.dev/gemini-api/docs/structured-output"""

import logging
import time

from google import genai
from google.genai import types
from google.genai._interactions import APIError, APIStatusError, APITimeoutError  # the Interactions API has its own error classes

from .base import AiError, Usage

log = logging.getLogger(__name__)
TIMEOUT = 100  # seconds for one answer
ROUNDS, PAUSE = 2, 5  # all the models of a task are tried twice, with a pause in between


def gemini_schema(node):
    """Pydantic schema -> the subset Gemini enforces: anyOf instead of oneOf, enum instead of const, no discriminator."""
    if isinstance(node, list):
        return [gemini_schema(x) for x in node]
    if not isinstance(node, dict):
        return node
    out = {}
    for k, v in node.items():
        if k == "discriminator":
            continue
        if k == "const":
            out["enum"] = [v]
        else:
            out["anyOf" if k == "oneOf" else k] = gemini_schema(v)
    if "maxLength" in node:  # Gemini ignores length limits, so say them in words
        out["description"] = f"At most {node['maxLength'] * 85 // 100} characters."  # and a little less, because models count badly
    return out


class GeminiProvider:
    """Every task has one or more models, "first,second": when the first is overloaded, the next one answers at once."""

    def __init__(self, api_key: str, models: dict[str, str], client=None):
        if not api_key and client is None:
            raise AiError("unavailable", "GEMINI_API_KEY is not set")
        self.models = models
        self.client = client or genai.Client(api_key=api_key, http_options=types.HttpOptions(retry_options=types.HttpRetryOptions(attempts=1)))

    def ask(self, *, task, system, prompt, schema):
        models, form = [m.strip() for m in self.models[task].split(",") if m.strip()], gemini_schema(schema)
        for n in range(ROUNDS):
            if n:
                time.sleep(PAUSE)
            for model in models:
                try:
                    return self._once(model, system, prompt, form)
                except AiError as e:
                    if e.kind != "busy":
                        raise
        raise AiError("busy", ", ".join(models))

    def _once(self, model, system, prompt, form):
        try:
            r = self.client.interactions.create(
                model=model, system_instruction=system, input=prompt, store=False, timeout=TIMEOUT, generation_config={"thinking_level": "low"},
                response_format={"type": "text", "mime_type": "application/json", "schema": form})
        except APITimeoutError as e:
            log.warning("%s: no answer in %s s", model, TIMEOUT)
            raise AiError("busy", "timeout") from e
        except APIStatusError as e:
            log.warning("%s: status %s", model, e.status_code)  # the message may repeat the student's text
            raise AiError("busy" if e.status_code == 429 or e.status_code >= 500 else "unavailable", str(e.status_code)) from e
        except APIError as e:
            log.error("gemini connection: %s", type(e).__name__)
            raise AiError("unavailable", type(e).__name__) from e
        text = r.output_text
        if not text:
            raise AiError("refused", str(getattr(r, "status", "")))
        u = r.usage
        return text, Usage(model, getattr(u, "total_input_tokens", 0) or 0,
                           (getattr(u, "total_output_tokens", 0) or 0) + (getattr(u, "total_thought_tokens", 0) or 0))
