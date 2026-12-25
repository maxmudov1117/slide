"""Measures text against the placeholder it goes into. Nothing here ever shrinks a font."""

from dataclasses import dataclass

from .theme import Theme

A = "{http://schemas.openxmlformats.org/drawingml/2006/main}"
SAFETY = 1.04  # PowerPoint and LibreOffice break lines slightly differently


@dataclass(frozen=True)
class Box:
    """Everything that decides whether text fits, read from the layout itself."""

    width: float
    height: float
    size: float
    role: str
    bold: bool
    gap: float
    line: float

    @classmethod
    def of(cls, ph) -> "Box":
        body = ph._element.txBody
        lvl = body.find(f"{A}lstStyle/{A}lvl1pPr")
        rpr = lvl.find(A + "defRPr")
        inset = int(body.find(A + "bodyPr").get("lIns", 91440)) * 2
        role = "major" if rpr.find(A + "latin").get("typeface").startswith("+mj") else "minor"
        after = lvl.find(f"{A}spcAft/{A}spcPts")
        return cls(
            width=(ph.width - inset - int(lvl.get("marL", 0))) / 12700, height=(ph.height - inset) / 12700,
            size=int(rpr.get("sz")) / 100, role=role, bold=rpr.get("b") == "1",
            gap=int(after.get("val")) / 100 if after is not None else 0,
            line=int(lvl.find(f"{A}lnSpc/{A}spcPct").get("val")) / 100000,
        )

    def resized(self, width: float) -> "Box":
        return Box(width, self.height, self.size, self.role, self.bold, self.gap, self.line)


def count_lines(text: str, box: Box, theme: Theme) -> int:
    lines = 0
    for part in text.split("\n"):
        lines, used = lines + 1, 0.0
        space = theme.width(" ", box.size, box.role, box.bold)
        for word in part.split():
            w = theme.width(word, box.size, box.role, box.bold) * SAFETY
            if w > box.width:
                return 10_000  # one word is wider than the box: no wrapping can help
            if used and used + space + w > box.width:
                lines, used = lines + 1, w
            else:
                used += (space if used else 0) + w
    return lines


def needed(paragraphs: list[str], box: Box, theme: Theme) -> float:
    lines = sum(count_lines(p, box, theme) for p in paragraphs)
    return lines * box.size * theme.line_height(box.role, box.bold) * box.line + box.gap * (len(paragraphs) - 1)


def fits(paragraphs: list[str], box: Box, theme: Theme) -> bool:
    return needed(paragraphs, box, theme) <= box.height
