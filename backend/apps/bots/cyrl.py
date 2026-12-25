"""Uzbek Latin -> Cyrillic for our own interface texts. Names of products and formats stay as they are."""

import re

KEEP = re.compile(r"\{[^}]*\}|https?://\S+|@\w+|/\w+|\b(?:Yopdim|PowerPoint|PPTX|PDF|SL-\d+|SL|DOCX|Telegram|Google|Word)\b")
PAIRS = [("O‘", "Ў"), ("o‘", "ў"), ("G‘", "Ғ"), ("g‘", "ғ"), ("SH", "Ш"), ("Sh", "Ш"), ("sh", "ш"), ("CH", "Ч"), ("Ch", "Ч"), ("ch", "ч"),
         ("YO", "Ё"), ("Yo", "Ё"), ("yo", "ё"), ("YU", "Ю"), ("Yu", "Ю"), ("yu", "ю"), ("YA", "Я"), ("Ya", "Я"), ("ya", "я"), ("YE", "Е"), ("Ye", "Е"), ("ye", "е")]
ONE = dict(zip("ABDEFGHIJKLMNOPQRSTUVXYZabdefghijklmnopqrstuvxyz’", "АБДЕФГҲИЖКЛМНОПҚРСТУВХЙЗабдефгҳижклмнопқрстувхйзъ"))


def _word(text: str) -> str:
    text = re.sub(r"(?<![A-Za-z‘’])E", "Э", text)
    text = re.sub(r"(?<![A-Za-z‘’])e", "э", text)
    text = re.sub(r"(?<=[aeiou])e", "э", text)
    text = re.sub(r"([Yy])o‘", lambda m: ("Й" if m[1] == "Y" else "й") + "ў", text)
    for a, b in PAIRS:
        text = text.replace(a, b)
    return "".join(ONE.get(c, c) for c in text)


def to_cyrillic(text: str) -> str:
    out, at = [], 0
    for m in KEEP.finditer(text):
        out += [_word(text[at:m.start()]), m[0]]
        at = m.end()
    return "".join(out) + _word(text[at:])
