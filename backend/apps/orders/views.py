from urllib.parse import quote

from django.core.cache import cache
from django.core.files.storage import default_storage
from django.db import connection
from django.http import Http404, HttpResponse
from django.utils import timezone
from drf_spectacular.utils import OpenApiParameter, extend_schema, inline_serializer
from rest_framework import serializers
from rest_framework.generics import ListAPIView, ListCreateAPIView, RetrieveUpdateAPIView, RetrieveUpdateDestroyAPIView
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.accounts.errors import ApiError, body
from apps.accounts.models import Operator
from apps.catalog import services as catalog
from apps.catalog.models import MAX_PAGES, MAX_SLIDES, MIN_PAGES, MIN_SLIDES, Theme
from apps.works import services as works
from apps.works import sources
from apps.works.ai import KINDS
from apps.works.materials import MAX_BYTES, kind

from . import balance, services, storage, subscriptions
from .models import Order, Outline, Plan, Status, Subscription, TopUp, UsageEntry

MIME = {"docx": "application/vnd.openxmlformats-officedocument.wordprocessingml.document", "pdf": "application/pdf", "pptx": "application/vnd.openxmlformats-officedocument.presentationml.presentation"}


class TitleSerializer(serializers.Serializer):
    """The order form of docs/KURS-ISHI-SHABLONI.txt, part 7."""

    university = serializers.CharField(min_length=2, max_length=120)
    faculty = serializers.CharField(min_length=2, max_length=100)
    department = serializers.CharField(max_length=100, allow_blank=True, default="")
    direction = serializers.CharField(min_length=2, max_length=100)
    course = serializers.RegexField(r"^[1-6]$")
    group = serializers.CharField(max_length=20)
    name = serializers.CharField(min_length=3, max_length=80)
    lead = serializers.CharField(max_length=80, allow_blank=True, default="")
    city = serializers.CharField(min_length=2, max_length=40)


class WorkSerializer(serializers.Serializer):
    kind = serializers.ChoiceField(KINDS)
    glossary = serializers.BooleanField(default=False)
    appendix = serializers.CharField(max_length=1000, allow_blank=True, default="")  # what to put there; empty means no appendix
    sources = serializers.CharField(max_length=4000, allow_blank=True, default="")  # the student's own list, one a line
    title = TitleSerializer()

    def to_representation(self, v):
        return v

    def validate(self, d):
        return {**d, "title": dict(d["title"]), "direction": d["title"]["direction"]}


class OrderSerializer(serializers.ModelSerializer):
    id = serializers.UUIDField(source="public_id", read_only=True)
    number = serializers.CharField(source="code", read_only=True)
    subject = serializers.CharField(min_length=2, max_length=100)
    topic = serializers.CharField(min_length=5, max_length=250)
    slides_count = serializers.IntegerField(min_value=MIN_SLIDES, max_value=MAX_PAGES, default=10)  # the exact limits depend on the product
    work = WorkSerializer(required=False)
    theme = serializers.SlugRelatedField("code", queryset=Theme.objects.filter(is_active=True), required=False, allow_null=True)
    amount = serializers.SerializerMethodField()
    expires_at = serializers.SerializerMethodField()
    reason = serializers.SerializerMethodField()
    progress = serializers.SerializerMethodField()
    has_file = serializers.SerializerMethodField()
    from_balance = serializers.SerializerMethodField()
    mode = serializers.SerializerMethodField()

    class Meta:
        model = Order
        fields = ["id", "number", "product", "work", "subject", "topic", "slides_count", "language", "output_format", "extra", "theme", "status", "amount",
                  "expires_at", "reason", "progress", "preview_pages", "has_file", "from_balance", "mode", "delivered", "created_at"]
        read_only_fields = ["status", "delivered", "preview_pages"]

    def validate(self, d):
        product = self.instance.product if self.instance else d.get("product", "slides")
        now = {**({"slides_count": self.instance.slides_count, "work": self.instance.work, "output_format": self.instance.output_format} if self.instance else {}), **d}
        n, wrong = now["slides_count"] if "slides_count" in now else 10, {}
        if self.instance and d.get("product", product) != product:
            wrong["product"] = ["buyurtma turi o'zgarmaydi"]
        if product == "slides":
            if not MIN_SLIDES <= n <= MAX_SLIDES:
                wrong["slides_count"] = [f"{MIN_SLIDES} dan {MAX_SLIDES} gacha"]
            if now.get("output_format") == "docx" or d.get("work"):
                wrong["output_format"] = ["PPTX yoki PDF tanlang"]
        elif not now.get("work"):
            wrong["work"] = ["titul varag'ini to'ldiring"]
        else:
            if not MIN_PAGES <= n <= MAX_PAGES:
                wrong["slides_count"] = [f"{MIN_PAGES} dan {MAX_PAGES} gacha"]
            if now.get("output_format", "pptx") == "pptx":
                wrong["output_format"] = ["DOCX yoki PDF tanlang"]
            if d.get("theme"):
                wrong["theme"] = ["kurs ishida dizayn yo'q"]
        if wrong:
            raise serializers.ValidationError(wrong)
        return d

    def get_amount(self, o) -> int:
        return services.order_quote(o).amount

    def get_mode(self, o) -> str:
        return services.order_quote(o).mode

    def get_expires_at(self, o) -> str | None:
        return (o.awaiting_since + services.PAYMENT_WINDOW).isoformat() if o.status == Status.AWAITING_PAYMENT else None

    def get_reason(self, o) -> str:
        if o.status != Status.REJECTED:
            return ""
        return o.payments.order_by("-pk").values_list("reject_reason", flat=True).first() or ""

    def get_progress(self, o) -> str | None:
        """'text' while the AI writes, 'file' while the file is converted and checked."""
        if o.status != Status.GENERATING:
            return None
        return "file" if o.jobs.filter(run=o.run, status="converting").exists() else "text"

    def get_from_balance(self, o) -> bool:
        return bool(o.price) and balance.paid_from_balance(o)

    def get_has_file(self, o) -> bool:
        return o.status == Status.DONE and storage.current_file(o) is not None


class Mine:
    """Everybody sees only their own orders; a foreign id is a 404."""

    serializer_class = OrderSerializer
    lookup_field = "public_id"

    def get_queryset(self):
        return Order.objects.filter(user=self.request.user).select_related("theme", "outline")

    def order(self) -> Order:
        try:
            return self.get_queryset().get(public_id=self.kwargs["public_id"])
        except Order.DoesNotExist as e:
            raise ApiError("not_found") from e


class OrderListView(Mine, ListCreateAPIView):
    def perform_create(self, serializer):
        serializer.instance = services.create(self.request.user, serializer.validated_data)


class OrderView(Mine, RetrieveUpdateDestroyAPIView):
    http_method_names = ["get", "patch", "delete"]

    def perform_update(self, serializer):
        serializer.instance = services.edit(serializer.instance.pk, serializer.validated_data)

    def perform_destroy(self, instance):
        services.delete_draft(instance.pk)


class OutlineItemSerializer(serializers.Serializer):
    id = serializers.CharField(max_length=40)
    title = serializers.CharField(max_length=150)
    body = serializers.CharField(max_length=200, allow_blank=True, default="")


class OutlineSerializer(serializers.Serializer):
    status = serializers.CharField(read_only=True)
    items = OutlineItemSerializer(many=True, min_length=MIN_SLIDES, max_length=MAX_SLIDES)  # each row also comes with its kind
    regenerations_left = serializers.IntegerField(read_only=True)
    product = serializers.CharField(read_only=True)
    topic = serializers.CharField(read_only=True)
    slides_count = serializers.IntegerField(read_only=True)
    amount = serializers.IntegerField(read_only=True)

    def validate_items(self, rows):
        if self.instance and self.instance.is_work:
            return rows
        long = [i for i, r in enumerate(rows) if len(r["title"]) > (60 if i else 90)]
        if long:
            raise serializers.ValidationError(f"{long[0] + 1}-slayd sarlavhasi {60 if long[0] else 90} belgidan oshmasin")
        return rows

    def to_representation(self, order: Order):
        o = order.outline
        return {"status": Outline.State.FAILED if services.timed_out(o) else o.status, "items": [{**{k: x.get(k, "") for k in ("id", "title", "body")}, **({"kind": x["layout"]} if order.is_work else {})} for x in o.items],
                "regenerations_left": max(0, services.REGENERATIONS - o.regenerations), "slides_count": order.slides_count, **services.order_quote(order).body(), "product": order.product, "topic": order.topic}


class OutlineView(Mine, RetrieveUpdateAPIView):
    serializer_class = OutlineSerializer
    http_method_names = ["get", "patch"]

    def get_object(self):
        return self.order()

    def perform_update(self, serializer):
        serializer.instance = services.edit_outline(serializer.instance.pk, serializer.validated_data["items"])


class OutlineGenerateView(Mine, APIView):
    @extend_schema(request=None, responses={202: OutlineSerializer})
    def post(self, request, public_id):
        services.request_outline(self.order().pk)
        return Response(OutlineSerializer(self.order()).data, 202)


def checkout_body(o: Order) -> dict:
    return {"number": o.code, "status": o.status, "amount": o.price, "currency": "UZS",
            "expires_at": (o.awaiting_since + services.PAYMENT_WINDOW).isoformat() if o.price else None, "payment": services.payment_info(o) if o.price else None}


class CheckoutView(Mine, APIView):
    @extend_schema(request=None, responses=inline_serializer("Checkout", {
        "number": serializers.CharField(), "status": serializers.CharField(), "amount": serializers.IntegerField(), "currency": serializers.CharField(),
        "expires_at": serializers.DateTimeField(allow_null=True), "payment": serializers.DictField(allow_null=True)}))
    def post(self, request, public_id):
        return Response(checkout_body(services.checkout(self.order().pk)))


class ReopenView(Mine, APIView):
    @extend_schema(request=None, responses=OrderSerializer)
    def post(self, request, public_id):
        return Response(OrderSerializer(services.reopen(self.order().pk)).data)


class UnlockView(Mine, APIView):
    """Ask for the file of the free first deck."""

    @extend_schema(request=None, responses=OrderSerializer)
    def post(self, request, public_id):
        return Response(OrderSerializer(services.unlock(self.order().pk)).data)


class PreviewView(Mine, APIView):
    """Addresses of the marked pictures, good for an hour."""

    @extend_schema(responses=inline_serializer("Preview", {"pages": serializers.ListField(child=serializers.CharField())}))
    def get(self, request, public_id):
        return Response({"pages": [f"/files/preview/{t}/" for t in storage.preview_links(self.order())]})


class PayBalanceView(Mine, APIView):
    @extend_schema(request=None, responses=OrderSerializer)
    def post(self, request, public_id):
        return Response(OrderSerializer(services.pay_from_balance(self.order().pk)).data)


class TopUpInput(serializers.Serializer):
    amount = serializers.IntegerField(min_value=balance.MIN_TOPUP, max_value=balance.MAX_TOPUP)


class BalanceView(APIView):
    """What the customer has, the open top-up request, and the last 30 changes."""

    schema_out = inline_serializer("Balance", {"balance": serializers.IntegerField(), "pending": serializers.DictField(allow_null=True), "last_reject": serializers.CharField(), "entries": serializers.ListField()})

    def body(self, user):
        user.refresh_from_db()
        last = TopUp.objects.filter(user=user).exclude(status=TopUp.State.VOID).first()
        return {"balance": user.balance, "pending": balance.topup_payment(last) if last and last.status == TopUp.State.PENDING else None,
                "last_reject": last.reject_reason if last and last.status == TopUp.State.REJECTED else "",
                "entries": [{"id": e.pk, "kind": e.kind, "amount": e.amount, "number": e.order.code if e.order else e.topup.code if e.topup else e.subscription.code if e.subscription else "", "created_at": e.created_at}
                            for e in user.entries.select_related("order", "topup", "subscription")[:30]]}

    @extend_schema(responses=schema_out)
    def get(self, request):
        return Response(self.body(request.user))

    @extend_schema(request=TopUpInput, responses=schema_out)
    def post(self, request):
        data = TopUpInput(data=request.data)
        data.is_valid(raise_exception=True)
        balance.request_topup(request.user, data.validated_data["amount"])
        return Response(self.body(request.user))


class TestTopUpView(BalanceView):
    @extend_schema(exclude=True)
    def post(self, request, action):
        op, _ = Operator.objects.get_or_create(telegram_id=0, defaults={"name": "Test operator"})
        top = TopUp.objects.filter(user=request.user, status=TopUp.State.PENDING).first()
        if not top or action not in ("confirm", "reject"):
            raise ApiError("not_found")
        balance.confirm_topup(top.pk, op) if action == "confirm" else balance.reject_topup(top.pk, op, "Pul tushmagan")
        return Response(self.body(request.user))


def sources_body(o: Order) -> dict:
    return {"state": o.outline.sources_state, "wanted": sources.wanted(o.slides_count), "items": [{"group": x["group"], "text": x["text"], "url": x.get("url", ""), "off": x.get("off", False)} for x in o.outline.sources]}


class SourcesView(Mine, APIView):
    """What was found for the coursework; the student may leave some of it out before paying."""

    @extend_schema(responses=serializers.DictField())
    def get(self, request, public_id):
        return Response(sources_body(self.order()))

    @extend_schema(request=inline_serializer("SourcesOff", {"off": serializers.ListField(child=serializers.IntegerField())}), responses=serializers.DictField())
    def patch(self, request, public_id):
        off = serializers.ListField(child=serializers.IntegerField(min_value=0), max_length=30).run_validation(request.data.get("off"))
        services.pick_sources(self.order().pk, off)
        return Response(sources_body(self.order()))


class MaterialView(Mine, APIView):
    def body(self) -> list[dict]:
        return [{"id": m.pk, "name": m.name, "status": m.status} for m in self.order().materials.all()]

    @extend_schema(responses=serializers.ListField())
    def get(self, request, public_id, pk=None):
        return Response(self.body())

    @extend_schema(request={"multipart/form-data": {"type": "object", "properties": {"file": {"type": "string", "format": "binary"}}}}, responses=serializers.ListField())
    def post(self, request, public_id, pk=None):
        file = request.FILES.get("file")
        if not file or file.size > MAX_BYTES or not kind(data := file.read()):
            raise serializers.ValidationError({"file": ["10 MB gacha PDF yoki DOCX yuklang"]})
        services.add_material(self.order().pk, file.name, data)
        return Response(self.body(), 201)

    @extend_schema(responses=serializers.ListField())
    def delete(self, request, public_id, pk=None):
        services.drop_material(self.order().pk, pk or 0)
        return Response(self.body())


class RewriteInput(serializers.Serializer):
    sections = serializers.ListField(child=serializers.CharField(max_length=40), min_length=1, max_length=services.REWRITES)
    comment = serializers.CharField(min_length=5, max_length=600)


class RewriteView(Mine, APIView):
    @extend_schema(request=RewriteInput, responses=OrderSerializer)
    def post(self, request, public_id):
        data = RewriteInput(data=request.data)
        data.is_valid(raise_exception=True)
        return Response(OrderSerializer(services.rewrite(self.order().pk, **{"rows": data.validated_data["sections"], "comment": data.validated_data["comment"]})).data)


class ReportView(Mine, APIView):
    """What to check before handing the coursework in."""

    @extend_schema(responses=serializers.DictField())
    def get(self, request, public_id):
        o = self.order()
        job = o.jobs.filter(status="done", deck__isnull=False).order_by("-attempt").first()
        if not o.is_work or o.status != Status.DONE or not job:
            raise ApiError("invalid_transition")
        return Response({"items": works.checklist(o.outline.items, job.deck), "sources": len(job.deck["sources"]["items"]), "wanted": sources.wanted(o.slides_count),
                         "sections": [{"id": x["id"], "title": x["title"]} for x in o.outline.items if x["layout"] == "section"], "rewrites_left": services.rewrites_left(o)})


class PlanSerializer(serializers.ModelSerializer):
    full_price = serializers.SerializerMethodField()

    class Meta:
        model = Plan
        fields = ["code", "name", "price", "days", "slide_limit", "includes_premium", "full_price"]

    def get_full_price(self, p) -> int:
        """The same number of slides bought one deck at a time, at today's prices."""
        return p.slide_limit // 10 * catalog.price(10, "simple")


class PlanListView(ListAPIView):
    serializer_class = PlanSerializer

    def get_queryset(self):
        return Plan.objects.filter(is_active=True) if subscriptions.enabled() else Plan.objects.none()


def subs_body(user) -> dict:
    """Everything the subscription screen needs in one answer."""
    now = subscriptions.current(user)
    mine = Subscription.objects.filter(user=user)
    following, pending = mine.filter(status="scheduled").first(), mine.filter(status="pending").first()
    last = mine.first()

    def row(s):
        return {"id": s.public_id, "number": s.code, "name": s.name, "price": s.price, "status": s.status, "starts_at": s.starts_at, "ends_at": s.ends_at, "includes_premium": s.includes_premium,
                "limit": s.limit, "reserved": s.reserved, "committed": s.committed, "remaining": s.remaining, "refundable": subscriptions.refundable(s)} if s else None

    entries = UsageEntry.objects.filter(subscription=now).exclude(kind="commit").select_related("order")[:30] if now else []
    return {"current": row(now), "next": row(following), "pending": {**row(pending), **subscriptions.payment(pending)} if pending else None,
            "last_reject": last.reject_reason if last and last.status == "rejected" else "",
            "entries": [{"id": e.pk, "kind": e.kind, "amount": e.amount, "number": e.order.code if e.order else "", "created_at": e.created_at} for e in entries]}


class BuyInput(serializers.Serializer):
    plan = serializers.SlugRelatedField("code", queryset=Plan.objects.filter(is_active=True))
    from_balance = serializers.BooleanField(default=False)


class SubscriptionListView(APIView):
    @extend_schema(responses=serializers.DictField())
    def get(self, request):
        return Response(subs_body(request.user))

    @extend_schema(request=BuyInput, responses=serializers.DictField())
    def post(self, request):
        data = BuyInput(data=request.data)
        data.is_valid(raise_exception=True)
        subscriptions.buy(request.user, data.validated_data["plan"], data.validated_data["from_balance"])
        return Response(subs_body(request.user))


class SubscriptionView(APIView):
    """Actions on one of the customer's own periods: cancel the request, start now, take the money back."""

    def mine(self) -> int:
        pk = Subscription.objects.filter(user=self.request.user, public_id=self.kwargs["public_id"]).values_list("pk", flat=True).first()
        if not pk:
            raise ApiError("not_found")
        return pk

    @extend_schema(request=None, responses=serializers.DictField())
    def delete(self, request, public_id):
        subscriptions.cancel_request(self.mine())
        return Response(subs_body(request.user))


class SubscriptionActionView(SubscriptionView):
    http_method_names = ["post"]

    @extend_schema(request=None, responses=serializers.DictField())
    def post(self, request, public_id, action):
        do = {"start-now": subscriptions.start_now, "refund": subscriptions.refund}.get(action)
        if not do:
            raise ApiError("not_found")
        do(self.mine())
        return Response(subs_body(request.user))


class TestSubscriptionView(APIView):
    @extend_schema(exclude=True)
    def post(self, request, action):
        op, _ = Operator.objects.get_or_create(telegram_id=0, defaults={"name": "Test operator"})
        sub = Subscription.objects.filter(user=request.user, status="pending").first()
        if not sub or action not in ("confirm", "reject"):
            raise ApiError("not_found")
        subscriptions.confirm(sub.pk, op) if action == "confirm" else subscriptions.reject(sub.pk, op, "Pul tushmagan")
        return Response(subs_body(request.user))


class FileLinkView(Mine, APIView):
    @extend_schema(parameters=[OpenApiParameter("fmt", str)], responses=inline_serializer("FileLink", {"url": serializers.CharField(), "name": serializers.CharField()}))
    def get(self, request, public_id):
        o = self.order()
        if o.status != Status.DONE:
            raise ApiError("invalid_transition")
        fmt = request.query_params.get("fmt", "")
        file = storage.current_file(o, fmt if fmt in MIME else "")
        if not file:
            raise ApiError("file_expired")
        return Response({"url": f"/files/{storage.link(file)}/", "name": storage.filename(o, file.format)})


def preview(request, token):
    data = storage.picture(token)
    if not data:
        raise Http404
    r = HttpResponse(data, content_type="image/webp")
    r["Cache-Control"], r["X-Content-Type-Options"] = "private, max-age=3600", "nosniff"
    return r


def download(request, token):
    file = storage.from_link(token)
    if not file:
        raise Http404
    services.event("file_downloaded", file.order)
    r = HttpResponse(storage.read(file), content_type=MIME[file.format])
    r["Content-Disposition"] = f"attachment; filename*=UTF-8''{quote(storage.filename(file.order, file.format))}"
    r["Cache-Control"], r["X-Content-Type-Options"] = "private, no-store", "nosniff"
    return r


class EventView(APIView):
    """Only what the app alone can know; everything else is recorded by the services."""

    @extend_schema(request=inline_serializer("Event", {"name": serializers.ChoiceField(["app_open", "admin_chat_opened"]), "order": serializers.UUIDField(required=False)}), responses={204: None})
    def post(self, request):
        name = request.data.get("name")
        if name not in ("app_open", "admin_chat_opened"):
            raise serializers.ValidationError({"name": ["noma'lum voqea"]})
        order = Order.objects.filter(user=request.user, public_id=request.data["order"]).first() if name == "admin_chat_opened" and request.data.get("order") else None
        services.event(name, order, request.user)
        return Response(status=204)


class HealthView(APIView):
    authentication_classes, throttle_classes = [], []

    def get_permissions(self):
        return [AllowAny()]

    @extend_schema(responses=inline_serializer("Health", {"database": serializers.BooleanField(), "redis": serializers.BooleanField(), "storage": serializers.BooleanField()}))
    def get(self, request):
        def ok(check) -> bool:
            try:
                check()
                return True
            except Exception:
                return False

        def disk():
            storage.put("health.txt", str(timezone.now()).encode())
            default_storage.delete("health.txt")

        state = {"database": ok(lambda: connection.ensure_connection() or connection.cursor().execute("SELECT 1")), "redis": ok(lambda: cache.set("health", 1, 5)), "storage": ok(disk)}
        return Response(state, 200 if all(state.values()) else 503)


class TestOperatorView(Mine, APIView):
    """TEST_MODE only: the tester plays the operator inside the app."""

    @extend_schema(exclude=True)
    def post(self, request, public_id, action):
        op, _ = Operator.objects.get_or_create(telegram_id=0, defaults={"name": "Test operator"})
        pk = self.order().pk
        do = {"confirm": lambda: services.confirm(pk, op), "reject": lambda: services.reject(pk, op, "Summa mos kelmadi"), "rerun": lambda: services.rerun(pk, op), "refund": lambda: services.refund(pk, op), "cancel": lambda: services.cancel(pk, services.by_operator(op), "sifat shikoyati"), "approve": lambda: services.approve(pk, op), "unfit": lambda: services.unfit(pk, op)}.get(action)
        if not do:
            return Response(body("not_found"), 404)
        return Response(OrderSerializer(do()).data)
