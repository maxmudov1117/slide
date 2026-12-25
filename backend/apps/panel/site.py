from datetime import timedelta

from django.conf import settings
from django.contrib.admin import AdminSite
from django.db.models import Sum
from django.template.response import TemplateResponse
from django.urls import path, reverse
from django.utils import timezone
from django_otp.admin import OTPAdminSite

from apps.accounts.models import Customer

from . import stats

PERIODS = (7, 30, 90)
# icon, name, tabs of (name, url name)
NAV = [
    ("home", "Bugun", [("Bugun", "index")]),
    ("orders", "Buyurtmalar", [("Buyurtmalar", "orders_order_changelist"), ("Voqealar", "orders_event_changelist")]),
    ("user", "Mijozlar", [("Mijozlar", "accounts_customer_changelist"), ("Bepul taqdimotlar", "orders_freedeck_changelist")]),
    ("star", "Obunalar", [("Obunalar", "orders_subscription_changelist"), ("Tariflar", "orders_plan_changelist")]),
    ("wallet", "Pul", [("Hisobot", "pul"), ("Balans to‘ldirishlar", "orders_topup_changelist"), ("Balans tarixi", "orders_balanceentry_changelist")]),
    ("tag", "Narx va dizayn", [("Narxlar", "catalog_pricetier_changelist"), ("Dizaynlar", "catalog_theme_changelist")]),
    ("gear", "Sozlamalar", [("Sozlamalar", "accounts_sitesettings_changelist"), ("Operatorlar", "accounts_operator_changelist"), ("Panelga kirish", "auth_user_changelist"), ("Kod qurilmalari", "otp_totp_totpdevice_changelist")]),
]


class Panel(AdminSite):
    site_header = site_title = "Yopdim boshqaruvi"
    index_title = "Bugun"
    index_template = "admin/bugun.html"
    enable_nav_sidebar = False
    site_url = None

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.disable_action("delete_selected")  # nothing here is deleted in bulk

    def get_urls(self):
        return [path("pul/", self.admin_view(self.report), name="pul"), *super().get_urls()]

    def each_context(self, request):
        return {**super().each_context(request), "nav": self.nav(request) if self.has_permission(request) else [], "test_mode": settings.TEST_MODE}

    def nav(self, request) -> list[dict]:
        home, menu = reverse("admin:index"), []
        for icon, name, tabs in NAV:
            links = []
            for label, target in tabs:
                url = reverse(f"admin:{target}")
                links.append({"label": label, "url": url, "on": request.path == url or (url != home and request.path.startswith(url))})
            menu.append({"icon": icon, "label": name, "url": links[0]["url"], "on": any(x["on"] for x in links), "tabs": links})
        return menu

    def index(self, request, extra_context=None):
        return super().index(request, {**stats.today(), **(extra_context or {})})

    def report(self, request):
        asked = request.GET.get("kun", "")
        days = int(asked) if asked in map(str, PERIODS) else 30
        last = timezone.localdate()
        data = stats.money(last - timedelta(days=days - 1), last)
        top = max((r["income"] for r in data["rows"]), default=0)
        for r in data["rows"]:
            r["height"] = round(r["income"] / top * 100, 2) if top else 0

        return TemplateResponse(request, "admin/pul.html", {
            **self.each_context(request), "title": "Pul", **data, "table": data["rows"][::-1], "top": top, "half": top // 2, "days": days, "periods": PERIODS,
            "held": Customer.objects.aggregate(s=Sum("balance"))["s"] or 0})


class SafePanel(Panel, OTPAdminSite):
    """The same panel behind a password and a code from the phone."""
