from django.contrib import admin
from django.forms.models import BaseInlineFormSet

from .models import PriceRule, PriceTier, Theme
from .services import check_ranges


@admin.register(Theme)
class ThemeAdmin(admin.ModelAdmin):
    list_display = ["name", "family", "tier", "version", "is_active", "sort"]
    list_editable = ["tier", "is_active", "sort"]


class RuleFormSet(BaseInlineFormSet):
    def clean(self):
        super().clean()
        if any(self.errors):
            return
        rows = [f.cleaned_data for f in self.forms if f.cleaned_data and not f.cleaned_data.get("DELETE") and f.cleaned_data.get("is_active")]
        check_ranges([(r["min_slides"], r["max_slides"]) for r in rows], self.instance.code)


class RuleInline(admin.TabularInline):
    model, formset, extra = PriceRule, RuleFormSet, 0


@admin.register(PriceTier)
class PriceTierAdmin(admin.ModelAdmin):
    inlines = [RuleInline]
    readonly_fields = ["code"]

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False
