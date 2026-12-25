from django.apps import AppConfig
from django.contrib.admin.apps import AdminConfig


class PanelConfig(AppConfig):
    """Pages, look and Uzbek words of the superadmin panel. Listed before django.contrib.admin, so its templates win."""

    name = "apps.panel"


class PanelAdminConfig(AdminConfig):
    default_site = "apps.panel.site.Panel"
