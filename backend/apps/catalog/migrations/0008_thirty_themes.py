from django.db import migrations

NAMES = {"tabiat_01": ("Tabiat 01", "Barg"), "akademik_01": ("Akademik 01", "Klassik"), "minimal_01": ("Minimal 01", "Sokin"), "tech_01": ("Tech 01", "Kod"), "tarixiy_01": ("Tarixiy 01", "Girih"), "ijodiy_01": ("Ijodiy 01", "Blok")}
# code, name, premium, beginnings of subject names (Uzbek and Russian). The order mixes the families in the gallery.
THEMES = [
    ("tabiat_02", "Tog‘lar", False, ["geogr", "turizm", "ekolog", "географ", "туризм", "эколог"]),
    ("akademik_02", "Ustunlar", False, ["huquq", "siyosat", "falsafa", "ҳуқуқ", "сиёсат", "фалсафа", "прав", "полит", "философ"]),
    ("minimal_02", "Halqa", False, ["psixolog", "sotsiolog", "mantiq", "психолог", "социолог", "мантиқ", "логик"]),
    ("tech_02", "Plata", False, ["elektron", "robot", "informat", "электрон", "робот", "информат"]),
    ("tarixiy_02", "Adras", True, ["madaniyat", "san’at", "etnograf", "маданият", "санъат", "этнограф", "культур", "искусств"]),
    ("ijodiy_02", "Shakllar", True, ["dizayn", "san’at", "arxitektur", "дизайн", "санъат", "архитектур", "искусств"]),
    ("tabiat_03", "To‘lqin", False, ["geogr", "fizika", "gidrolog", "географ", "физика", "гидролог"]),
    ("akademik_03", "Kutubxona", True, ["filolog", "pedagog", "adabiyot", "филолог", "педагог", "адабиёт", "литерат"]),
    ("minimal_03", "Tun", True, ["menej", "market", "менеж", "маркет"]),
    ("tech_03", "Panjara", True, ["kimyo", "muhandis", "material", "кимё", "муҳандис", "материал", "хими", "инженер"]),
    ("tarixiy_03", "Koshin", True, ["tarix", "arxitektur", "turizm", "тарих", "архитектур", "туризм", "истор"]),
    ("ijodiy_03", "Tezlik", True, ["sport", "market", "logist", "спорт", "маркет", "логист"]),
    ("tabiat_04", "Novda", True, ["biolog", "agro", "farmats", "биолог", "агро", "фармац"]),
    ("akademik_04", "Daftar", False, ["pedagog", "boshlang", "metodik", "педагог", "бошланғ", "методик", "началь"]),
    ("minimal_04", "Nafas", False, ["psixolog", "pedagog", "tibb", "психолог", "педагог", "тибб", "медиц"]),
    ("tech_04", "Signal", True, ["fizika", "matemat", "telekom", "физика", "математ", "телеком"]),
    ("tarixiy_04", "Qo‘lyozma", False, ["tarix", "adabiyot", "din", "тарих", "адабиёт", "дин", "истор", "литерат", "религи"]),
    ("ijodiy_04", "Suhbat", False, ["til", "jurnal", "muloqot", "тил", "журнал", "мулоқот", "язык"]),
    ("tabiat_05", "Hujayra", False, ["tibb", "biolog", "kimyo", "тибб", "биолог", "кимё", "медиц", "хими"]),
    ("akademik_05", "O‘sish", False, ["iqtisod", "moliya", "buxgalter", "bank", "иқтисод", "молия", "бухгалтер", "банк", "эконом", "финанс"]),
    ("minimal_05", "Ramka", False, ["san’at", "madaniyat", "etika", "санъат", "маданият", "этика", "искусств", "культур"]),
    ("tech_05", "Chizma", True, ["muhandis", "arxitektur", "qurilish", "муҳандис", "архитектур", "қурилиш", "инженер", "строит"]),
    ("tarixiy_05", "Ravoq", False, ["arxitektur", "turizm", "tarix", "архитектур", "туризм", "тарих", "истор"]),
    ("ijodiy_05", "Nuqtalar", True, ["reklama", "kino", "media", "реклама", "кино", "медиа"]),
]


def fill(apps, _):
    Theme = apps.get_model("catalog", "Theme")
    for code, (old, new) in NAMES.items():
        Theme.objects.filter(code=code, name=old).update(name=new)  # a name changed by the owner stays
    for i, (code, name, premium, subjects) in enumerate(THEMES, 6):
        Theme.objects.get_or_create(code=code, defaults={"family": code[:-3], "name": name, "tier": "premium" if premium else "simple", "package_key": code, "subjects": subjects, "sort": i})


class Migration(migrations.Migration):
    dependencies = [("catalog", "0007_panel_labels")]
    operations = [migrations.RunPython(fill, migrations.RunPython.noop)]
