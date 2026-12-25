"""Reads topics.txt: twenty different subjects in a compact form that people can edit."""
from pathlib import Path

AGENDA = {"uz-Latn": "Reja", "uz-Cyrl": "Режа", "ru": "План", "en": "Agenda"}
SUMMARY = {"uz-Latn": "Xulosa", "uz-Cyrl": "Хулоса", "ru": "Выводы", "en": "Conclusion"}


def many(text, sep=" ; "):
    return [x.strip() for x in text.split(sep) if x.strip()]


def slide(line, lang):
    kind, body = line[0], line[2:]
    if kind == "Z":
        return {"layout": "summary", "title": SUMMARY[lang], "items": many(body)}
    head, *rest = [x.strip() for x in body.split("|")]
    if kind == "T":
        return {"layout": "text", "title": head, "items": many(rest[0])}
    if kind == "S":
        return {"layout": "section", "number": head, "title": rest[0], "text": rest[1]}
    if kind == "2":
        cols = [c.split(":", 1) for c in rest]
        return {"layout": "two_column", "title": head, "columns": [{"heading": h.strip(), "items": many(i)} for h, i in cols]}
    if kind == "G":
        return {"layout": "table", "title": head, "rows": [many(r, " , ") for r in many(rest[0])]}
    if kind == "C":
        chart, unit, points, source = rest
        pts = [p.rsplit("=", 1) for p in many(points)]
        return {"layout": "chart", "title": head, "kind": chart, "unit": unit, "source": source,
                "points": [{"label": a.replace("=", " = "), "value": float(b)} for a, b in pts]}
    if kind == "V":
        left, right, rows = rest
        crit = [r.split(":", 1) for r in many(rows)]
        return {"layout": "comparison", "title": head, "left": left, "right": right,
                "criteria": [{"name": n, "left": v.split(" / ")[0].strip(), "right": v.split(" / ")[1].strip()} for n, v in crit]}
    if kind == "L":
        return {"layout": "timeline", "title": head, "steps": [dict(zip(("when", "text"), (x.strip() for x in s.rsplit(": ", 1)))) for s in many(rest[0])]}
    raise ValueError(line)


def load():
    decks = []
    for block in (Path(__file__).parent / "topics.txt").read_text().split("\n# "):
        first, *lines = [x for x in block.removeprefix("# ").splitlines() if x.strip()]
        lang, subject, title, subtitle = [x.strip() for x in first.split("|")]
        body = [slide(x, lang) for x in lines]
        agenda = [s["title"] for s in body if s["layout"] not in ("section", "summary")]
        decks.append({"subject": subject, "language": lang, "author": "Madina Yusupova", "organization": "", "slides": [
            {"layout": "title", "title": title, "subtitle": subtitle}, {"layout": "agenda", "title": AGENDA[lang], "items": agenda}, *body]})
    return decks
