"""Sample coursework text for TEST_MODE; the amount of text follows the request so that page counts can be tried out."""

from apps.bots.cyrl import to_cyrillic

UZ = {
    "chapters": ["Mavzuning nazariy va huquqiy asoslari", "Mavzuning amaliy tahlili va takomillashtirish yo‘llari"],
    "sections": [["Asosiy tushunchalar, mohiyati va tasnifi", "Huquqiy-me’yoriy va uslubiy asoslari", "Mahalliy va xorijiy tajriba qiyosi"], ["Sohadagi hozirgi holat tahlili", "Amaliy namunalar va hisob-kitoblar", "Muammolar va takomillashtirish yo‘llari"]],
    "about": "Namuna: bu bandda nima yozilishi ikki qatorda ko‘rsatiladi",
    "text": ["Bu namuna matn: haqiqiy AI ulanganda shu yerda mavzuga oid fikr bo‘ladi.", "Har bir xatboshi bitta fikrni ochib beradi va keyingisiga bog‘lanadi.", "Talaba matnni o‘qib chiqadi, o‘z misollarini qo‘shadi va manbalarni tekshiradi.", "Tushunchalar avval ta’riflanadi, keyin ular o‘rtasidagi bog‘liqlik ko‘rsatiladi.", "Shu tartib ishni himoya qilishda savollarga aniq javob berishga yordam beradi."],
    "table": "Mezonlar bo‘yicha qiyosiy tahlil (namuna)", "head": ["Mezon", "Birinchi yondashuv", "Ikkinchi yondashuv"], "cell": ["Mezon", "Namuna izoh", "Namuna izoh"],
    "scheme": "Ish bosqichlari", "steps": ["Muammoni aniqlash", "Ma’lumot to‘plash", "Tahlil qilish", "Yechim taklif etish"], "chart": "Namunaviy hisob: ko‘rsatkichlar taqqoslanishi", "point": "Ko‘rsatkich", "source": "Raqamlar namuna uchun [manba kerak]",
    "goal": "mavzuning nazariy asoslarini yoritish va amaliy takliflar ishlab chiqish.", "task": "namuna vazifa: tushunchalarni o‘rganish va tahlil qilish;", "object": "mavzuga oid jarayonlar.", "subject": "shu jarayonlardagi munosabatlar va usullar.",
    "methods": "tahlil, taqqoslash, umumlashtirish.", "value": "xulosalardan o‘quv jarayonida foydalanish mumkin.", "term": "Atama", "meaning": "namuna ta’rif: atamaning qisqa va aniq izohi", "appendix": "Namunaviy so‘rovnoma",
}
RU = {
    "chapters": ["Теоретические и правовые основы темы", "Практический анализ и пути совершенствования"],
    "sections": [["Основные понятия, сущность и классификация", "Правовые и методические основы", "Сравнение местного и зарубежного опыта"], ["Анализ современного состояния", "Практические примеры и расчёты", "Проблемы и пути совершенствования"]],
    "about": "Образец: здесь в двух строках сказано, о чём будет параграф",
    "text": ["Это образец текста: с подключённым ИИ здесь будет мысль по теме.", "Каждый абзац раскрывает одну мысль и связан со следующим.", "Студент читает текст, добавляет свои примеры и проверяет источники.", "Сначала даются определения, затем показана связь между понятиями.", "Такой порядок помогает точно отвечать на вопросы при защите."],
    "table": "Сравнение по критериям (образец)", "head": ["Критерий", "Первый подход", "Второй подход"], "cell": ["Критерий", "Пример пояснения", "Пример пояснения"],
    "scheme": "Этапы работы", "steps": ["Определить проблему", "Собрать данные", "Провести анализ", "Предложить решение"], "chart": "Условный расчёт: сравнение показателей", "point": "Показатель", "source": "Числа условные [manba kerak]",
    "goal": "раскрыть теоретические основы темы и разработать практические предложения.", "task": "пример задачи: изучить и проанализировать понятия;", "object": "процессы, связанные с темой.", "subject": "отношения и методы в этих процессах.",
    "methods": "анализ, сравнение, обобщение.", "value": "выводы можно использовать в учебном процессе.", "term": "Термин", "meaning": "пример определения: краткое и точное пояснение", "appendix": "Пример анкеты",
}
EN = {
    "chapters": ["Theoretical and legal background of the topic", "Practical analysis and ways to improve"],
    "sections": [["Key concepts and classification", "Legal and methodological basis", "Local and international experience"], ["Analysis of the present situation", "Worked examples and calculations", "Problems and ways to improve"]],
    "about": "Sample: two lines tell what this section will say",
    "text": ["This is sample text: with the real AI there will be a point about the topic here.", "Every paragraph develops one idea and leads to the next.", "The student reads the text, adds examples and checks the sources.", "Terms are defined first, then the links between them are shown.", "This order helps to answer questions clearly at the defence."],
    "table": "Comparison by criteria (sample)", "head": ["Criterion", "First approach", "Second approach"], "cell": ["Criterion", "Sample note", "Sample note"],
    "scheme": "Stages of the work", "steps": ["Define the problem", "Collect data", "Analyse", "Propose a solution"], "chart": "Worked example: indicators compared", "point": "Indicator", "source": "Example values [manba kerak]",
    "goal": "to present the theory of the topic and develop practical proposals.", "task": "sample objective: study and analyse the concepts;", "object": "processes related to the topic.", "subject": "relations and methods in these processes.",
    "methods": "analysis, comparison, generalisation.", "value": "the conclusions can be used in teaching.", "term": "Term", "meaning": "sample definition: a short and exact explanation", "appendix": "Sample questionnaire",
}


def _cyr(v):
    return to_cyrillic(v).replace("[манба керак]", "[manba kerak]") if isinstance(v, str) else [_cyr(x) for x in v]


W = {"uz-Latn": UZ, "uz-Cyrl": {k: _cyr(v) for k, v in UZ.items()}, "ru": RU, "en": EN}


def answer(d: dict) -> dict:
    w, part = W[d["language"]], d["part"]

    many = len(part.get("sources", []))
    first = 3 * int(part["number"][0]) + int(part["number"][2]) if part["kind"] == "section" else 0

    def paras(chars: int, cites: int = 0) -> list[dict]:
        out, i = [], 0
        while chars > 150:
            text = ""
            while len(text) < min(620, chars):
                text += w["text"][i % 5] + " "
                i += 1
            out.append({"type": "p", "text": text.strip(), "ref": 1 + (len(out) + first) % many if many and len(out) < cites else 0})
            chars -= len(text)
        return out or [{"type": "p", "text": w["text"][0]}]

    table = {"type": "table", "caption": w["table"], "rows": [w["head"], *[[f"{w['cell'][0]} {i}", *w["cell"][1:]] for i in range(1, 5)]]}
    scheme = {"type": "scheme", "caption": w["scheme"], "steps": w["steps"]}
    match part["kind"]:
        case "plan":
            return {"allowed": True, "chapters": [{"title": t, "sections": [{"title": s, "body": w["about"]} for s in (w["sections"][i] + [w["scheme"]])[:part["sections"]]]} for i, t in enumerate(w["chapters"])]}
        case "section":
            extra = [table, {"type": "chart", "caption": w["chart"], "unit": "", "points": [{"label": f"{w['point']} {i}", "value": 40 + 15 * i} for i in range(1, 5)], "source": w["source"]} if part["number"].endswith("2") else scheme][:1 if part["chars"] < 2500 else 2] if part["practical"] else []
            body = paras(max(600, part["chars"] - 850 * len(extra)), 2)
            if part.get("remark"):
                body[0]["text"] = f"{part['remark']}. {body[0]['text']}"[:1500]
            return {"blocks": [*body[:1], *extra[:1], *body[1:2], *extra[1:], *body[2:], {"type": "p", "text": w["text"][4]}]}
        case "more":
            return {"blocks": paras(part["chars"])}
        case "intro":
            return {"relevance": [{"type": "p", "text": x["text"], "ref": 1 if many and i == 0 else 0} for i, x in enumerate(paras(part["chars"] * 2 // 3))][:8] + ([{"type": "p", "text": w["text"][1]}] if part["chars"] < 1200 else []),
                    "goal": w["goal"], "tasks": [w["task"]] * 4, "object": w["object"], "subject": w["subject"], "methods": w["methods"], "value": w["value"]}
        case "end":
            n = len(part["tasks"]) + 1
            return {"conclusions": [paras(max(200, (part["chars"] - 500) // n))[0]["text"][:1150] for _ in range(n)], "proposals": [w["text"][i] for i in (2, 3, 4)]}
        case "glossary":
            return {"terms": [{"term": f"{w['term']} {i}", "meaning": w["meaning"]} for i in range(1, 17)]}
        case "style":
            return {"terms": [{"term": f"{w['term']} {i}", "meaning": w["meaning"]} for i in range(1, 9)]}
        case "queries":
            return {"queries": [d["subject"], f"{d['subject']} {d['topic']}"[:120], " ".join(d["topic"].split()[:5])]}
        case "choose":
            return {"numbers": list(range(1, min(16, len(part["found"])) + 1))}
        case _:
            return {"items": [{"title": w["appendix"], "blocks": [{"type": "p", "text": part["wanted"][:1500]}, table]}]}
