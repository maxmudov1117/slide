"""Every error leaves the API as {code, message, fields}."""

import logging

from django.core.exceptions import PermissionDenied
from django.http import Http404
from rest_framework import exceptions
from rest_framework.response import Response

log = logging.getLogger(__name__)

MESSAGES = {
    "validation_error": "Maydonlarni tekshiring", "auth_invalid": "Kirish yaroqsiz, ilovani qayta oching", "user_blocked": "Hisob bloklangan",
    "not_found": "Topilmadi", "invalid_transition": "Buyurtma holati bu amalga ruxsat bermaydi", "too_many_pending": "3 ta to‘lov kutayotgan buyurtma bor",
    "outline_limit": "Bugungi reja limiti tugadi", "regenerate_limit": "Bu rejani 3 martadan ko‘p qayta tuzib bo‘lmaydi",
    "rewrite_limit": "Bepul qayta yozish tugagan yoki muddati o‘tgan",
    "limit_exceeded": "Obunada slayd yetmaydi", "too_many_queued": "3 ta buyurtma tayyorlanmoqda, biri tugashini kuting", "period_already_scheduled": "Keyingi davr allaqachon olingan",
    "low_balance": "Balansda pul yetarli emas", "balance_left": "Balansda pul bor, avval uni qaytarib oling",
    "ai_unavailable": "Xizmat vaqtincha javob bermayapti", "rate_limited": "So‘rovlar juda ko‘p, biroz kuting", "file_expired": "Faylni saqlash muddati tugagan",
}
STATUS = {"invalid_transition": 409, "too_many_pending": 409, "low_balance": 409, "limit_exceeded": 409, "rewrite_limit": 409, "too_many_queued": 409, "period_already_scheduled": 409, "balance_left": 409, "outline_limit": 429, "regenerate_limit": 429, "ai_unavailable": 503,
          "user_blocked": 403, "not_found": 404, "auth_invalid": 401, "file_expired": 404}


class ApiError(Exception):
    def __init__(self, code: str):
        self.code, self.status = code, STATUS[code]
        super().__init__(code)


def body(code: str, fields=None) -> dict:
    return {"code": code, "message": MESSAGES[code], "fields": fields or {}}


def handler(exc, context):
    if isinstance(exc, ApiError):
        return Response(body(exc.code), exc.status)
    if isinstance(exc, exceptions.ValidationError):
        detail = exc.detail if isinstance(exc.detail, dict) else {"non_field_errors": exc.detail}
        return Response(body("validation_error", detail), 400)
    if isinstance(exc, exceptions.ParseError | exceptions.UnsupportedMediaType):
        return Response(body("validation_error"), 400)
    if isinstance(exc, exceptions.NotAuthenticated | exceptions.AuthenticationFailed):
        return Response(body("auth_invalid"), 401)
    if isinstance(exc, exceptions.PermissionDenied | PermissionDenied):
        return Response(body("user_blocked"), 403)
    if isinstance(exc, Http404 | exceptions.NotFound):
        return Response(body("not_found"), 404)
    if isinstance(exc, exceptions.Throttled):
        return Response(body("rate_limited"), 429, headers={"Retry-After": str(int(exc.wait or 1))})
    if isinstance(exc, exceptions.MethodNotAllowed):
        return Response(body("invalid_transition"), 405)
    return None
