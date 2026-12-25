from django.db import migrations

THEMES = [
    ("tabiat_06", "Shafaq", True, ["astronom", "ekolog", "geogr", "астроном", "эколог", "географ"]),
    ("akademik_06", "Gazeta", False, ["jurnal", "siyosat", "huquq", "журнал", "сиёсат", "ҳуқуқ", "полит", "прав"]),
    ("minimal_06", "Qum", False, ["psixolog", "falsafa", "etika", "психолог", "фалсафа", "этика", "философ"]),
    ("tech_06", "Metro", True, ["logist", "transport", "geogr", "логист", "транспорт", "географ"]),
    ("tarixiy_06", "Anor", True, ["san’at", "madaniyat", "adabiyot", "санъат", "маданият", "адабиёт", "искусств", "культур", "литерат"]),
    ("ijodiy_06", "Kulgich", False, ["boshlang", "pedagog", "metodik", "бошланғ", "педагог", "методик", "началь"]),
]


def fill(apps, _):
    Theme = apps.get_model("catalog", "Theme")
    for i, (code, name, premium, subjects) in enumerate(THEMES, 30):
        Theme.objects.get_or_create(code=code, defaults={"family": code[:-3], "name": name, "tier": "premium" if premium else "simple", "package_key": code, "subjects": subjects, "sort": i})


class Migration(migrations.Migration):
    dependencies = [("catalog", "0008_thirty_themes")]
    operations = [migrations.RunPython(fill, migrations.RunPython.noop)]
