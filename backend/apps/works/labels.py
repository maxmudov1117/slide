"""Fixed words of a coursework in its four languages. Uzbek Cyrillic is made from the Latin texts."""

from datetime import date

from apps.bots.cyrl import to_cyrillic

KINDS = ("kurs", "mustaqil", "loyiha")
UZ = {
    "state": "O‘ZBEKISTON RESPUBLIKASI", "ministry": "OLIY TA’LIM, FAN VA INNOVATSIYALAR VAZIRLIGI",
    "student": "“{direction}” yo‘nalishi {course}-kurs {group} talabasi", "of": "{name}ning", "subject": "{subject} fanidan", "about": "mavzusidagi", "lead": "Ilmiy rahbar:", "year": "{city} – {year} yil",
    "kurs": "KURS ISHI", "mustaqil": "MUSTAQIL ISH", "loyiha": "LOYIHA ISHI", "kurs_of": "Kurs ishining", "mustaqil_of": "Mustaqil ishning", "loyiha_of": "Loyiha ishining",
    "toc": "MUNDARIJA", "intro": "KIRISH", "chapter": "{n} BOB. {title}", "end": "XULOSA VA TAKLIFLAR", "glossary": "GLOSSARIY", "sources": "FOYDALANILGAN ADABIYOTLAR", "appendix": "ILOVALAR", "appendix_n": "{n}-ilova. {title}",
    "relevance": "Mavzuning dolzarbligi.", "goal": "{of} maqsadi:", "tasks": "{of} vazifalari:", "object": "{of} obyekti:", "subject_of": "{of} predmeti:", "methods": "{of} metodlari:", "value": "{of} nazariy va amaliy ahamiyati:",
    "structure": "{of} tuzilishi:", "structure_text": "ish kirish, {chapters} ta bob, {sections} ta band, xulosa va takliflar{extra} hamda foydalanilgan adabiyotlar ro‘yxatidan iborat. Umumiy hajmi {pages} sahifa.", "with_glossary": ", glossariy", "with_appendix": ", ilovalar",
    "conclusions": "Xulosalar", "proposals": "Takliflar", "table": "{n}-jadval. {caption}", "figure": "{n}-rasm. {caption}", "source": "Manba: {text}", "need": "[manba kerak]", "need_stat": "Shu raqamni rasmiy manba bo‘yicha tekshiring", "see": "Qarang: {text}", "et_al": " va boshqalar", "page_short": "B.",
    "src_constitution": "O‘zbekiston Respublikasining Konstitutsiyasi. – Toshkent, 2023.", "src_strategy": "O‘zbekiston Respublikasi Prezidentining 2023-yil 11-sentabrdagi PF-158-son «“O‘zbekiston – 2030” strategiyasi to‘g‘risida»gi Farmoni.",
    "src_lex": "O‘zbekiston Respublikasi Qonunchilik ma’lumotlari milliy bazasi: https://lex.uz", "src_stat": "O‘zbekiston Respublikasi Milliy statistika qo‘mitasi: https://stat.uz",
    "law": "I. Me’yoriy-huquqiy hujjatlar", "local": "II. Mahalliy adabiyot va ilmiy maqolalar", "foreign": "III. Xorijiy va ilmiy manbalar", "web": "IV. Internet manbalari",
}
RU = {
    "state": "РЕСПУБЛИКА УЗБЕКИСТАН", "ministry": "МИНИСТЕРСТВО ВЫСШЕГО ОБРАЗОВАНИЯ, НАУКИ И ИННОВАЦИЙ",
    "student": "Направление «{direction}», {course}-й курс, группа {group}", "of": "Выполнил(а): {name}", "subject": "по предмету «{subject}»", "about": "", "lead": "Научный руководитель:", "year": "{city} – {year}",
    "kurs": "КУРСОВАЯ РАБОТА", "mustaqil": "САМОСТОЯТЕЛЬНАЯ РАБОТА", "loyiha": "ПРОЕКТНАЯ РАБОТА", "kurs_of": "курсовой работы", "mustaqil_of": "самостоятельной работы", "loyiha_of": "проектной работы",
    "toc": "СОДЕРЖАНИЕ", "intro": "ВВЕДЕНИЕ", "chapter": "ГЛАВА {n}. {title}", "end": "ЗАКЛЮЧЕНИЕ И ПРЕДЛОЖЕНИЯ", "glossary": "ГЛОССАРИЙ", "sources": "СПИСОК ИСПОЛЬЗОВАННОЙ ЛИТЕРАТУРЫ", "appendix": "ПРИЛОЖЕНИЯ", "appendix_n": "Приложение {n}. {title}",
    "relevance": "Актуальность темы.", "goal": "Цель {of}:", "tasks": "Задачи {of}:", "object": "Объект {of}:", "subject_of": "Предмет {of}:", "methods": "Методы {of}:", "value": "Теоретическая и практическая значимость {of}:",
    "structure": "Структура {of}:", "structure_text": "введение, глав: {chapters}, параграфов: {sections}, заключение и предложения{extra}, список литературы. Общий объём: {pages} с.", "with_glossary": ", глоссарий", "with_appendix": ", приложения",
    "conclusions": "Выводы", "proposals": "Предложения", "table": "Таблица {n}. {caption}", "figure": "Рис. {n}. {caption}", "source": "Источник: {text}", "need": "[нужен источник]", "need_stat": "Проверьте эту цифру по официальному источнику", "see": "См.: {text}", "et_al": " и др.", "page_short": "С.",
    "src_constitution": "Конституция Республики Узбекистан. – Ташкент, 2023.", "src_strategy": "Указ Президента Республики Узбекистан от 11 сентября 2023 г. № УП-158 «О Стратегии “Узбекистан – 2030”».",
    "src_lex": "Национальная база данных законодательства Республики Узбекистан: https://lex.uz", "src_stat": "Национальный комитет Республики Узбекистан по статистике: https://stat.uz",
    "law": "I. Нормативно-правовые документы", "local": "II. Отечественная литература и статьи", "foreign": "III. Зарубежные и научные источники", "web": "IV. Интернет-источники",
}
EN = {
    "state": "REPUBLIC OF UZBEKISTAN", "ministry": "MINISTRY OF HIGHER EDUCATION, SCIENCE AND INNOVATION",
    "student": "Programme “{direction}”, year {course}, group {group}", "of": "Student: {name}", "subject": "Subject: {subject}", "about": "", "lead": "Supervisor:", "year": "{city} – {year}",
    "kurs": "COURSE PAPER", "mustaqil": "INDEPENDENT WORK", "loyiha": "PROJECT WORK", "kurs_of": "of the course paper", "mustaqil_of": "of the work", "loyiha_of": "of the project",
    "toc": "CONTENTS", "intro": "INTRODUCTION", "chapter": "CHAPTER {n}. {title}", "end": "CONCLUSION AND RECOMMENDATIONS", "glossary": "GLOSSARY", "sources": "REFERENCES", "appendix": "APPENDICES", "appendix_n": "Appendix {n}. {title}",
    "relevance": "Relevance of the topic.", "goal": "Aim {of}:", "tasks": "Objectives {of}:", "object": "Object {of}:", "subject_of": "Subject {of}:", "methods": "Methods {of}:", "value": "Theoretical and practical value {of}:",
    "structure": "Structure {of}:", "structure_text": "introduction, {chapters} chapters, {sections} sections, conclusion and recommendations{extra}, and references; {pages} pages in total.", "with_glossary": ", glossary", "with_appendix": ", appendices",
    "conclusions": "Conclusions", "proposals": "Recommendations", "table": "Table {n}. {caption}", "figure": "Figure {n}. {caption}", "source": "Source: {text}", "need": "[source needed]", "need_stat": "Check this figure against an official source", "see": "See: {text}", "et_al": " et al.", "page_short": "P.",
    "src_constitution": "Constitution of the Republic of Uzbekistan. – Tashkent, 2023.", "src_strategy": "Decree of the President of the Republic of Uzbekistan No. UP-158 of 11 September 2023 “On the Strategy ‘Uzbekistan – 2030’”.",
    "src_lex": "National Database of Legislation of the Republic of Uzbekistan: https://lex.uz", "src_stat": "National Statistics Committee of the Republic of Uzbekistan: https://stat.uz",
    "law": "I. Legal documents", "local": "II. Uzbek literature and articles", "foreign": "III. International and scientific sources", "web": "IV. Online sources",
}
LABELS = {"uz-Latn": UZ, "uz-Cyrl": {k: to_cyrillic(v) for k, v in UZ.items()}, "ru": RU, "en": EN}
ROMAN = ("I", "II", "III")


def student_line(L: dict, name: str, language: str) -> str:
    """Uzbek puts the name in the genitive: Yusupova Madinaning."""
    return L["of"].format(name=name)


def this_year() -> int:
    return date.today().year
