from django.db import migrations


def widen(apps, _):
    apps.get_model("catalog", "PriceRule").objects.filter(tier_id="work", max_slides=40).update(max_slides=80)


class Migration(migrations.Migration):
    dependencies = [("catalog", "0005_pages")]
    operations = [migrations.RunPython(widen, migrations.RunPython.noop)]
