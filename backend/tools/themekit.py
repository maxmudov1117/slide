"""Builds template.pptx files from scratch: real slide layouts with named placeholders.

Theme authors run this once per theme. The renderer never imports it.
"""

import io
import json

from lxml import etree
from pptx import Presentation
from pptx.opc.constants import RELATIONSHIP_TYPE as RT
from pptx.opc.packuri import PackURI
from pptx.parts.slide import SlideLayoutPart
from pptx.util import Inches

NS = ('xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" '
      'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" '
      'xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main"')
A = "{http://schemas.openxmlformats.org/drawingml/2006/main}"
P = "{http://schemas.openxmlformats.org/presentationml/2006/main}"
R = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"
W, H = 13.333, 7.5
PREFIX = "yopdim_"  # LibreOffice loses the background of a layout named just "table"


def emu(v: float) -> int:
    return int(round(v * 914400))


def fill(color: str | None) -> str:
    if color and color.startswith("<"):
        return color  # a ready gradient
    return f'<a:solidFill><a:schemeClr val="{color}"/></a:solidFill>' if color else "<a:noFill/>"


def preset(name: str, **adj) -> str:
    av = "".join(f'<a:gd name="{k}" fmla="val {v}"/>' for k, v in adj.items())
    return f'<a:prstGeom prst="{name}"><a:avLst>{av}</a:avLst></a:prstGeom>'


def path(w: int, h: int, *paths: tuple[str, bool]) -> str:
    """SVG-like path (absolute M L C Z only) to custom geometry. The flag says whether it is filled."""
    out = []
    for d, filled in paths:
        tok, cmds, i = d.replace(",", " ").split(), [], 0
        n = {"M": 1, "L": 1, "C": 3, "Z": 0}
        tag = {"M": "moveTo", "L": "lnTo", "C": "cubicBezTo"}
        while i < len(tok):
            c = tok[i]
            i += 1
            if c == "Z":
                cmds.append("<a:close/>")
                continue
            pts = ""
            for _ in range(n[c]):
                pts += f'<a:pt x="{int(float(tok[i]) * 1000)}" y="{int(float(tok[i + 1]) * 1000)}"/>'
                i += 2
            cmds.append(f"<a:{tag[c]}>{pts}</a:{tag[c]}>")
        extra = ' stroke="0"' if filled else ' fill="none"'
        out.append(f'<a:path w="{w * 1000}" h="{h * 1000}"{extra}>{"".join(cmds)}</a:path>')
    return ('<a:custGeom><a:avLst/><a:gdLst/><a:ahLst/><a:cxnLst/><a:rect l="0" t="0" r="r" b="b"/>'
            f'<a:pathLst>{"".join(out)}</a:pathLst></a:custGeom>')


class Layout:
    def __init__(self, name: str, bg: str = "bg1"):
        self.name, self.bg, self.parts, self.n, self.idx, self.images = name, bg, [], 1, 10, []

    def _id(self) -> int:
        self.n += 1
        return self.n

    def shape(self, x, y, w, h, geom, color=None, line=None, line_w=0.0, rot=0):
        ln = f'<a:ln w="{int(line_w * 12700)}" cap="rnd">{fill(line)}<a:round/></a:ln>' if line else "<a:ln><a:noFill/></a:ln>"
        i = self._id()
        self.parts.append(
            f'<p:sp><p:nvSpPr><p:cNvPr id="{i}" name="Decor {i}"/><p:cNvSpPr/><p:nvPr userDrawn="1"/></p:nvSpPr>'
            f'<p:spPr><a:xfrm rot="{int(rot * 60000)}"><a:off x="{emu(x)}" y="{emu(y)}"/><a:ext cx="{emu(w)}" cy="{emu(h)}"/></a:xfrm>'
            f"{geom}{fill(color)}{ln}</p:spPr><p:txBody><a:bodyPr/><a:lstStyle/><a:p><a:endParaRPr/></a:p></p:txBody></p:sp>")
        return self

    def picture(self, jpeg: bytes, x, y, w, h):
        """A photo that belongs to the design. build() replaces the mark with the id of the stored image."""
        i = self._id()
        self.images.append(jpeg)
        self.parts.append(
            f'<p:pic><p:nvPicPr><p:cNvPr id="{i}" name="Decor {i}" descr=""/><p:cNvPicPr><a:picLocks noChangeAspect="1"/></p:cNvPicPr><p:nvPr userDrawn="1"/></p:nvPicPr>'
            f'<p:blipFill><a:blip r:embed="image{len(self.images)}"/><a:stretch><a:fillRect/></a:stretch></p:blipFill>'
            f'<p:spPr><a:xfrm><a:off x="{emu(x)}" y="{emu(y)}"/><a:ext cx="{emu(w)}" cy="{emu(h)}"/></a:xfrm>{preset("rect")}</p:spPr></p:pic>')
        return self

    def glyph(self, text, x, y, w, h, size, color, align="l", font="mj"):
        """Decorative lettering that belongs to the design, such as § or a large quote mark."""
        i = self._id()
        self.parts.append(
            f'<p:sp><p:nvSpPr><p:cNvPr id="{i}" name="Decor {i}"/><p:cNvSpPr txBox="1"/><p:nvPr userDrawn="1"/></p:nvSpPr><p:spPr><a:xfrm>'
            f'<a:off x="{emu(x)}" y="{emu(y)}"/><a:ext cx="{emu(w)}" cy="{emu(h)}"/></a:xfrm>{preset("rect")}<a:noFill/></p:spPr>'
            f'<p:txBody><a:bodyPr wrap="square" lIns="0" tIns="0" rIns="0" bIns="0" anchor="ctr"/><a:lstStyle/><a:p><a:pPr algn="{align}"/>'
            f'<a:r><a:rPr lang="en-US" sz="{int(size * 100)}">{fill(color)}<a:latin typeface="+{font}-lt"/></a:rPr><a:t>{text}</a:t></a:r></a:p></p:txBody></p:sp>')
        return self

    def rule(self, x, y, w, color="tx1", thick=0.014):
        """Horizontal line; swap w for height with vline."""
        return self.shape(x, y, w, thick, preset("rect"), color)

    def vline(self, x, y, h, color="tx1", thick=0.014):
        return self.shape(x, y, thick, h, preset("rect"), color)

    def ph(self, name, x, y, w, h, size=20, kind="body", color="tx1", font="mn", bold=False, anchor="t", align="l",
           bullet=None, bullet_color="accent2", gap=0, geom=None, bg=None, inset=0.0, line=100):
        """bullet: None, a character, or 'auto' for numbering."""
        i = self._id()
        self.idx += 1
        idx = {"title": "", "ctrTitle": ""}.get(kind, f' idx="{self.idx}"')
        if bullet == "auto":
            bu, ind = f'<a:buClr><a:schemeClr val="{bullet_color}"/></a:buClr><a:buFont typeface="+mj-lt"/><a:buAutoNum type="arabicPlain"/>', size * 1.7
        elif bullet:
            bu, ind = f'<a:buClr><a:schemeClr val="{bullet_color}"/></a:buClr><a:buFont typeface="Arial"/><a:buChar char="{bullet}"/>', size * 1.1
        else:
            bu, ind = "<a:buNone/>", 0
        m = emu(ind / 72)
        lvl = (f'<a:lvl1pPr marL="{m}" indent="{-m}" algn="{align}"><a:lnSpc><a:spcPct val="{line * 1000}"/></a:lnSpc>'
               f'<a:spcBef><a:spcPts val="0"/></a:spcBef><a:spcAft><a:spcPts val="{int(gap * 100)}"/></a:spcAft>{bu}'
               f'<a:defRPr sz="{int(size * 100)}" b="{int(bold)}">{fill(color)}<a:latin typeface="+{font}-lt"/>'
               f'<a:ea typeface="+{font}-lt"/><a:cs typeface="+{font}-lt"/></a:defRPr></a:lvl1pPr>')
        ins = emu(inset)
        self.parts.append(
            f'<p:sp><p:nvSpPr><p:cNvPr id="{i}" name="{name}"/><p:cNvSpPr><a:spLocks noGrp="1"/></p:cNvSpPr>'
            f'<p:nvPr><p:ph type="{kind}"{idx}/></p:nvPr></p:nvSpPr>'
            f'<p:spPr><a:xfrm><a:off x="{emu(x)}" y="{emu(y)}"/><a:ext cx="{emu(w)}" cy="{emu(h)}"/></a:xfrm>'
            f'{geom or preset("rect")}{fill(bg)}</p:spPr>'
            f'<p:txBody><a:bodyPr wrap="square" lIns="{ins}" tIns="{ins}" rIns="{ins}" bIns="{ins}" anchor="{anchor}"><a:noAutofit/></a:bodyPr>'
            f'<a:lstStyle>{lvl}</a:lstStyle><a:p><a:r><a:rPr lang="uz-Latn-UZ"/><a:t>{name}</a:t></a:r></a:p></p:txBody></p:sp>')
        return self

    def number(self, x, y, w=0.8, h=0.35, color="accent5", align="r", size=12):
        i = self._id()
        self.parts.append(
            f'<p:sp><p:nvSpPr><p:cNvPr id="{i}" name="slide_number"/><p:cNvSpPr><a:spLocks noGrp="1"/></p:cNvSpPr>'
            f'<p:nvPr><p:ph type="sldNum" sz="quarter" idx="4"/></p:nvPr></p:nvSpPr><p:spPr><a:xfrm><a:off x="{emu(x)}" y="{emu(y)}"/>'
            f'<a:ext cx="{emu(w)}" cy="{emu(h)}"/></a:xfrm>{preset("rect")}</p:spPr><p:txBody><a:bodyPr lIns="0" tIns="0" rIns="0" bIns="0" anchor="ctr"/>'
            f'<a:lstStyle><a:lvl1pPr algn="{align}"><a:defRPr sz="{size * 100}" b="1">{fill(color)}<a:latin typeface="+mj-lt"/></a:defRPr></a:lvl1pPr></a:lstStyle>'
            f'<a:p><a:fld id="{{B6F15528-21DE-4FAA-801E-634DDDAF4B2B}}" type="slidenum"><a:rPr lang="en-US" sz="{size * 100}" b="1">{fill(color)}<a:latin typeface="+mj-lt"/></a:rPr><a:t>‹#›</a:t></a:fld></a:p></p:txBody></p:sp>')
        return self

    def xml(self) -> bytes:
        return (f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?><p:sldLayout {NS} preserve="1" userDrawn="1"><p:cSld name="{PREFIX}{self.name}">'
                f'<p:bg><p:bgPr>{fill(self.bg)}<a:effectLst/></p:bgPr></p:bg><p:spTree><p:nvGrpSpPr><p:cNvPr id="1" name=""/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr>'
                f'<p:grpSpPr/>{"".join(self.parts)}</p:spTree></p:cSld><p:clrMapOvr><a:masterClrMapping/></p:clrMapOvr></p:sldLayout>').encode()


def save_config(out, **config) -> None:
    (out / "theme.json").write_text(json.dumps(config, ensure_ascii=False, indent=2) + "\n")


def own_font(name, files, bold=True):
    """Heading font shipped with the project (SIL OFL)."""
    return {"name": name, "files": {"regular": files, "bold": files}, "license": "SIL OFL 1.1"}


def office_font(name, clone):
    """Body font present in PowerPoint; the server measures and prints with a metric-compatible clone."""
    return {"name": name, "files": {"regular": f"{clone}-Regular.ttf", "bold": f"{clone}-Bold.ttf"},
            "license": f"PPTX da faqat nomi. PDF uchun {clone} (SIL OFL)"}


def build(layouts: list[Layout], colors: dict[str, str], fonts: tuple[str, str], name: str, out) -> None:
    prs = Presentation()
    prs.slide_width, prs.slide_height = Inches(W), Inches(H)
    master = prs.slide_master
    mp = master.part

    # Drop python-pptx's sample layouts, then add our own
    ids = master._element.find(P + "sldLayoutIdLst")
    for el in list(ids):
        mp.drop_rel(el.get(R + "id"))
        ids.remove(el)
    ct = "application/vnd.openxmlformats-officedocument.presentationml.slideLayout+xml"
    for i, lay in enumerate(layouts, 1):
        part = SlideLayoutPart.load(PackURI(f"/ppt/slideLayouts/slideLayout{i}.xml"), ct, prs.part.package, lay.xml())
        part.relate_to(mp, RT.SLIDE_MASTER)
        for blip in part._element.iter(A + "blip"):  # the same photo in two layouts is stored once
            jpeg = lay.images[int(blip.get(R + "embed").removeprefix("image")) - 1]
            blip.set(R + "embed", part.get_or_add_image_part(io.BytesIO(jpeg))[1])
        el = etree.SubElement(ids, P + "sldLayoutId")
        el.set("id", str(2147483700 + i))
        el.set(R + "id", mp.relate_to(part, RT.SLIDE_LAYOUT))

    # Master: colours and fonts live in the theme part; scale its own placeholders to 16:9
    for sp in master.placeholders:
        sp.left, sp.width = int(sp.left * W / 10), int(sp.width * W / 10)
    bg = master._element.cSld.find(P + "bg")
    if bg is not None:
        master._element.cSld.remove(bg)
    master._element.cSld.insert(0, etree.fromstring(f'<p:bg {NS}><p:bgPr>{fill("bg1")}<a:effectLst/></p:bgPr></p:bg>'))
    theme = mp.part_related_by(RT.THEME)
    root = etree.fromstring(theme.blob)
    root.set("name", name)
    scheme = root.find(f".//{A}clrScheme")
    scheme.set("name", name)
    for key, val in colors.items():
        slot = scheme.find(A + key)
        for c in list(slot):
            slot.remove(c)
        etree.SubElement(slot, A + "srgbClr").set("val", val)
    fs = root.find(f".//{A}fontScheme")
    fs.set("name", name)
    for tag, face in zip(("majorFont", "minorFont"), fonts):
        f = fs.find(A + tag)
        for c in list(f):
            if c.tag == A + "font":
                f.remove(c)
        f.find(A + "latin").set("typeface", face)
    theme._blob = etree.tostring(root, xml_declaration=True, encoding="UTF-8", standalone=True)

    buf = io.BytesIO()
    prs.save(buf)
    buf.seek(0)
    check = Presentation(buf)  # reopen: a broken part fails here, not in front of a student
    assert [x.name for x in check.slide_layouts] == [PREFIX + x.name for x in layouts]
    check.save(out)
