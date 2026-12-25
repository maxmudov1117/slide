from django.db import migrations

# code, family, name, tier, beginnings of subject names (Uzbek and Russian)
THEMES = [
    ("tabiat_01", "tabiat", "Tabiat 01", "simple", ["biolog", "tibb", "ekolog", "kimyo", "geogr", "биолог", "тибб", "эколог", "кимё", "географ", "медиц", "хими"]),
    ("akademik_01", "akademik", "Akademik 01", "simple", ["huquq", "pedagog", "filolog", "bank", "iqtisod", "moliya", "ҳуқуқ", "иқтисод", "молия", "прав", "эконом", "педагог", "филолог"]),
    ("minimal_01", "minimal", "Minimal 01", "simple", ["menej", "psixolog", "falsafa", "менеж", "психолог", "фалсафа", "философ"]),
    ("tech_01", "tech", "Tech 01", "premium", ["dastur", "informat", "matemat", "fizika", "muhandis", "дастур", "информат", "математ", "физика", "муҳандис", "програм", "инженер"]),
    ("tarixiy_01", "tarixiy", "Tarixiy 01", "premium", ["tarix", "adabiyot", "san’at", "madaniyat", "тарих", "адабиёт", "санъат", "маданият", "истор", "литерат", "искусств", "культур"]),
    ("ijodiy_01", "ijodiy", "Ijodiy 01", "premium", ["market", "dizayn", "til", "jurnal", "маркет", "дизайн", "журнал", "язык"]),
]


def fill(apps, _):
    Theme, PriceTier, PriceRule = (apps.get_model("catalog", m) for m in ("Theme", "PriceTier", "PriceRule"))
    for i, (code, family, name, tier, subjects) in enumerate(THEMES):
        Theme.objects.get_or_create(code=code, defaults={"family": family, "name": name, "tier": tier, "package_key": code, "subjects": subjects, "sort": i})
    for tier in ("simple", "premium"):  # 700 so'm a slide for both until the owner sets another premium price
        t, new = PriceTier.objects.get_or_create(code=tier)
        if new:
            PriceRule.objects.create(tier=t, min_slides=5, max_slides=30, amount=700, per_slide=True)


class Migration(migrations.Migration):
    dependencies = [("catalog", "0001_initial")]
    operations = [migrations.RunPython(fill, migrations.RunPython.noop)]
