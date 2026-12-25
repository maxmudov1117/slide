"""Slide content schema. The AI fills these fields; the theme decides everything visual."""

import re
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, StringConstraints, model_validator

NEEDS_SOURCE = "[manba kerak]"


def Text(limit: int, least: int = 1):
    return Annotated[str, StringConstraints(strip_whitespace=True, min_length=least, max_length=limit)]


def Items(limit: int, least: int, most: int):
    return Annotated[list[Text(limit)], Field(min_length=least, max_length=most)]


class Base(BaseModel):
    model_config = ConfigDict(extra="forbid")
    notes: str = Field(default="", max_length=600)


class Title(Base):
    layout: Literal["title"]
    title: Text(90)
    subtitle: str = Field(default="", max_length=120)


class Agenda(Base):
    layout: Literal["agenda"]
    title: Text(60)
    items: Items(60, 3, 8)


class Section(Base):
    layout: Literal["section"]
    number: Text(4)
    title: Text(70)
    text: str = Field(default="", max_length=120)


class TextSlide(Base):
    layout: Literal["text"]
    title: Text(70)
    items: Items(110, 2, 5)


class Column(BaseModel):
    model_config = ConfigDict(extra="forbid")
    heading: Text(35)
    items: Items(60, 2, 4)


class TwoColumn(Base):
    layout: Literal["two_column"]
    title: Text(70)
    columns: Annotated[list[Column], Field(min_length=2, max_length=2)]


class ImageText(Base):
    layout: Literal["image_text"]
    title: Text(70)
    image: Text(300)  # path or storage key, never invented by the AI
    credit: Text(80)
    text: Text(260)


class Table(Base):
    layout: Literal["table"]
    title: Text(70)
    rows: Annotated[list[Items(40, 2, 4)], Field(min_length=2, max_length=6)]
    source: str = Field(default="", max_length=120)

    @model_validator(mode="after")
    def _same_width(self):
        if len({len(r) for r in self.rows}) != 1:
            raise ValueError("every table row needs the same number of cells")
        if len(self.rows[0]) == 4 and any(len(c) > 28 for r in self.rows for c in r):
            raise ValueError("with 4 columns a table cell holds at most 28 characters")
        return self


class Point(BaseModel):
    model_config = ConfigDict(extra="forbid")
    label: Text(24)
    value: float


class Chart(Base):
    layout: Literal["chart"]
    title: Text(70)
    kind: Literal["bar", "line", "pie"]
    unit: str = Field(default="", max_length=40)
    points: Annotated[list[Point], Field(min_length=2, max_length=6)]
    source: Text(120)  # numbers without a source must say NEEDS_SOURCE

    @model_validator(mode="after")
    def _pie(self):
        if self.kind == "pie" and any(p.value <= 0 for p in self.points):
            raise ValueError("pie values must be positive")
        return self


class Criterion(BaseModel):
    model_config = ConfigDict(extra="forbid")
    name: Text(24)
    left: Text(45)
    right: Text(45)


class Comparison(Base):
    layout: Literal["comparison"]
    title: Text(70)
    left: Text(30)
    right: Text(30)
    criteria: Annotated[list[Criterion], Field(min_length=2, max_length=4)]


class Step(BaseModel):
    model_config = ConfigDict(extra="forbid")
    when: Text(16)
    text: Text(70)


class Timeline(Base):
    layout: Literal["timeline"]
    title: Text(70)
    steps: Annotated[list[Step], Field(min_length=3, max_length=5)]


class Quote(Base):
    layout: Literal["quote"]
    text: Text(220)
    author: Text(60)
    source: Text(120)


class Summary(Base):
    layout: Literal["summary"]
    title: Text(60)
    items: Items(100, 2, 4)


Slide = Annotated[
    Title | Agenda | Section | TextSlide | TwoColumn | ImageText | Table | Chart | Comparison | Timeline | Quote | Summary,
    Field(discriminator="layout"),
]
LAYOUTS = ("title", "agenda", "section", "text", "two_column", "image_text", "table", "chart", "comparison",
           "timeline", "quote", "summary")


class Deck(BaseModel):
    model_config = ConfigDict(extra="forbid")
    subject: Text(100, 2)
    language: Literal["uz-Latn", "uz-Cyrl", "ru", "en"]
    author: str = Field(default="", max_length=80)
    organization: str = Field(default="", max_length=120)
    slides: Annotated[list[Slide], Field(min_length=5, max_length=32)]  # 30 ordered + 2 from splitting

    @model_validator(mode="after")
    def _structure(self):
        kinds = [s.layout for s in self.slides]
        if kinds[0] != "title" or kinds.count("title") != 1:
            raise ValueError("the deck starts with its only title slide")
        for i in range(len(kinds) - 2):
            if kinds[i] == kinds[i + 1] == kinds[i + 2]:
                raise ValueError(f"slides {i + 1}-{i + 3} repeat the layout '{kinds[i]}'")
        return self


_STAT = re.compile(r"\d[\d\s.,]*\s?(%|foiz|фоиз|процент|percent|mln|mlrd|trln|ming|млн|млрд|трлн|минг|тыс|million|billion|trillion|thousand|so[‘'’]m|сўм|сум|dollar|доллар|\$)", re.I)


def unsourced_numbers(deck: Deck) -> list[tuple[int, str]]:
    """Statistics written into plain text have no source field, so a person must look at them."""
    found = []
    for n, s in enumerate(deck.slides, 1):
        # the agenda only repeats titles that are checked on their own slides
        if s.layout in ("chart", "quote", "agenda") or (s.layout == "table" and s.source and NEEDS_SOURCE not in s.source):
            continue
        for text in _strings(s.model_dump(exclude={"notes", "layout", "image", "credit"})):
            if _STAT.search(text) and NEEDS_SOURCE not in text:
                found.append((n, text))
    return found


def mark_numbers(slide: Slide) -> None:
    """A statistic the model gives without a real source is not printed as a fact: in a table the mark takes its place, in a sentence it follows."""
    if slide.layout == "table" and (not slide.source or NEEDS_SOURCE in slide.source):
        slide.rows = [slide.rows[0], *[[c if not _STAT.search(c) else NEEDS_SOURCE for c in r] for r in slide.rows[1:]]]
    for x in [slide, *getattr(slide, "columns", [])]:
        limit = 110 if slide.layout == "text" else 100 if slide.layout == "summary" else 60
        if slide.layout in ("text", "summary", "two_column") and hasattr(x, "items"):
            x.items = [i if not _STAT.search(i) or NEEDS_SOURCE in i else f"{i.rstrip('. ')} {NEEDS_SOURCE}" if len(i) + 15 <= limit else _STAT.sub(NEEDS_SOURCE, i)[:limit] for i in x.items]


_LOOSE_MARK = re.compile(r"\s*\[manba kerak\][.,;]?\s*$")


def without_loose_marks(value, key: str = ""):
    """The mark belongs to a figure or to a source line. Behind a plain sentence it only tells the committee that nobody checked the slide."""
    if isinstance(value, dict):
        return {k: without_loose_marks(v, k) for k, v in value.items()}
    if isinstance(value, list):
        return [without_loose_marks(v, key) for v in value]
    if isinstance(value, str) and key != "source" and value.strip() != NEEDS_SOURCE and not re.search(r"\d", value):
        return _LOOSE_MARK.sub("", value)
    return value


def _strings(value):
    if isinstance(value, str):
        yield value
    elif isinstance(value, dict):
        for v in value.values():
            yield from _strings(v)
    elif isinstance(value, list):
        for v in value:
            yield from _strings(v)
