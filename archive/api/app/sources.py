"""Real references only: every entry is a published record returned by Crossref."""

import logging

import httpx

log = logging.getLogger("yopdim.sources")


def find_references(queries: list[str], limit: int = 5) -> list[str]:
    found: dict[str, str] = {}
    try:
        with httpx.Client(timeout=8) as c:
            for q in queries[:3]:
                r = c.get("https://api.crossref.org/works", params={
                    "query.bibliographic": q[:150], "rows": 3,
                    "filter": "type:journal-article,from-pub-date:2015",
                    "select": "DOI,title,author,issued,container-title"})
                r.raise_for_status()
                for it in r.json()["message"]["items"]:
                    line = _format(it)
                    if line:
                        found.setdefault(it["DOI"], line)
    except (httpx.HTTPError, KeyError, ValueError) as e:
        log.warning("reference lookup failed: %s", type(e).__name__)
    return list(found.values())[:limit]


def _format(it: dict) -> str | None:
    title = (it.get("title") or [""])[0].strip()
    authors = [a.get("family", "") for a in it.get("author", []) if a.get("family")]
    year = ((it.get("issued") or {}).get("date-parts") or [[None]])[0][0]
    if not (title and authors and year):
        return None
    who = ", ".join(authors[:2]) + (" et al." if len(authors) > 2 else "")
    title = title if len(title) <= 110 else title[:107].rstrip() + "..."
    return f"{who} ({year}). {title}. doi.org/{it['DOI']}"
