from drf_spectacular.utils import OpenApiParameter, extend_schema, inline_serializer
from rest_framework import serializers
from rest_framework.generics import ListAPIView
from rest_framework.response import Response
from rest_framework.views import APIView

from . import services
from .models import MAX_PAGES, MIN_SLIDES, Theme


class ThemeSerializer(serializers.ModelSerializer):
    suits = serializers.BooleanField(read_only=True)  # matches the subject the student typed

    class Meta:
        model = Theme
        fields = ["code", "family", "name", "tier", "suits"]


@extend_schema(parameters=[OpenApiParameter("subject", str)])
class ThemeListView(ListAPIView):
    serializer_class = ThemeSerializer
    queryset = Theme.objects.none()

    def filter_queryset(self, queryset):
        return services.suited(self.request.query_params.get("subject", "")[:100])


class PriceInput(serializers.Serializer):
    product = serializers.ChoiceField(["slides", "coursework"], default="slides")
    slides_count = serializers.IntegerField(min_value=MIN_SLIDES, max_value=MAX_PAGES)  # pages for a coursework
    theme = serializers.SlugRelatedField("code", queryset=Theme.objects.filter(is_active=True), required=False, allow_null=True)

    def validate(self, d):
        lo, hi, _ = services.limits("work" if d["product"] == "coursework" else "simple")
        if not lo <= d["slides_count"] <= hi:
            raise serializers.ValidationError({"slides_count": [f"{lo} dan {hi} gacha"]})
        return d


class PriceView(APIView):
    @extend_schema(request=PriceInput, responses=inline_serializer("Price", {"mode": serializers.ChoiceField(["free", "plan", "pay"]), "left": serializers.IntegerField(allow_null=True), "why": serializers.CharField(), "full": serializers.IntegerField(), "amount": serializers.IntegerField(), "currency": serializers.CharField()}))
    def post(self, request):
        data = PriceInput(data=request.data)
        data.is_valid(raise_exception=True)
        theme, work = data.validated_data.get("theme"), data.validated_data["product"] == "coursework"
        from apps.orders.services import quote_for

        return Response({**quote_for(request.user, data.validated_data["slides_count"], "work" if work else theme.tier if theme else "simple").body(), "currency": "UZS"})
