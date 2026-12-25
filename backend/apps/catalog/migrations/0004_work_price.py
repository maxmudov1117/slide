from django.db import migrations


def fill(apps, _):
    """1 000 so'm a page, confirmed by the owner; can be changed in the admin."""
    tier, new = apps.get_model("catalog", "PriceTier").objects.get_or_create(code="work")
    if new:
        apps.get_model("catalog", "PriceRule").objects.create(tier=tier, min_slides=10, max_slides=40, amount=1000, per_slide=True)


class Migration(migrations.Migration):
    dependencies = [("catalog", "0003_work")]
    operations = [migrations.RunPython(fill, migrations.RunPython.noop)]
