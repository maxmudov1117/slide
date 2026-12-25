"""Stands in for the AI in TEST_MODE: real structure, sample text, no cost. Cannot be switched on in production."""

import json
import re
import time

from .base import Usage

WORDS = {
    "uz-Latn": {"agenda": "Reja", "end": "Xulosa", "why": "Nima uchun muhim ekani va qayerda uchrashi", "line": "Namuna matn: haqiqiy AI ulanganda shu yerda mavzuga oid fikr bo‘ladi", "a": "Afzalligi", "b": "Kamchiligi", "short": "Namuna band", "step": "bosqich", "crit": "Mezon",
                "body": ["Mavzuning dolzarbligi", "Asosiy tushunchalar", "Tarixiy rivojlanishi", "Tuzilishi va tarkibi", "Hozirgi holat", "Afzallik va kamchiliklar", "Bosqichlari", "Taqqoslash", "Amaliy misol", "Muammolar va yechimlar", "O‘zbekiston tajribasi", "Istiqbollar"]},
    "uz-Cyrl": {"agenda": "Режа", "end": "Хулоса", "why": "Нима учун муҳим экани ва қаерда учраши", "line": "Намуна матн: ҳақиқий AI уланганда шу ерда мавзуга оид фикр бўлади", "a": "Афзаллиги", "b": "Камчилиги", "short": "Намуна банд", "step": "босқич", "crit": "Мезон",
                "body": ["Мавзунинг долзарблиги", "Асосий тушунчалар", "Тарихий ривожланиши", "Тузилиши ва таркиби", "Ҳозирги ҳолат", "Афзаллик ва камчиликлар", "Босқичлари", "Таққослаш", "Амалий мисол", "Муаммолар ва ечимлар", "Ўзбекистон тажрибаси", "Истиқболлар"]},
    "ru": {"agenda": "План", "end": "Выводы", "why": "Почему это важно и где встречается", "line": "Образец текста: с подключённым ИИ здесь будет мысль по теме", "a": "Преимущество", "b": "Недостаток", "short": "Пример пункта", "step": "этап", "crit": "Критерий",
           "body": ["Актуальность темы", "Основные понятия", "История развития", "Структура и состав", "Современное состояние", "Плюсы и минусы", "Этапы", "Сравнение", "Практический пример", "Проблемы и решения", "Опыт Узбекистана", "Перспективы"]},
    "en": {"agenda": "Agenda", "end": "Conclusion", "why": "Why it matters and where it appears", "line": "Sample text: with the real AI this will be a point about the topic", "a": "Strength", "b": "Weakness", "short": "Sample point", "step": "stage", "crit": "Criterion",
           "body": ["Why the topic matters", "Key concepts", "Historical development", "Structure", "Current situation", "Strengths and weaknesses", "Stages", "Comparison", "Practical example", "Problems and solutions", "The case of Uzbekistan", "Outlook"]},
}
KINDS = ["text", "two_column", "timeline", "table", "text", "two_column", "timeline", "comparison", "text", "table", "text", "two_column"]


class DemoProvider:
    def ask(self, *, task, system, prompt, schema):
        data = json.loads(re.search(r"<student_data>\n(.*)\n</student_data>", prompt, re.S)[1])
        w = WORDS[data["language"]]
        if "part" in data:
            from apps.works.demo import answer

            time.sleep(1.5)
            out = answer(data)
        elif "slide" in data:
            out = self._shorter(data["slide"])
        elif task == "outline":
            time.sleep(1.5)
            out = self._outline(data, w)
        else:
            time.sleep(2)
            out = {f"slide_{i}": self._slide(x, w, data["approved_plan"]) for i, x in enumerate(data["approved_plan"], 1)}
        return json.dumps(out, ensure_ascii=False), Usage("demo", 0, 0)

    @staticmethod
    def _outline(d, w):
        body = [{"title": w["body"][i % 12] + (f" ({i // 12 + 1})" if i > 11 else ""), "body": w["why"], "layout": KINDS[i % 12]} for i in range(d["slides"] - 3)]
        return {"allowed": True, "items": [{"title": d["topic"][:90], "body": d["subject"], "layout": "title"}, {"title": w["agenda"], "body": "", "layout": "agenda"},
                                           *body, {"title": w["end"], "body": "", "layout": "summary"}]}

    @staticmethod
    def _slide(x, w, plan):
        kind, s = x["layout"], {"layout": x["layout"], "title": x["title"], "notes": f"{w['line']}. {w['why']}. {w['line']}"}
        lines = [x["body"][:100] or w["line"], w["line"], w["short"], w["short"]]
        if kind == "title":
            s["subtitle"] = x["body"][:120]
        elif kind == "agenda":
            s["items"] = ([p["title"][:60] for p in plan[2:-1]] + [w["short"]] * 3)[:8]
        elif kind == "section":
            s.update(number="1", text=x["body"][:120])
        elif kind == "two_column":
            s["columns"] = [{"heading": w[k], "items": [f"{w['short']} {i}" for i in (1, 2, 3)]} for k in ("a", "b")]
        elif kind == "table":
            s["rows"] = [[w["crit"], w["a"], w["b"]], *[[f"{w['crit']} {i}", w["short"], w["short"]] for i in (1, 2, 3)]]
        elif kind == "comparison":
            s.update(left=w["a"], right=w["b"], criteria=[{"name": f"{w['crit']} {i}", "left": w["short"], "right": w["short"]} for i in (1, 2, 3)])
        elif kind == "timeline":
            s["steps"] = [{"when": f"{i}-{w['step']}", "text": w["short"]} for i in (1, 2, 3, 4)]
        elif kind == "chart":
            s.update(kind="bar", points=[{"label": f"{w['crit']} {i}", "value": i} for i in (1, 2, 3)], source="[manba kerak]")
        elif kind == "quote":
            s = {"layout": "quote", "text": w["line"], "author": "—", "source": "[manba kerak]"}
        else:
            s["items"] = lines
        return s

    @staticmethod
    def _shorter(s):
        s["items"] = [i[:40] for i in s.get("items", [])][:3] or s.get("items", [])
        return {k: v for k, v in s.items() if k != "items" or v}
