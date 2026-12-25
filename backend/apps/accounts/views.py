from django.conf import settings
from drf_spectacular.utils import extend_schema, inline_serializer
from rest_framework import serializers
from rest_framework.generics import RetrieveUpdateDestroyAPIView
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from . import services
from .auth import AuthThrottle, check_init_data, issue_token
from .models import Customer, Profile, SiteSettings


class ProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = Profile
        fields = ["full_name", "university", "group"]


class MeSerializer(serializers.ModelSerializer):
    profile = ProfileSerializer(required=False)
    support = serializers.SerializerMethodField()
    has_free = serializers.SerializerMethodField()
    subscription = serializers.SerializerMethodField()
    plans_on = serializers.SerializerMethodField()

    class Meta:
        model = Customer
        fields = ["first_name", "username", "language", "can_write", "has_free", "balance", "subscription", "plans_on", "usage_reminders", "profile", "support"]
        read_only_fields = ["first_name", "username", "balance"]

    def get_has_free(self, user) -> bool:
        from apps.orders.services import has_free

        return has_free(user)

    def get_plans_on(self, _) -> bool:
        from apps.orders.subscriptions import enabled

        return enabled()

    def get_subscription(self, user) -> dict | None:
        from apps.orders.subscriptions import current

        s = current(user)
        return {"name": s.name, "remaining": s.remaining, "limit": s.limit, "ends_at": s.ends_at.isoformat(), "includes_premium": s.includes_premium} if s else None

    def get_support(self, _) -> dict:
        s = SiteSettings.load()
        return {"admin_username": s.admin_username, "work_start": f"{s.work_start:%H:%M}", "work_end": f"{s.work_end:%H:%M}", "test_mode": settings.TEST_MODE}

    def update(self, instance, data):
        profile = data.pop("profile", None)
        if profile is not None:
            Profile.objects.update_or_create(user=instance, defaults=profile)
            instance.refresh_from_db()
        return super().update(instance, data)


TOKEN = inline_serializer("Token", {"token": serializers.CharField()})


class TelegramAuthView(APIView):
    authentication_classes, throttle_classes = [], [AuthThrottle]

    def get_permissions(self):
        return [AllowAny()]

    @extend_schema(request=inline_serializer("InitData", {"init_data": serializers.CharField()}), responses=TOKEN)
    def post(self, request):
        customer = services.sign_in(check_init_data(str(request.data.get("init_data", ""))))
        return Response({"token": issue_token(customer)})


class TestLoginView(APIView):
    """Exists only in TEST_MODE: opens the app in a normal browser."""

    authentication_classes, throttle_classes = [], []

    def get_permissions(self):
        return [AllowAny()]

    @extend_schema(exclude=True)
    def post(self, request):
        uid = -abs(int(request.data.get("id", 1)))  # below zero, so that a real Telegram user is never written to
        customer = services.sign_in({"id": uid, "first_name": "Test", "language_code": request.data.get("language", "uz")})
        return Response({"token": issue_token(customer)})


class MeView(RetrieveUpdateDestroyAPIView):
    serializer_class = MeSerializer
    http_method_names = ["get", "patch", "delete"]

    def get_object(self):
        Profile.objects.get_or_create(user=self.request.user)
        return self.request.user

    def perform_destroy(self, instance):
        services.forget(instance)
