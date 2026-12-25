from django.conf import settings
from django.contrib import admin
from django.urls import include, path
from drf_spectacular.views import SpectacularAPIView

from apps.accounts import views as accounts
from apps.bots.views import webhook
from apps.catalog.views import PriceView, ThemeListView
from apps.orders import views as orders

if settings.ADMIN_OTP:
    from apps.panel.site import SafePanel

    admin.site.__class__ = SafePanel

order = [
    path("", orders.OrderListView.as_view()),
    path("<uuid:public_id>/", orders.OrderView.as_view()),
    path("<uuid:public_id>/outline/", orders.OutlineView.as_view()),
    path("<uuid:public_id>/outline/generate/", orders.OutlineGenerateView.as_view()),
    path("<uuid:public_id>/checkout/", orders.CheckoutView.as_view()),
    path("<uuid:public_id>/reopen/", orders.ReopenView.as_view()),
    path("<uuid:public_id>/sources/", orders.SourcesView.as_view()),
    path("<uuid:public_id>/materials/", orders.MaterialView.as_view()),
    path("<uuid:public_id>/materials/<int:pk>/", orders.MaterialView.as_view()),
    path("<uuid:public_id>/rewrite/", orders.RewriteView.as_view()),
    path("<uuid:public_id>/report/", orders.ReportView.as_view()),
    path("<uuid:public_id>/unlock/", orders.UnlockView.as_view()),
    path("<uuid:public_id>/preview/", orders.PreviewView.as_view()),
    path("<uuid:public_id>/pay-balance/", orders.PayBalanceView.as_view()),
    path("<uuid:public_id>/file/", orders.FileLinkView.as_view()),
]
v1 = [
    path("auth/telegram/", accounts.TelegramAuthView.as_view()),
    path("me/", accounts.MeView.as_view()),
    path("themes/", ThemeListView.as_view()),
    path("price/", PriceView.as_view()),
    path("orders/", include(order)),
    path("plans/", orders.PlanListView.as_view()),
    path("subscriptions/", orders.SubscriptionListView.as_view()),
    path("subscriptions/<uuid:public_id>/", orders.SubscriptionView.as_view()),
    path("subscriptions/<uuid:public_id>/<str:action>/", orders.SubscriptionActionView.as_view()),
    path("balance/", orders.BalanceView.as_view()),
    path("events/", orders.EventView.as_view()),
    path("health/", orders.HealthView.as_view()),
    path("schema/", SpectacularAPIView.as_view()),
]
if settings.TEST_MODE:
    v1 += [path("test/subscription/<str:action>/", orders.TestSubscriptionView.as_view()), path("test/topup/<str:action>/", orders.TestTopUpView.as_view()), path("test/login/", accounts.TestLoginView.as_view()), path("test/orders/<uuid:public_id>/<str:action>/", orders.TestOperatorView.as_view())]

urlpatterns = [
    path("api/v1/", include(v1)),
    path("files/preview/<str:token>/", orders.preview),
    path("files/<str:token>/", orders.download),
    path("tg/<str:bot>/", webhook),
    path(settings.ADMIN_URL, admin.site.urls),
]
if settings.TEST_MODE:  # on the server nginx gives these out
    from django.contrib.staticfiles.views import serve

    urlpatterns.append(path("static/<path:path>", serve, {"insecure": True}))
