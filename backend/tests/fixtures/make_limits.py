"""Decks with every field at its maximum length, in four scripts: the hardest case for the layout."""
import json
from itertools import cycle
from pathlib import Path

WORDS = {
    "uz-Latn": "O‘zbekiston iqtisodiyotida raqamli texnologiyalarni joriy etishning asosiy yo‘nalishlari g‘oyat muhim ahamiyatga ega",
    "uz-Cyrl": "Ўзбекистон иқтисодиётида рақамли технологияларни жорий этишнинг асосий йўналишлари ғоят муҳим аҳамиятга эга",
    "ru": "Основные направления внедрения цифровых технологий в экономику предприятий имеют большое практическое значение",
    "en": "Main directions of introducing digital technologies into the national economy have great practical importance",
}


def deck(lang):
    words = WORDS[lang].split()

    def t(limit, shift=0):
        out, src = "", cycle(words[shift % len(words):] + words[:shift % len(words)])
        while True:
            w = next(src)
            if len(out) + len(w) + 1 > limit:
                return out.strip() or w[:limit]
            out += " " + w

    def many(n, limit):
        return [t(limit, i) for i in range(n)]

    return {
        "subject": t(100), "language": lang, "author": t(80), "organization": t(120), "slides": [
            {"layout": "title", "title": t(90), "subtitle": t(120, 3)},
            {"layout": "agenda", "title": t(60), "items": many(8, 60)},
            {"layout": "section", "number": "12", "title": t(70), "text": t(120, 2)},
            {"layout": "text", "title": t(70, 1), "items": many(5, 110)},
            {"layout": "image_text", "title": t(70, 2), "image": "barg.png", "credit": t(80), "text": t(260)},
            {"layout": "two_column", "title": t(70, 3), "columns": [{"heading": t(35, i), "items": many(4, 60)} for i in (0, 4)]},
            {"layout": "timeline", "title": t(70), "steps": [{"when": t(16, i + 5), "text": t(70, i)} for i in range(5)]},
            {"layout": "table", "title": t(70), "rows": [many(4, 28) for _ in range(6)], "source": t(120)},
            {"layout": "chart", "title": t(70), "kind": "bar", "unit": t(40), "points": [{"label": t(24, i), "value": 10 + i * 7} for i in range(6)], "source": t(120)},
            {"layout": "chart", "title": t(70, 2), "kind": "pie", "points": [{"label": t(24, i), "value": 10 + i * 5} for i in range(5)], "source": "[manba kerak]"},
            {"layout": "comparison", "title": t(70), "left": t(30), "right": t(30, 3), "criteria": [{"name": t(24, i), "left": t(45, i), "right": t(45, i + 2)} for i in range(4)]},
            {"layout": "quote", "text": t(220), "author": t(60), "source": t(120)},
            {"layout": "summary", "title": t(60), "items": many(4, 100)},
        ]}


if __name__ == "__main__":
    for lang in WORDS:
        (Path(__file__).parent / f"limits-{lang}.json").write_text(json.dumps(deck(lang), ensure_ascii=False, indent=1) + "\n")
