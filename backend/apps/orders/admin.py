from django import forms
from django.contrib import admin
from django.db.models import Count, Sum
from django.utils import timezone
from django.utils.html import format_html

from apps.panel.templatetags.panel import chip, sum_text

from . import subscriptions
from .models import AiCall, BalanceEntry, Event, FreeDeck, GenerationJob, Order, Payment, Plan, StatusLog, Subscription, SubscriptionLog, TopUp, UsageEntry

EVENTS = {
    "app_open": "Ilova ochildi", "admin_chat_opened": "Admin chati ochildi", "form_done": "Forma to‘ldirildi", "outline_requested": "Reja so‘raldi", "outline_ready": "Reja tayyor", "outline_failed": "Reja tuzilmadi",
    "outline_approved": "Reja tasdiqlandi", "payment_confirmed": "To‘lov tasdiqlandi", "balance_paid": "Balansdan to‘landi", "plan_used": "Obunadan foydalanildi", "free_started": "Bepul taqdimot boshlandi",
    "unlock_asked": "Faylni ochish so‘raldi", "deck_done": "Fayl tayyor", "deck_failed": "Fayl tayyor bo‘lmadi", "file_downloaded": "Fayl yuklab olindi", "rewrite": "Band qayta yozildi",
}


class ReadOnly:
    extra = 0
    can_delete = False

    def has_add_permission(self, request, obj=None):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False


class LogInline(ReadOnly, admin.TabularInline):
    model = StatusLog


class PaymentInline(ReadOnly, admin.TabularInline):
    model = Payment


class JobInline(ReadOnly, admin.TabularInline):
    model = GenerationJob
    exclude = ["deck", "pptx_key"]
    verbose_name_plural = "tayyorlash"


@admin.register(Order)
class OrderAdmin(ReadOnly, admin.ModelAdmin):
    """The journal. Statuses change only through the bots."""

    list_display = ["title", "state", "sum", "size", "user", "when"]
    list_filter = ["status", "product", "theme", "language"]
    list_select_related = ["user"]
    list_per_page = 50
    search_fields = ["number", "topic", "user__username", "user__first_name"]
    search_help_text = "Raqam, mavzu yoki mijoz"
    # The title page (F.I.Sh., OTM) is personal data and is left out on purpose.
    fieldsets = [
        (None, {"fields": ["topic", "subject", "product", "size", "theme", "language", "output_format", "extra"]}),
        ("Mijoz va to‘lov", {"fields": ["user", "sum", "subscription", "state", "delivered", "created_at", "awaiting_since", "queued_at"]}),
    ]
    inlines = [PaymentInline, JobInline, LogInline]

    @admin.display(description="buyurtma", ordering="number")
    def title(self, o):
        return format_html('<span class="two"><b>{}</b><small>{}</small></span>', o.topic, o)

    @admin.display(description="holat", ordering="status")
    def state(self, o):
        return chip(o.status, o.get_status_display())

    @admin.display(description="narx", ordering="price")
    def sum(self, o):
        return "obunadan" if o.subscription_id else "—" if o.price is None else sum_text(o.price) if o.price else "Bepul"

    @admin.display(description="vaqti", ordering="created_at")
    def when(self, o):
        return f"{timezone.localtime(o.created_at):%d.%m.%y %H:%M}"

    @admin.display(description="hajm", ordering="slides_count")
    def size(self, o):
        return f"{o.slides_count} {'bet' if o.is_work else 'slayd'}"


@admin.register(Event)
class EventAdmin(ReadOnly, admin.ModelAdmin):
    list_display = ["what", "order", "user", "created_at"]
    list_select_related = ["order", "user"]

    @admin.display(description="voqea", ordering="name")
    def what(self, e):
        return EVENTS.get(e.name, e.name)


@admin.register(FreeDeck)
class FreeDeckAdmin(ReadOnly, admin.ModelAdmin):
    list_display = ["order", "created_at"]


@admin.register(TopUp)
class TopUpAdmin(ReadOnly, admin.ModelAdmin):
    list_display = ["code", "user", "sum", "state", "operator", "created_at"]
    list_select_related = ["user", "operator"]

    @admin.display(description="holat", ordering="status")
    def state(self, t):
        return chip(t.status, t.get_status_display())

    @admin.display(description="summa", ordering="amount")
    def sum(self, t):
        return sum_text(t.amount)

    list_filter = ["status"]


@admin.register(BalanceEntry)
class BalanceEntryAdmin(ReadOnly, admin.ModelAdmin):
    list_display = ["user", "kind", "sum", "order", "operator", "created_at"]
    list_select_related = ["user", "order", "operator"]

    @admin.display(description="summa", ordering="amount")
    def sum(self, e):
        return sum_text(e.amount)

    list_filter = ["kind"]


@admin.register(Plan)
class PlanAdmin(admin.ModelAdmin):
    """A change touches new requests only: every period keeps its own copy of the price and the limit."""

    list_display = ["name", "price", "slide_limit", "days", "includes_premium", "is_active", "active_now", "revenue", "ai_cost"]
    list_editable = ["is_active"]

    def has_delete_permission(self, request, obj=None):
        return False

    @admin.display(description="faol obunalar")
    def active_now(self, p):
        return p.subscription_set.filter(status="active").aggregate(n=Count("pk"))["n"]

    @admin.display(description="tushum, so‘m")
    def revenue(self, p):
        return p.subscription_set.filter(status__in=["active", "scheduled", "ended"]).aggregate(s=Sum("price"))["s"] or 0

    @admin.display(description="AI xarajati, $")
    def ai_cost(self, p):
        return AiCall.objects.filter(order__subscription__plan=p).aggregate(s=Sum("cost"))["s"] or 0


class AdjustForm(forms.ModelForm):
    add_slides = forms.IntegerField(label="Qo‘shimcha slayd", min_value=0, max_value=500, initial=0, required=False)
    add_days = forms.IntegerField(label="Qo‘shimcha kun", min_value=0, max_value=90, initial=0, required=False)
    why = forms.CharField(label="Sabab", max_length=250, required=False)

    class Meta:
        model = Subscription
        fields = []

    def clean(self):
        d = super().clean()
        if (d.get("add_slides") or d.get("add_days")) and not (d.get("why") or "").strip():
            raise forms.ValidationError("Sababini yozing")
        if self.instance.status != "active" and (d.get("add_slides") or d.get("add_days")):
            raise forms.ValidationError("Faqat faol obunaga qo‘shiladi")
        return d


class UsageInline(ReadOnly, admin.TabularInline):
    model = UsageEntry


class SubscriptionLogInline(ReadOnly, admin.TabularInline):
    model = SubscriptionLog


@admin.register(Subscription)
class SubscriptionAdmin(admin.ModelAdmin):
    form = AdjustForm
    list_display = ["code", "user", "name", "state", "left", "starts_at", "ends_at"]
    list_select_related = ["user"]
    list_filter = ["status", "plan"]
    readonly_fields = ["code", "user", "name", "price", "status", "slide_limit", "granted", "reserved", "committed", "starts_at", "ends_at", "from_balance", "operator"]
    fields = [*readonly_fields, "add_slides", "add_days", "why"]
    inlines = [UsageInline, SubscriptionLogInline]

    @admin.display(description="kod")
    def code(self, s):
        return s.code

    @admin.display(description="holat", ordering="status")
    def state(self, s):
        return chip(s.status, s.get_status_display())

    @admin.display(description="qoldi")
    def left(self, s):
        return f"{s.remaining} / {s.limit}"

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False

    def save_model(self, request, obj, form, change):
        d = form.cleaned_data
        if d.get("add_slides") or d.get("add_days"):
            subscriptions.adjust(obj.pk, d.get("add_slides") or 0, d.get("add_days") or 0, f"{request.user}: {d['why']}")
