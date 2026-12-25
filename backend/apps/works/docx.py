"""Coursework -> .docx by docs/KURS-ISHI-SHABLONI.txt: A4, 2.5/1.5/2/2 cm, Times New Roman 14, 1.5 lines, real footnotes and contents."""

import io
import re
from dataclasses import dataclass, field

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH as ALIGN
from docx.enum.text import WD_COLOR_INDEX, WD_TAB_ALIGNMENT, WD_TAB_LEADER
from docx.opc.constants import RELATIONSHIP_TYPE
from docx.opc.packuri import PackURI
from docx.opc.part import Part as OpcPart
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Cm, Pt, RGBColor
from lxml import etree

from apps.decks.schema import NEEDS_SOURCE

from . import figures
from .labels import LABELS, ROMAN, student_line, this_year
from .schema import Appendix, Ending, Glossary, Intro, Part, Sources

FONT = "Times New Roman"
TEXT_WIDTH = Cm(17)


@dataclass
class Work:
    language: str
    kind: str  # kurs | mustaqil | loyiha
    subject: str
    topic: str
    info: dict  # university, faculty, department, direction, course, group, name, lead, city
    chapters: list[tuple[str, list[tuple[str, Part]]]]
    intro: Intro
    ending: Ending
    sources: Sources
    glossary: Glossary | None = None
    appendix: Appendix | None = None
    pages: dict[int, int] = field(default_factory=dict)  # heading number -> page, known after the first pass
    total: int = 0


class Builder:
    def __init__(self, w: Work):
        self.w, self.L = w, LABELS[w.language]
        self.doc = Document()
        self.notes: list[str] = []
        self.headings: list[tuple[str, int]] = []
        self.tables = self.figs = 0
        self._styles()

    # ── page and styles ──
    def _styles(self) -> None:
        s = self.doc.sections[0]
        s.page_width, s.page_height = Cm(21), Cm(29.7)
        s.left_margin, s.right_margin, s.top_margin, s.bottom_margin = Cm(2.5), Cm(1.5), Cm(2), Cm(2)
        s.footer_distance = Cm(1)
        s.different_first_page_header_footer = True
        p = s.footer.paragraphs[0]
        p.alignment = ALIGN.CENTER
        p.paragraph_format.first_line_indent = Cm(0)
        self._field(p, "PAGE", "2")
        for name in ("Normal", "Heading 1", "Heading 2", "Caption"):
            st = self.doc.styles[name]
            st.font.name, st.font.size, st.font.italic = FONT, Pt(14), False
            st.font.color.rgb = RGBColor(0, 0, 0)
            fonts = st.element.get_or_add_rPr().get_or_add_rFonts()
            for a in list(fonts.attrib):
                if "Theme" in a:
                    del fonts.attrib[a]
            for a in ("ascii", "hAnsi", "cs", "eastAsia"):
                fonts.set(qn(f"w:{a}"), FONT)
            f = st.paragraph_format
            f.space_before = f.space_after = Pt(0)
            f.line_spacing = 1.5
        n = self.doc.styles["Normal"].paragraph_format
        n.alignment, n.first_line_indent, n.widow_control = ALIGN.JUSTIFY, Cm(1.25), True
        for name in ("Heading 1", "Heading 2"):
            st = self.doc.styles[name]
            st.font.bold = True
            st.paragraph_format.alignment, st.paragraph_format.first_line_indent, st.paragraph_format.keep_with_next = ALIGN.CENTER, Cm(0), True
            st.paragraph_format.space_after = Pt(8)
        self.doc.styles["Heading 2"].paragraph_format.space_before = Pt(10)
        c = self.doc.styles["Caption"]
        c.font.size, c.font.bold = Pt(12), True
        c.paragraph_format.first_line_indent, c.paragraph_format.line_spacing = Cm(0), 1.15
        lang = OxmlElement("w:lang")
        lang.set(qn("w:val"), {"uz-Latn": "uz-Latn-UZ", "uz-Cyrl": "uz-Cyrl-UZ", "ru": "ru-RU", "en": "en-GB"}[self.w.language])
        self.doc.styles["Normal"].element.rPr.append(lang)

    def _field(self, p, code: str, shown: str) -> None:
        for kind, text in (("begin", ""), ("instr", code), ("separate", ""), ("text", shown), ("end", "")):
            r = p.add_run()
            if kind == "instr":
                e = OxmlElement("w:instrText")
                e.set(qn("xml:space"), "preserve")
                e.text = f" {text} "
            elif kind == "text":
                r.text = text
                continue
            else:
                e = OxmlElement("w:fldChar")
                e.set(qn("w:fldCharType"), kind)
            r._r.append(e)

    # ── pieces ──
    def write(self, p, text: str, size: int | None = None, bold: bool = False) -> None:
        """Marks that the student has to deal with are yellow, so none is overlooked."""
        for piece in re.split(f"({re.escape(self.L['need'])}|{re.escape(NEEDS_SOURCE)})", text):
            if piece:
                r = p.add_run(self.L["need"] if piece == NEEDS_SOURCE else piece)
                r.bold = bold or None
                if size:
                    r.font.size = Pt(size)
                if piece in (self.L["need"], NEEDS_SOURCE):
                    r.font.highlight_color = WD_COLOR_INDEX.YELLOW

    def p(self, text: str = "", bold: bool = False, align=None, indent: bool = True, size: int | None = None, after: int = 0):
        p = self.doc.add_paragraph()
        if text:
            self.write(p, text, size, bold)
        if align is not None:
            p.alignment = align
        if not indent:
            p.paragraph_format.first_line_indent = Cm(0)
        if after:
            p.paragraph_format.space_after = Pt(after)
        return p

    def heading(self, text: str, level: int, new_page: bool = False) -> None:
        h = self.doc.add_heading(level=level)
        h.paragraph_format.page_break_before = new_page
        n = len(self.headings) + 1
        start, end = OxmlElement("w:bookmarkStart"), OxmlElement("w:bookmarkEnd")
        for e in (start, end):
            e.set(qn("w:id"), str(n))
        start.set(qn("w:name"), f"_Toc{n:06}")
        h._p.append(start)
        h.add_run(text)
        h._p.append(end)
        self.headings.append((text, level))

    def cite(self, p, x) -> None:
        """A footnote to a source from the list, or a request to check a number nobody stands behind."""
        if 0 < x.ref <= len(self.w.sources.items):
            self.notes.append(self.L["see"].format(text=self.w.sources.items[x.ref - 1].text))
        elif x.loose_number:
            self.notes.append(f"{self.L['need']} {self.L['need_stat']}")
        else:
            return
        r = p.add_run()
        r.font.superscript = True
        e = OxmlElement("w:footnoteReference")
        e.set(qn("w:id"), str(len(self.notes) + 1))  # 0 and 1 are the two separators
        r._r.append(e)

    def source(self, text: str) -> None:
        p = self.p(self.L["source"].format(text=text), indent=False, size=12, after=8)
        p.paragraph_format.line_spacing = 1.15

    def caption(self, key: str, n: int, text: str, align) -> None:
        """The same as Insert > Caption in Word: the number is a field, so a table the student adds is counted too."""
        before, after = self.L[key].split("{n}")
        c = self.doc.add_paragraph(before, style="Caption")
        self._field(c, f"SEQ {key} \\* ARABIC", str(n))
        c.add_run(after.format(caption=text))
        c.alignment = align
        c.paragraph_format.keep_with_next = align == ALIGN.RIGHT
        c.paragraph_format.space_before, c.paragraph_format.space_after = Pt(6), Pt(4 if align == ALIGN.RIGHT else 8)

    def block(self, b) -> None:
        if b.type == "p":
            self.cite(self.p(b.text), b)
        elif b.type == "list":
            for x in b.items:
                self.p(f"– {x}")
        elif b.type == "table":
            self.tables += 1
            self.caption("table", self.tables, b.caption, ALIGN.RIGHT)
            self.table(b.rows)
            self.source(b.source) if b.source else self.p(indent=False, size=6).paragraph_format.__setattr__("line_spacing", 0.7)
        elif b.type in ("chart", "scheme"):
            self.figs += 1
            data = figures.scheme(b.steps) if b.type == "scheme" else figures.chart([(x.label, x.value) for x in b.points], b.unit)
            p = self.p(align=ALIGN.CENTER, indent=False)
            p.paragraph_format.keep_with_next, p.paragraph_format.space_before = True, Pt(6)
            text = self.L["figure"].format(n=self.figs, caption=b.caption)
            shape = p.add_run().add_picture(io.BytesIO(data), width=Cm(12.7))  # 1500 dots: 300 dpi in print
            shape._inline.docPr.set("descr", text)
            self.caption("figure", self.figs, b.caption, ALIGN.CENTER)
            if b.type == "chart":
                self.source(b.source)
        else:
            for line in b.text.splitlines() or [""]:
                p = self.p(line or " ", align=ALIGN.LEFT, indent=False, size=11)
                p.paragraph_format.line_spacing = 1.0
                p.runs[0].font.name = "Courier New"
            self.figs += 1
            self.caption("figure", self.figs, b.caption, ALIGN.CENTER)

    def table(self, rows: list[list[str]]) -> None:
        t = self.doc.add_table(len(rows), len(rows[0]), style="Table Grid")
        t.autofit = False
        t.alignment = WD_TABLE_ALIGNMENT.CENTER  # its edges stand on the text margins
        weight = [max(8, *(min(60, len(r[c])) for r in rows)) for c in range(len(rows[0]))]
        widths = [int(TEXT_WIDTH * max(0.14, w / sum(weight))) for w in weight]
        widths = [int(x * TEXT_WIDTH / sum(widths)) for x in widths]
        for i, row in enumerate(rows):
            pr = t.rows[i]._tr.get_or_add_trPr()
            pr.append(OxmlElement("w:cantSplit"))
            if not i:
                pr.append(OxmlElement("w:tblHeader"))
            for c, text in enumerate(row):
                cell = t.cell(i, c)
                cell.width = widths[c]
                p = cell.paragraphs[0]
                self.write(p, text, 12, not i)
                p.alignment = ALIGN.CENTER if not i else ALIGN.LEFT
                p.paragraph_format.first_line_indent, p.paragraph_format.line_spacing = Cm(0), 1.15
                p.paragraph_format.keep_with_next = i < len(rows) - 1
                if not i:
                    cell._tc.get_or_add_tcPr().append(parse_xml(f'<w:shd {nsdecls("w")} w:val="clear" w:color="auto" w:fill="E6EDF5"/>'))

    # ── parts of the work ──
    def title_page(self) -> None:
        L, x, c = self.L, self.w.info, ALIGN.CENTER

        def line(text, bold=False, size=14, after=0):
            if text:
                p = self.p(text, bold, c, False, size, after)
                p.paragraph_format.line_spacing = 1.15

        def gap(n):
            for _ in range(n):
                self.p(indent=False).paragraph_format.line_spacing = 1.0

        # free lines are shared out so that the city and year stand at the foot of the page
        wraps = len(self.w.topic) // 48 + sum(len(x.get(k, "")) // 42 for k in ("university", "faculty", "department")) + len(x["direction"]) // 40 + bool(x.get("department"))
        free = max(4, 22 - wraps)
        line(L["state"], True)
        line(L["ministry"], True, after=10)
        line(x["university"].upper(), True, after=4)
        line(x["faculty"].upper(), True)
        line(x.get("department", "").upper(), True)
        gap(free * 5 // 22 + 1)
        line(L["student"].format(**x))
        line(student_line(L, x["name"], self.w.language), True, after=6)
        line(L["subject"].format(subject=self.w.subject), after=10)
        line(f"“{self.w.topic}”" if self.w.language != "ru" else f"«{self.w.topic}»", True, 16, 4)
        line(L["about"])
        gap(1)
        line(L[self.w.kind], True, 24)
        gap(free * 6 // 22)
        p = self.p(L["lead"], indent=False, align=ALIGN.LEFT)
        p.paragraph_format.tab_stops.add_tab_stop(TEXT_WIDTH, WD_TAB_ALIGNMENT.RIGHT)
        p.add_run("\t" + (x.get("lead", "").strip() or "_" * 28))
        gap(free * 10 // 22)
        line(L["year"].format(city=x["city"], year=this_year()), True)

    def contents(self, entries: list[tuple[str, int]]) -> None:
        """A real Word field: it opens already filled and can be refreshed with F9."""
        self.p(self.L["toc"], True, ALIGN.CENTER, False, after=8).paragraph_format.page_break_before = True
        for i, (text, level) in enumerate(entries):
            p = self.p(indent=False, align=ALIGN.LEFT)
            f = p.paragraph_format
            f.left_indent, f.right_indent, f.line_spacing = Cm(0.75 * (level - 1)), Cm(1), 1.3
            f.tab_stops.add_tab_stop(TEXT_WIDTH, WD_TAB_ALIGNMENT.RIGHT, WD_TAB_LEADER.DOTS)
            if not i:
                self._open(p, 'TOC \\o "1-2" \\h \\z \\u')
            link = OxmlElement("w:hyperlink")
            link.set(qn("w:anchor"), f"_Toc{i + 1:06}")
            link.set(qn("w:history"), "1")
            r = p.add_run(f"{text}\t{self.w.pages.get(i, '')}")
            link.append(r._r)
            p._p.append(link)
            if i == len(entries) - 1:
                e = OxmlElement("w:fldChar")
                e.set(qn("w:fldCharType"), "end")
                p.add_run()._r.append(e)

    def _open(self, p, code: str) -> None:
        for kind in ("begin", None, "separate"):
            e = OxmlElement("w:fldChar" if kind else "w:instrText")
            if kind:
                e.set(qn("w:fldCharType"), kind)
            else:
                e.set(qn("xml:space"), "preserve")
                e.text = f" {code} "
            p.add_run()._r.append(e)

    def plan(self) -> list[tuple[str, int]]:
        L, w, out = self.L, self.w, [(self.L["intro"], 1)]
        for i, (title, sections) in enumerate(w.chapters):
            out.append((L["chapter"].format(n=ROMAN[i], title=title.upper()), 1))
            out += [(f"{i + 1}.{k + 1}. {s}", 2) for k, (s, _) in enumerate(sections)]
        out.append((L["end"], 1))
        if w.glossary:
            out.append((L["glossary"], 1))
        out.append((L["sources"], 1))
        if w.appendix:
            out.append((L["appendix"], 1))
        return out

    def said(self, key: str, text: str) -> None:
        p = self.p()
        p.add_run(self.L[key].format(of=self.L[self.w.kind + "_of"]) + " ").bold = True
        p.add_run(text)

    def build(self) -> bytes:
        w, L = self.w, self.L
        self.title_page()
        plan = self.plan()
        self.contents(plan)
        names = iter(plan)

        def head():
            text, level = next(names)
            self.heading(text, level, level == 1)

        head()
        first, *more = w.intro.relevance
        p = self.p()
        p.add_run(L["relevance"] + " ").bold = True
        p.add_run(first.text)
        self.cite(p, first)
        for b in more:
            self.block(b)
        self.said("goal", w.intro.goal)
        self.said("tasks", "")
        for x in w.intro.tasks:
            self.p(f"– {x}")
        for key, text in (("object", w.intro.object), ("subject_of", w.intro.subject), ("methods", w.intro.methods), ("value", w.intro.value)):
            self.said(key, text)
        extra = (L["with_glossary"] if w.glossary else "") + (L["with_appendix"] if w.appendix else "")
        self.said("structure", L["structure_text"].format(chapters=len(w.chapters), sections=sum(len(s) for _, s in w.chapters), extra=extra, pages=w.total or "…"))
        for _, sections in w.chapters:
            head()
            for _, part in sections:
                head()
                for b in part.blocks:
                    self.block(b)
        head()
        self.p(L["conclusions"], True)
        for x in w.ending.conclusions:
            self.p(x)
        self.p(L["proposals"], True)
        for i, x in enumerate(w.ending.proposals, 1):
            self.p(f"{i}. {x}")
        if w.glossary:
            head()
            for t in sorted(w.glossary.terms, key=lambda t: t.term.lower()):
                p = self.p()
                p.add_run(t.term).bold = True
                p.add_run(f" – {t.meaning}")
        head()
        n = 0
        for group in ("law", "local", "foreign", "web"):
            items = [x for x in w.sources.items if x.group == group]
            if items:
                self.p(L[group], True, ALIGN.CENTER, False).paragraph_format.keep_with_next = True
            for x in items:
                n += 1
                self.p(f"{n}. {x.text}")
        if w.appendix:
            head()
            for i, x in enumerate(w.appendix.items, 1):
                self.p(L["appendix_n"].format(n=i, title=x.title), True, ALIGN.CENTER, False, after=6).paragraph_format.keep_with_next = True
                for b in x.blocks:
                    self.block(b)
        self._footnotes()
        props = self.doc.core_properties
        props.title, props.author, props.comments, props.language = w.topic, w.info["name"], "", w.language
        out = io.BytesIO()
        self.doc.save(out)
        return out.getvalue()

    def _footnotes(self) -> None:
        """python-docx has no footnotes, so the part is written here."""
        ns = nsdecls("w")
        fonts = f'<w:rFonts w:ascii="{FONT}" w:hAnsi="{FONT}" w:cs="{FONT}"/><w:sz w:val="20"/>'
        spacing = '<w:pPr><w:spacing w:before="0" w:after="0" w:line="240" w:lineRule="auto"/><w:ind w:firstLine="0"/><w:jc w:val="both"/></w:pPr>'
        root = etree.fromstring(f'<w:footnotes {ns}><w:footnote w:type="separator" w:id="0"><w:p>{spacing}<w:r><w:separator/></w:r></w:p></w:footnote>'
                                f'<w:footnote w:type="continuationSeparator" w:id="1"><w:p>{spacing}<w:r><w:continuationSeparator/></w:r></w:p></w:footnote></w:footnotes>')
        for i, text in enumerate(self.notes, 2):
            f = etree.fromstring(f'<w:footnote {ns} w:id="{i}"><w:p>{spacing}<w:r><w:rPr>{fonts}<w:vertAlign w:val="superscript"/></w:rPr><w:footnoteRef/></w:r>'
                                 f'<w:r><w:rPr>{fonts}</w:rPr><w:t xml:space="preserve"/></w:r></w:p></w:footnote>')
            f.find(".//" + qn("w:t")).text = " " + text
            if text.startswith(self.L["need"]):
                f.findall(".//" + qn("w:rPr"))[1].insert(1, OxmlElement("w:highlight"))
                f.find(".//" + qn("w:highlight")).set(qn("w:val"), "yellow")
            root.append(f)
        part = OpcPart(PackURI("/word/footnotes.xml"), "application/vnd.openxmlformats-officedocument.wordprocessingml.footnotes+xml",
                       etree.tostring(root, xml_declaration=True, encoding="UTF-8", standalone=True), self.doc.part.package)
        self.doc.part.relate_to(part, RELATIONSHIP_TYPE.FOOTNOTES)
        settings, pr = self.doc.settings.element, OxmlElement("w:footnotePr")
        for i in (0, 1):
            e = OxmlElement("w:footnote")
            e.set(qn("w:id"), str(i))
            pr.append(e)
        after = next((e for e in settings if e.tag in (qn("w:compat"), qn("w:rsids"))), None)
        after.addprevious(pr) if after is not None else settings.append(pr)
