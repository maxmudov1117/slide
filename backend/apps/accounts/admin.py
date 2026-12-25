from django.contrib import admin
from django.contrib.auth.models import Group
from django.http import HttpResponseRedirect
from django.urls import reverse

from apps.panel.templatetags.panel import sum_text

from .models import Customer, Operator, SiteSettings

admin.site.unregister(Group)  # one person runs the panel


@admin.register(Customer)
class CustomerAdmin(admin.ModelAdmin):
    list_display = ["__str__", "telegram_id", "money", "language", "is_blocked", "created_at"]
    list_filter = ["is_blocked", "language"]
    search_fields = ["username", "first_name", "telegram_id"]
    search_help_text = "Ism, username yoki Telegram ID"
    readonly_fields = ["telegram_id", "username", "first_name", "language", "can_write", "balance", "created_at"]

    @admin.display(description="balans", ordering="balance")
    def money(self, c):
        return sum_text(c.balance)

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(Operator)
class OperatorAdmin(admin.ModelAdmin):
    list_display = ["name", "telegram_id", "is_active"]


@admin.register(SiteSettings)
class SiteSettingsAdmin(admin.ModelAdmin):
    readonly_fields = ["last_backup_at"]
    fieldsets = [
        ("To‘lov va ish vaqti", {"fields": ["admin_username", ("work_start", "work_end")]}),
        ("Telegram", {"fields": ["operator_chat_id", "alert_chat_id"]}),
        ("AI xarajati", {"fields": ["daily_ai_limit_usd", "usd_rate"]}),
        ("Sotuv", {"fields": ["review_works", "subscriptions_enabled"]}),
        ("Zaxira", {"fields": ["last_backup_at"]}),
    ]

    def changelist_view(self, request, extra_context=None):
        """There is only one row, so the list step is skipped."""
        return HttpResponseRedirect(reverse("admin:accounts_sitesettings_change", args=[SiteSettings.load().pk]))

    def has_add_permission(self, request):
        return not SiteSettings.objects.exists()

    def has_delete_permission(self, request, obj=None):
        return False
