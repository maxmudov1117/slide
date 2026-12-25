from django.db import migrations

# code, name, price, slides, premium. Prices are samples until the cost of one slide is measured; they are edited in the admin.
PLANS = [("start", "Start", 18_000, 30, False), ("standard", "Standart", 33_000, 60, True), ("pro", "Pro", 60_000, 120, True)]


def fill(apps, _):
    for i, (code, name, price, slides, premium) in enumerate(PLANS):
        apps.get_model("orders", "Plan").objects.get_or_create(code=code, defaults={"name": name, "price": price, "slide_limit": slides, "includes_premium": premium, "sort": i})


class Migration(migrations.Migration):
    dependencies = [("orders", "0006_plans")]
    operations = [migrations.RunPython(fill, migrations.RunPython.noop)]
