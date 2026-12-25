"""T12: confirm N paid orders at the same moment on the running stack and time them. python -m tools.load 20 (TEST_MODE only)"""

import os
import random
import sys
import time
from concurrent.futures import ThreadPoolExecutor

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")


def main(n: int, slides: int, wait: int) -> None:
    import django

    django.setup()
    from django.conf import settings
    from django.db import connection

    from apps.accounts.models import Customer, Operator
    from apps.catalog.models import Theme
    from apps.decks.ai import get_provider, make_outline
    from apps.orders import services
    from apps.orders.generation import brief
    from apps.orders.models import FreeDeck, GeneratedFile, Order

    assert settings.TEST_MODE, "only for the test server"
    op, _ = Operator.objects.get_or_create(telegram_id=0, defaults={"name": "Test operator"})
    themes, ids, plan = list(Theme.objects.filter(is_active=True)), [], None
    for i in range(n):
        who = Customer.objects.create(telegram_id=-random.randrange(2**50), first_name="Sinov")
        FreeDeck.objects.create(person=services._person(who))  # these are paid orders
        o = services.create(who, {"subject": "Biologiya", "topic": f"Sinov mavzusi {i + 1}", "slides_count": slides, "theme": themes[i % len(themes)], "output_format": ("pptx", "pdf")[i % 2]})
        plan = plan or make_outline(get_provider(), brief(o))
        Order.objects.filter(pk=o.pk).update(status="outline_ready")
        o.outline.items, o.outline.status = [{"id": str(k), **x.model_dump()} for k, x in enumerate(plan.items)], "ready"
        o.outline.save()
        services.checkout(o.pk)
        ids.append(o.pk)

    def confirm(pk):
        services.confirm(pk, op)
        connection.close()

    start = time.time()
    with ThreadPoolExecutor(10) as pool:
        list(pool.map(confirm, ids))
    print("ids", ids[0], "-", ids[-1], flush=True)
    while time.time() - start < wait:
        left = Order.objects.filter(pk__in=ids).exclude(status__in=["done", "failed"]).count()
        if not left:
            break
        time.sleep(1)
    mine = Order.objects.filter(pk__in=ids)
    print(f"{mine.filter(status='done').count()}/{n} tayyor, {mine.filter(status='failed').count()} xato, {time.time() - start:.0f} s, fayllar {GeneratedFile.objects.filter(order__in=ids).count()}")


if __name__ == "__main__":
    a = [int(x) for x in sys.argv[1:]] + [20, 12, 100][len(sys.argv) - 1:]
    main(*a[:3])
