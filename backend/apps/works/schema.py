"""Coursework content. The AI fills these blocks; margins, fonts, numbering and the title page belong to the server."""

from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator

from apps.decks.schema import _STAT, NEEDS_SOURCE, Text


class Base(BaseModel):
    model_config = ConfigDict(extra="forbid")


class Paragraph(Base):
    type: Literal["p"]
    text: Text(1600)
    ref: int = Field(default=0, ge=0, description="Number of the source from the given list that deals with the subject of this paragraph; 0 when none does")

    @property
    def loose_number(self) -> bool:
        """A statistic that no source stands behind: the student is told to check it, whatever the model claims."""
        return not self.ref and bool(_STAT.search(self.text))


class Bullets(Base):
    type: Literal["list"]
    items: Annotated[list[Text(350)], Field(min_length=2, max_length=8)]


class Table(Base):
    type: Literal["table"]
    caption: Text(160)
    rows: Annotated[list[Annotated[list[Text(180)], Field(min_length=2, max_length=5)]], Field(min_length=3, max_length=9)]
    source: str = Field(default="", max_length=220)

    @model_validator(mode="after")
    def shape(self):
        if len({len(r) for r in self.rows}) != 1:
            raise ValueError("every row must have the same number of cells")
        if not self.source and any(_STAT.search(c) for r in self.rows for c in r):
            self.source = NEEDS_SOURCE
        return self


class Point(Base):
    label: Text(32)
    value: float = Field(ge=0)


class Chart(Base):
    type: Literal["chart"]
    caption: Text(160)
    unit: str = Field(default="", max_length=20)
    points: Annotated[list[Point], Field(min_length=3, max_length=8)]
    source: Text(220)


class Scheme(Base):
    type: Literal["scheme"]
    caption: Text(160)
    steps: Annotated[list[Text(80)], Field(min_length=3, max_length=6)]


class Code(Base):
    type: Literal["code"]
    caption: Text(160)
    text: Text(1500)


Block = Annotated[Paragraph | Bullets | Table | Chart | Scheme | Code, Field(discriminator="type")]


class Part(Base):
    blocks: Annotated[list[Block], Field(min_length=1, max_length=60)]

    def chars(self) -> int:
        """Rough length on paper: pictures and tables count as the text whose place they take."""
        size = {"table": 900, "chart": 900, "scheme": 700}
        return sum(size.get(b.type, 0) or (len(b.text) if hasattr(b, "text") else sum(map(len, b.items))) for b in self.blocks)


class Intro(Base):
    relevance: Annotated[list[Paragraph], Field(min_length=2, max_length=8)]
    goal: Text(600)
    tasks: Annotated[list[Text(300)], Field(min_length=4, max_length=5)]
    object: Text(400)
    subject: Text(400)
    methods: Text(600)
    value: Text(900)


class Ending(Base):
    conclusions: Annotated[list[Text(1200)], Field(min_length=3, max_length=8)]
    proposals: Annotated[list[Text(500)], Field(min_length=3, max_length=6)]


class Term(Base):
    term: Text(60)
    meaning: Text(320)


class Glossary(Base):
    terms: Annotated[list[Term], Field(min_length=15, max_length=24)]


class Ref(Base):
    group: Literal["law", "local", "foreign", "web"]
    text: Text(600)
    url: str = Field(default="", max_length=400)
    off: bool = False  # the student took it out of the list


class Sources(Base):
    items: list[Ref]


class Queries(Base):
    queries: Annotated[list[Text(120)], Field(min_length=3, max_length=6)]


class Chosen(Base):
    numbers: Annotated[list[int], Field(max_length=25)]


class Extra(Base):
    title: Text(120)
    blocks: Annotated[list[Block], Field(min_length=1, max_length=8)]


class Style(Base):
    """Agreed before the writing starts, so that every part uses the same words."""

    terms: Annotated[list[Term], Field(min_length=6, max_length=14)]


class Appendix(Base):
    items: Annotated[list[Extra], Field(min_length=1, max_length=3)]


class PlanSection(Base):
    title: Text(150)
    body: str = Field(default="", max_length=200)


class PlanChapter(Base):
    title: Text(150)
    sections: list[PlanSection]


class PlanAnswer(Base):
    allowed: bool = Field(description="false when the topic is illegal or harmful; then chapters stays empty")
    chapters: list[PlanChapter]
