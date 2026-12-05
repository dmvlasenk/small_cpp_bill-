"""Shared slide style for every deck in ppt/projects/: palette, fonts, sizes, layout grid
and drawing helpers. Deck scripts import from here (from deck_style import *).

Style: font sizes follow common lecture-hall guidance (titles >= 32 pt, body text 24 pt,
nothing the audience must read below 18 pt).
"""

from lxml import etree
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Emu, Inches, Pt

# Palette
INK = RGBColor(0x1F, 0x23, 0x2B)        # main text
MUTED = RGBColor(0x6B, 0x70, 0x7A)      # labels
ACCENT = RGBColor(0xC9, 0x64, 0x42)     # terracotta accent
CARD = RGBColor(0xF3, 0xF4, 0xF6)       # light card background
CODE_BG = RGBColor(0x1E, 0x1E, 0x24)    # dark code panel background
CODE_FG = RGBColor(0xE6, 0xE6, 0xE6)
CODE_DIM = RGBColor(0x9A, 0x9F, 0xA8)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
PASS_GREEN = RGBColor(0x7B, 0xC4, 0x7F)
LINE = RGBColor(0x4A, 0x50, 0x5C)       # diagram edges
RED = RGBColor(0xC6, 0x28, 0x28)        # "affected by a change" highlight
RED_BG = RGBColor(0xFD, 0xEC, 0xEA)     # light fill of highlighted boxes

HEAD_FONT = "Cambria"
BODY_FONT = "Calibri"
MONO_FONT = "Consolas"                  # narrower than Courier New: more code per line

# Font sizes (pt)
TITLE = 36
BODY = 24
SMALL = 20      # secondary text, captions
CODE = 20
LABEL = 16      # panel labels (ANHANG, TESTS, ...)

# Layout grid (16:9, 13.333 x 7.5 in)
M = Inches(0.5)                 # slide margin
CW = Inches(13.333) - 2 * M     # content width
TOP = Inches(1.35)              # content starts below the title
BOTTOM = Inches(7.0)            # content ends above the slide number
PAD = Inches(0.25)              # inner padding of panels
GAP = Inches(0.25)              # gap between panels
HEADER = Inches(0.55)           # panel header line incl. space below it


def no_margins(tf):
    for side in ("margin_left", "margin_right", "margin_top", "margin_bottom"):
        setattr(tf, side, 0)


def add_run(p, text, size, color, font=BODY_FONT, bold=False, italic=False):
    r = p.add_run()
    r.text = text
    f = r.font
    f.size, f.color.rgb, f.name, f.bold, f.italic = Pt(size), color, font, bold, italic
    return r


def add_text(slide, x, y, w, h, text, *, size, color, font=BODY_FONT,
             bold=False, italic=False, anchor=MSO_ANCHOR.TOP, align=None):
    box = slide.shapes.add_textbox(x, y, w, h)
    tf = box.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    no_margins(tf)
    p = tf.paragraphs[0]
    if align is not None:
        p.alignment = align
    add_run(p, text, size, color, font, bold, italic)
    return box


def add_rich(slide, x, y, w, h, rows, *, space_after=4):
    """Text box; rows is a list of paragraphs, each a list of (text, size, color, font, bold)."""
    box = slide.shapes.add_textbox(x, y, w, h)
    tf = box.text_frame
    tf.word_wrap = True
    no_margins(tf)
    for i, row in enumerate(rows):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.space_after = Pt(space_after)
        for text, size, color, font, bold in row:
            add_run(p, text, size, color, font, bold)
    return box


def add_panel(slide, x, y, w, h, fill):
    shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, x, y, w, h)
    shape.adjustments[0] = 0.03
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill
    shape.line.fill.background()
    shape.shadow.inherit = False
    return shape


def panel_header(slide, x, y, w, label, label_color, name=None, name_color=ACCENT,
                 name_font=MONO_FONT):
    """One header line at the top of a panel: 'LABEL  name'. Returns where content starts."""
    row = [(label, LABEL, label_color, BODY_FONT, True)]
    if name:
        row += [("   ", LABEL, label_color, BODY_FONT, False),
                (name, SMALL, name_color, name_font, True)]
    add_rich(slide, x + PAD, y + PAD, w - 2 * PAD, Inches(0.4), [row])
    return y + PAD + HEADER


def add_slide_number(slide):
    """Bottom-right text box with PowerPoint's slide number field (updates itself)."""
    box = slide.shapes.add_textbox(M + CW - Inches(1.0), Inches(7.1), Inches(1.0), Inches(0.3))
    box.name = "Slide Number"
    tf = box.text_frame
    no_margins(tf)
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.RIGHT
    fld = etree.SubElement(p._p, qn("a:fld"))
    fld.set("id", "{B6F15528-21DE-4FAA-801E-634DDDAF4B2B}")
    fld.set("type", "slidenum")
    rpr = etree.SubElement(fld, qn("a:rPr"))
    rpr.set("lang", "de-DE")
    rpr.set("sz", "1400")
    fill = etree.SubElement(rpr, qn("a:solidFill"))
    etree.SubElement(fill, qn("a:srgbClr")).set("val", str(MUTED))
    etree.SubElement(rpr, qn("a:latin")).set("typeface", BODY_FONT)
    etree.SubElement(fld, qn("a:t")).text = "‹#›"
    return box


def new_slide(prs, title):
    s = prs.slides.add_slide(prs.slide_layouts[6])  # blank
    s.background.fill.solid()
    s.background.fill.fore_color.rgb = WHITE
    add_slide_number(s)
    add_text(s, M, Inches(0.35), CW, Inches(0.8), title,
             size=TITLE, color=INK, font=HEAD_FONT, bold=True)
    return s


def code_lines(slide, x, y, w, h, lines, *, size=CODE, highlight_last_field=False,
               separators=("; ",)):
    """Numbered monospace lines; optionally colour the field after the last separator
    with ACCENT."""
    rows = []
    for i, line in enumerate(lines):
        row = [(f"{i + 1}  ", size, CODE_DIM, MONO_FONT, False)]
        cut = max(line.rfind(sep) + len(sep) if sep in line else -1 for sep in separators)
        if highlight_last_field and cut > 0:
            row += [(line[:cut], size, CODE_FG, MONO_FONT, False),
                    (line[cut:], size, ACCENT, MONO_FONT, True)]
        else:
            row.append((line, size, CODE_FG, MONO_FONT, False))
        rows.append(row)
    return add_rich(slide, x, y, w, h, rows, space_after=6)


def class_box(slide, x, y, w, h, name, description=(), *, wrap=True, red=False,
              accent=False):
    """Class box: the class name and, below it, smaller description lines.
    red: highlighted as affected by a change; accent: highlighted as the new key part."""
    box = add_panel(slide, x, y, w, h, RED_BG if red else CARD)
    if red or accent:
        box.line.color.rgb = RED if red else ACCENT
        box.line.width = Pt(3)
    tf = box.text_frame
    tf.word_wrap = wrap
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf.margin_left = tf.margin_right = Inches(0.08)
    name_color = RED if red else ACCENT if accent else INK
    rows = [(name, 18, name_color, MONO_FONT, True)]
    rows += [(line, 15, MUTED, BODY_FONT, False) for line in description]
    for i, (text, size, color, font, bold) in enumerate(rows):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = PP_ALIGN.CENTER
        add_run(p, text, size, color, font, bold)
    return box


def arrow(slide, x1, y1, x2, y2):
    """Solid straight arrow from (x1, y1) to (x2, y2)."""
    c = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, x1, y1, x2, y2)
    c.line.color.rgb = LINE
    c.line.width = Pt(2)
    ln = c.line._get_or_add_ln()
    etree.SubElement(ln, qn("a:tailEnd"), type="triangle", w="lg", len="lg")
    return c


def call_label(slide, x, y, w, number, call, result=None, h=Inches(0.6)):
    """Call label: '<n>  call(args)' and, if there is a result, '-> result' below."""
    size = 16
    rows = [[(f"{number}  ", size, ACCENT, BODY_FONT, True),
             (call, size, INK, BODY_FONT, False)]]
    if result:
        rows.append([(f"     → {result}", size, MUTED, BODY_FONT, False)])
    box = add_rich(slide, x, y, w, h, rows, space_after=0)
    box.text_frame.word_wrap = False  # every line is explicit


def line(slide, x1, y1, x2, y2):
    """Plain straight line (segment of an elbow arrow)."""
    c = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, x1, y1, x2, y2)
    c.line.color.rgb = LINE
    c.line.width = Pt(2)
    return c


def appear_on_click(slide, *shapes):
    """Let the shapes fade in one per click, in the given order
    (PowerPoint entrance effect "Fade")."""
    clicks = []
    for i, shape in enumerate(shapes):
        spid = shape.shape_id
        n = 3 + 5 * i    # every click uses five timing node ids
        clicks.append(f"""
   <p:par><p:cTn id="{n}" fill="hold"><p:stCondLst><p:cond delay="indefinite"/></p:stCondLst><p:childTnLst>
    <p:par><p:cTn id="{n + 1}" fill="hold"><p:stCondLst><p:cond delay="0"/></p:stCondLst><p:childTnLst>
     <p:par><p:cTn id="{n + 2}" presetID="10" presetClass="entr" presetSubtype="0" fill="hold"
                   nodeType="clickEffect"><p:stCondLst><p:cond delay="0"/></p:stCondLst><p:childTnLst>
      <p:set><p:cBhvr><p:cTn id="{n + 3}" dur="1" fill="hold"><p:stCondLst><p:cond delay="0"/></p:stCondLst></p:cTn>
       <p:tgtEl><p:spTgt spid="{spid}"/></p:tgtEl>
       <p:attrNameLst><p:attrName>style.visibility</p:attrName></p:attrNameLst></p:cBhvr>
       <p:to><p:strVal val="visible"/></p:to></p:set>
      <p:animEffect transition="in" filter="fade"><p:cBhvr><p:cTn id="{n + 4}" dur="500"/>
       <p:tgtEl><p:spTgt spid="{spid}"/></p:tgtEl></p:cBhvr></p:animEffect>
     </p:childTnLst></p:cTn></p:par>
    </p:childTnLst></p:cTn></p:par>
   </p:childTnLst></p:cTn></p:par>""")
    xml = f"""
<p:timing xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main">
 <p:tnLst><p:par><p:cTn id="1" dur="indefinite" restart="never" nodeType="tmRoot"><p:childTnLst>
  <p:seq concurrent="1" nextAc="seek"><p:cTn id="2" dur="indefinite" nodeType="mainSeq"><p:childTnLst>
{"".join(clicks)}
  </p:childTnLst></p:cTn>
  <p:prevCondLst><p:cond evt="onPrev" delay="0"><p:tgtEl><p:sldTgt/></p:tgtEl></p:cond></p:prevCondLst>
  <p:nextCondLst><p:cond evt="onNext" delay="0"><p:tgtEl><p:sldTgt/></p:tgtEl></p:cond></p:nextCondLst>
  </p:seq>
 </p:childTnLst></p:cTn></p:par></p:tnLst>
</p:timing>"""
    timing = etree.fromstring(xml)
    sld = slide._element
    anchor = sld.find(qn("p:clrMapOvr"))
    if anchor is None:
        anchor = sld.find(qn("p:cSld"))
    anchor.addnext(timing)


def stripe_card(slide, x, y, w, h, color, stripe=Inches(0.12)):
    """Light card with a coloured stripe on the left. Returns (panel, stripe)."""
    panel = add_panel(slide, x, y, w, h, CARD)
    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, x, y, stripe, h)
    bar.fill.solid()
    bar.fill.fore_color.rgb = color
    bar.line.fill.background()
    bar.shadow.inherit = False
    return panel, bar


def flow(slide, x, y, w, boxes, box_h, step_h):
    """Vertical chain of boxes connected by labelled arrows.
    boxes: [(name, description, style, label of the arrow below or None)]."""
    for i, (name, description, style, label) in enumerate(boxes):
        by = y + i * (box_h + step_h)
        class_box(slide, x, by, w, box_h, name, description,
                  red=style == "red", accent=style == "accent")
        if label is not None:
            ax = x + Inches(0.6)
            arrow(slide, ax, by + box_h, ax, by + box_h + step_h)
            add_text(slide, ax + Inches(0.15), by + box_h, w - Inches(0.75), step_h, label,
                     size=LABEL, color=MUTED, font=MONO_FONT, anchor=MSO_ANCHOR.MIDDLE)
