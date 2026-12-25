from django.db import migrations

THEMES = [
    ("tarixiy_07", "Xiva", ["tarix", "arxitektur", "turizm", "тарих", "архитектур", "туризм", "истор"]),
    ("tabiat_07", "Ko‘l", ["geogr", "ekolog", "turizm", "географ", "эколог", "туризм"]),
    ("tech_07", "Koinot", ["astronom", "fizika", "informat", "астроном", "физика", "информат"]),
    ("akademik_07", "Fasad", ["iqtisod", "menej", "huquq", "иқтисод", "менеж", "ҳуқуқ", "эконом", "прав"]),
    ("minimal_07", "Oqshom", ["psixolog", "falsafa", "adabiyot", "психолог", "фалсафа", "адабиёт", "философ", "литерат"]),
    ("ijodiy_07", "Qalamlar", ["san’at", "pedagog", "dizayn", "санъат", "педагог", "дизайн", "искусств"]),
]


def fill(apps, _):
    Theme = apps.get_model("catalog", "Theme")
    for i, (code, name, subjects) in enumerate(THEMES, 36):
        Theme.objects.get_or_create(code=code, defaults={"family": code[:-3], "name": name, "tier": "premium", "package_key": code, "subjects": subjects, "sort": i})


class Migration(migrations.Migration):
    dependencies = [("catalog", "0009_six_more_themes")]
    operations = [migrations.RunPython(fill, migrations.RunPython.noop)]
