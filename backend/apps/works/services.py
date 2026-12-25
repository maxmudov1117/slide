"""From an approved plan to a finished .docx. Parts are saved as they arrive, so a repeated run pays only for what is missing."""

import logging
from collections.abc import Callable
from concurrent.futures import FIRST_COMPLETED, ThreadPoolExecutor, wait

from apps.decks.ai.base import Provider
from apps.decks.schema import _STAT, NEEDS_SOURCE

from . import ai, sources
from .docx import Work
from .labels import LABELS
from .render import Result, render
from .schema import Appendix, Ending, Glossary, Intro, Paragraph, Part, Sources, Style

log = logging.getLogger(__name__)
MODELS = {"intro": Intro, "end": Ending, "sources": Sources, "glossary": Glossary, "appendix": Appendix, "style": Style}
AT_ONCE = 4
SHORT = 1  # pages that may be missing


def plan_items(b: ai.WorkBrief, chapters) -> list[dict]:
    """The outline the student sees. `layout` holds the kind of the row; fixed rows have fixed words."""
    L = LABELS[b.language]
    rows = [{"title": L["intro"], "body": "", "layout": "intro"}]
    for c in chapters:
        rows.append({"title": c.title, "body": "", "layout": "chapter"})
        rows += [{"title": s.title, "body": s.body, "layout": "section"} for s in c.sections]
    rows.append({"title": L["end"], "body": "", "layout": "end"})
    if b.glossary:
        rows.append({"title": L["glossary"], "body": "", "layout": "glossary"})
    rows.append({"title": L["sources"], "body": "", "layout": "sources"})
    if b.appendix:
        rows.append({"title": L["appendix"], "body": "", "layout": "appendix"})
    return rows


def sections_of(items: list[dict]) -> list[dict]:
    out, chapter, number = [], 0, 0
    for x in items:
        if x["layout"] == "chapter":
            chapter, number = chapter + 1, 0
        elif x["layout"] == "section":
            number += 1
            out.append({"chapter": chapter, "number": number, "title": x["title"], "body": x["body"]})
    return out


def find_sources(p: Provider, b: ai.WorkBrief, plan: list[dict], record) -> Sources:
    """The student's own references, then real records from Crossref that the AI finds suitable."""
    own, found = sources.given(b.sources), []
    if len(own) < sources.wanted(b.pages):
        queries = [b.topic, *ai.make_queries(p, b, plan, record).queries]
        found = sources.search(queries, b.language)
        if found:
            picked = dict.fromkeys(ai.choose_sources(p, b, plan, [x.text for x in found], record).numbers)
            found = [found[n - 1] for n in picked]
    return Sources(items=sources.join(own, b.language, found, sources.wanted(b.pages)))


def write(provider: Provider, b: ai.WorkBrief, items: list[dict], done: dict, save: Callable[[dict], None], record, remarks: dict[int, dict] | None = None) -> dict:
    """Fill `done` with every missing part, in an order that keeps the work in one piece: sources and terms, the first chapter,
    the second one with the first in mind, the introduction, then an answer to each of its tasks.
    AI calls run in threads; the database is touched only here, in the caller's thread."""
    plan, size, remarks = sections_of(items), ai.budget(b), remarks or {}

    def step(jobs: dict) -> None:
        _run({k: f for k, f in jobs.items() if k not in done}, done, save, record)

    def gist(which) -> list[str]:
        return [done[f"s{i}"]["blocks"][-1]["text"][:900] for i in which]

    step({"sources": lambda r: find_sources(provider, b, plan, r), "style": lambda r: ai.make_style(provider, b, plan, r)})
    refs = [x["text"] for x in done["sources"]["items"]]
    terms = [f"{x['term']} – {x['meaning']}" for x in done["style"]["terms"]]
    first, second = ([i for i, x in enumerate(plan) if x["chapter"] == n] for n in (1, 2))
    jobs = {f"s{i}": lambda r, i=i: ai.make_section(provider, b, plan, i, size["section"], refs, r, terms, (), remarks.get(i)) for i in first}
    if b.glossary:
        jobs["glossary"] = lambda r: ai.make_glossary(provider, b, terms, r)
    if b.appendix:
        jobs["appendix"] = lambda r: ai.make_appendix(provider, b, r)
    step(jobs)
    step({f"s{i}": lambda r, i=i: ai.make_section(provider, b, plan, i, size["section"], refs, r, terms, gist(first), remarks.get(i)) for i in second})
    step({"intro": lambda r: ai.make_intro(provider, b, plan, size["intro"], refs, gist(range(len(plan))), r)})
    step({"end": lambda r: ai.make_ending(provider, b, plan, gist(range(len(plan))), done["intro"]["tasks"], size["end"], r)})
    return done


def _run(jobs: dict, done: dict, save, record) -> None:
    def one(f):
        used = []
        try:
            return f(used.append).model_dump(), used, None
        except Exception as e:
            return None, used, e

    pool, failure = ThreadPoolExecutor(AT_ONCE), None
    try:
        left = {pool.submit(one, f): k for k, f in jobs.items()}
        while left:
            ready, _ = wait(left, return_when=FIRST_COMPLETED)
            for fut in ready:
                key, (part, used, error) = left.pop(fut), fut.result()
                for u in used:
                    record(u)
                if error:
                    failure = failure or error
                else:
                    done[key] = part
                    save(done)
            if failure:
                left = {f: k for f, k in left.items() if not f.cancel()}  # what already runs is paid for, so keep it
    finally:
        pool.shutdown(wait=False, cancel_futures=True)
    if failure:
        raise failure


def checklist(items: list[dict], done: dict) -> list[dict]:
    """Places the student must look at before handing the work in."""
    out, names = [], [f"{x['chapter']}.{x['number']}. {x['title']}" for x in sections_of(items)]
    parts = [(names[i], done[f"s{i}"]["blocks"]) for i in range(len(names)) if f"s{i}" in done]
    if "intro" in done:
        parts.insert(0, (items[0]["title"], done["intro"]["relevance"]))
    for where, blocks in parts:
        for x in blocks:
            if x["type"] == "p" and Paragraph.model_validate(x).loose_number:
                hit = _STAT.search(x["text"])
                out.append({"where": where, "kind": "number", "text": x["text"][max(0, hit.start() - 70):hit.end() + 30].strip()})
            elif NEEDS_SOURCE in str(x):
                out.append({"where": where, "kind": "source", "text": x.get("caption") or x.get("text", "")[:120]})
    return out


def assemble(b: ai.WorkBrief, items: list[dict], done: dict, info: dict) -> Work:
    parts, chapters = iter(range(len(sections_of(items)))), []
    for x in items:
        if x["layout"] == "chapter":
            chapters.append((x["title"], []))
        elif x["layout"] == "section":
            chapters[-1][1].append((x["title"], Part.model_validate(done[f"s{next(parts)}"])))
    extra = {k: MODELS[k].model_validate(done[k]) for k in ("glossary", "appendix") if k in done}
    return Work(b.language, b.kind, b.subject, b.topic, info, chapters, Intro.model_validate(done["intro"]), Ending.model_validate(done["end"]), Sources.model_validate(done["sources"]), **extra)


def build(provider_of: Callable[[], Provider], b: ai.WorkBrief, items: list[dict], done: dict, info: dict, save, record, only: list[int] | None = None) -> Result:
    """Render, and when the file is shorter than the pages that were ordered, let the sections grow, at most twice.
    After a rewrite `only` the rewritten ones may grow: the student has accepted the rest."""
    r = render(assemble(b, items, done, info))
    plan = sections_of(items)
    which = range(len(plan)) if only is None else only
    for _ in range(2):
        missing = b.pages - r.pages
        if missing <= SHORT:
            break
        add = missing * ai.PAGE // len(which) + 200
        grown = {f"s{i}": lambda rec, i=i, add=add: ai.extend_section(provider_of(), b, plan[i]["title"], Part.model_validate(done[f"s{i}"]), add, rec) for i in which}
        _run(grown, done, save, record)
        r = render(assemble(b, items, done, info))
    if abs(b.pages - r.pages) > 3:
        log.warning("coursework: %s pages ordered, %s made", b.pages, r.pages)
    return r
