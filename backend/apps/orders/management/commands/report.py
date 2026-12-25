from statistics import median

from django.core.management.base import BaseCommand
from django.db.models import Sum

from apps.orders.models import AiCall, Event, Order, Payment, Status, StatusLog


class Command(BaseCommand):
    help = "TZ 1-bo'limidagi ko'rsatkichlar: konversiya, fayl chiqishi, tasdiqlash vaqti, qaytarish."

    def handle(self, **_):
        approved = Event.objects.filter(name="outline_approved").values("order").distinct().count()
        paid = Payment.objects.filter(status__in=["confirmed", "refunded"]).values_list("order", flat=True).distinct()
        n = len(paid)
        smooth = Order.objects.filter(pk__in=paid).filter(log__to_status=Status.DONE).exclude(log__to_status=Status.FAILED).distinct().count()
        back = Payment.objects.filter(status="refunded").count()
        waits = [e["data"].get("minutes", 0) for e in Event.objects.filter(name="payment_confirmed").values("data")]
        decks = StatusLog.objects.filter(to_status=Status.DONE).count()
        cost = AiCall.objects.aggregate(s=Sum("cost"))["s"] or 0

        def pct(a, b):
            return f"{a / b * 100:.0f}%" if b else "—"

        self.stdout.write(f"Reja -> to'lov: {pct(n, approved)} ({n}/{approved}), maqsad 20%\nAralashuvsiz fayl: {pct(smooth, n)}, maqsad 95%\n"
                          f"Tasdiqlash medianasi: {f'{median(waits):.0f} daqiqa' if waits else '—'}, maqsad 10\nPul qaytarish: {pct(back, n)}, maqsad 5% dan kam\n"
                          f"AI xarajati: ${cost:.2f}, bitta faylga ${float(cost) / decks if decks else 0:.4f}")
