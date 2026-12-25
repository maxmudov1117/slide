"""Real references. The student's own come first; the rest are looked up in Crossref, an open register of published works.
The AI only chooses what to search for and which of the found records fit: it never writes a reference itself."""

import html
import logging
import re
import time
from datetime import date

import httpx

from .labels import LABELS
from .schema import Ref

log = logging.getLogger(__name__)
API = "https://api.crossref.org/works"
KINDS = "type:journal-article,type:book,type:monograph,type:book-chapter,type:proceedings-article"
SINCE = 2005
LAW = re.compile(r"qonun|farmon|qaror|konstitutsi|kodeks|қонун|фармон|қарор|конституц|кодекс|закон|указ|постановл|\blaw\b|decree|constitution", re.I)
WEB = re.compile(r"https?://|www\.|\b[\w-]+\.(uz|com|org|ru|net)\b", re.I)
UZBEK = re.compile(r"o[ʻ‘'`’]|g[ʻ‘'`’]|[ўқғҳ]|ish(ni|lar|ga)\b|lar(i|ni|da)", re.I)


def given(text: str) -> list[Ref]:
    """One reference a line, exactly as the student wrote it, only without their own numbering."""
    out = []
    for line in text.splitlines():
        line = re.sub(r"^\s*(\d{1,3}[.)]|[-–•*])\s*", "", line).strip()
        if len(line) >= 5:
            out.append(Ref(group="law" if LAW.search(line) else "web" if WEB.search(line) and "doi.org" not in line and "//" not in line.replace("://", "") else "local", text=line[:400], url=(m[0].rstrip(".,;)") if (m := re.search(r"https?://\S+", line)) else "")))
    return out[:25]


def official(language: str) -> list[Ref]:
    """Documents and sites that exist for certain and suit any subject; checked by hand."""
    L = LABELS[language]
    return [Ref(group="law", text=L["src_constitution"], url="https://lex.uz/docs/6445145"), Ref(group="law", text=L["src_strategy"], url="https://lex.uz/docs/6600413"),
            Ref(group="web", text=L["src_lex"], url="https://lex.uz"), Ref(group="web", text=L["src_stat"], url="https://stat.uz")]


def _clean(text: str) -> str:
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", html.unescape(html.unescape(text or "")))).strip(" .")


def reference(x: dict, language: str) -> Ref | None:
    """A Crossref record in the form used in Uzbek courseworks. Records without a title, an author or a year are left out."""
    L, title = LABELS[language], _clean((x.get("title") or [""])[0])
    names = []
    for a in (x.get("author") or [])[:3]:
        family = _clean(a.get("family") or a.get("name") or "")
        if family:
            names.append(" ".join([family.title() if family.isupper() else family, "".join(f"{w[0].upper()}." for w in _clean(a.get("given") or "").split()[:2])]).strip())
    year = ((x.get("issued") or {}).get("date-parts") or [[None]])[0][0]
    if len(title) < 10 or not names or not year or not SINCE <= year <= date.today().year:
        return None
    parts = [f"{', '.join(names)}{L['et_al'] if len(x.get('author') or []) > 3 else ''} {title}"]
    where = _clean((x.get("container-title") or [""])[0]) or _clean(x.get("publisher") or "")
    if where and where.lower() != title.lower():
        parts[0] += f" // {where}"
    parts.append(str(year))
    vol, issue = _clean(str(x.get("volume") or "")), _clean(str(x.get("issue") or ""))
    if vol or issue:
        parts.append(", ".join(v for v in (f"Vol. {vol}" if vol else "", f"№ {issue}" if issue else "") if v))
    if x.get("page"):
        parts.append(f"{L['page_short']} {_clean(x['page'])}")
    if x.get("DOI"):
        parts.append(f"DOI: {x['DOI']}")
    text = ". – ".join(parts) + "."
    return Ref(group="local" if UZBEK.search(title) else "foreign", text=text, url=f"https://doi.org/{x['DOI']}"[:400] if x.get("DOI") else "") if len(text) <= 600 else None


def _get(web: httpx.Client, params: dict) -> httpx.Response:
    """The register asks busy clients to wait a little; several courseworks may be written at the same time."""
    for pause in (2, 5, 10, None):
        r = web.get(API, params=params)
        if r.status_code != 429 or pause is None:
            break
        time.sleep(pause)
    r.raise_for_status()
    return r


def search(queries: list[str], language: str) -> list[Ref]:
    """Up to about forty different records. A register that does not answer is not a reason to stop the order."""
    lists = []
    with httpx.Client(timeout=20, headers={"User-Agent": "coursework-bibliography/1.0"}) as web:
        for q in queries:
            try:
                r = _get(web, {"query.bibliographic": q[:200], "rows": 10, "filter": f"from-pub-date:{SINCE},{KINDS}", "select": "title,author,issued,container-title,volume,issue,page,DOI,publisher"})
                lists.append([ref for x in r.json()["message"]["items"] if (ref := reference(x, language))])
            except (httpx.HTTPError, ValueError, KeyError) as e:
                log.warning("crossref: %s", type(e).__name__)
    out, seen = [], set()
    for i in range(10):  # the best of every query first
        for found in lists:
            if i < len(found):
                key = re.sub(r"\W+", "", found[i].text.split(" // ")[0]).lower()
                if key not in seen:
                    seen.add(key)
                    out.append(found[i])
    return out[:40]


def wanted(pages: int) -> int:
    """The template asks for 15-25; a short independent work needs fewer."""
    return 12 if pages < 20 else 20 if pages <= 45 else 25


def join(own: list[Ref], language: str, found: list[Ref], most: int = 25) -> list[Ref]:
    """In the order of the printed list, because the text refers to them by number."""
    have = {re.sub(r"\W+", "", r.text).lower() for r in own}
    rest = [r for r in [*official(language), *found] if re.sub(r"\W+", "", r.text).lower() not in have]
    everything = [*own, *rest][:max(most, len(own))]
    return [r for g in ("law", "local", "foreign", "web") for r in everything if r.group == g]
