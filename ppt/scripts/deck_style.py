"""Shared slide style for every deck in ppt/projects/: palette, fonts, sizes, layout grid
and drawing helpers. Deck scripts import from here (from deck_style import *).

Style: font sizes follow common lecture-hall guidance (titles >= 32 pt, body text 24 pt,
nothing the audience must read below 18 pt).
"""

import re

from lxml import etree
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Emu, Inches, Pt

# Palette: white slides, light blue cards with a blue border, dark blue accent.
# Every text colour meets WCAG AA (>= 4.5:1) on the background and on the cards.
# Boxes affected by a change (RED, RED_BG) are filled dark blue with white text (10.2:1):
# against the light blue cards they differ by lightness, which every kind of colour
# blindness keeps.
INK = RGBColor(0x1F, 0x1F, 0x1F)        # main text
MUTED = RGBColor(0x4A, 0x50, 0x5C)      # labels, examples: 7.3:1 on cards
ACCENT = RGBColor(0x07, 0x42, 0x79)     # dark blue accent: 9.2:1 on cards
CARD = RGBColor(0xED, 0xF4, 0xFC)       # light blue card
CARD_LINE = RGBColor(0x8D, 0xB4, 0xDE)  # card border
CODE_BG = RGBColor(0x1E, 0x1E, 0x24)    # dark code panel background
CODE_FG = RGBColor(0xE6, 0xE6, 0xE6)
CODE_DIM = RGBColor(0x9A, 0x9F, 0xA8)
CODE_ACCENT = RGBColor(0x8C, 0xC2, 0xF2)  # accent on the dark code panel: 8.8:1
WHITE = RGBColor(0xFF, 0xFF, 0xFF)      # slide background
PASS_GREEN = RGBColor(0x7B, 0xC4, 0x7F)  # "passed" on the dark code panel
OK_GREEN = RGBColor(0x2F, 0x7A, 0x3A)   # "good" on white: 5.3:1
LINE = RGBColor(0x4F, 0x4A, 0x44)       # diagram edges
RED = ACCENT                            # "affected by a change": border
RED_BG = ACCENT                         # and fill
HL_TEXT = WHITE                         # and text
HL_DESC = RGBColor(0xDD, 0xE8, 0xF5)    # and smaller text: 8.2:1 on the fill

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
CARD_BORDER = Pt(1)
HL_BORDER = Pt(2.5)             # border of boxes affected by a change
CARD_RADIUS = Inches(0.3)       # corner radius of large cards
BOX_RADIUS = Inches(0.1)        # of small boxes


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
    """Rounded panel; cards (CARD fill) get a thin blue border."""
    shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, x, y, w, h)
    shape.adjustments[0] = 0.03
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill
    shape.line.fill.background()
    shape.shadow.inherit = False
    if fill in (CARD, RED_BG):
        radius = CARD_RADIUS if min(w, h) >= Inches(1) else BOX_RADIUS
        shape.adjustments[0] = radius / min(w, h)
    if fill == CARD:
        shape.line.color.rgb = CARD_LINE
        shape.line.width = CARD_BORDER
    return shape


def panel_header(slide, x, y, w, label, label_color, name=None, name_color=CODE_ACCENT,
                 name_font=MONO_FONT, label_size=LABEL, name_size=SMALL):
    """One header line at the top of a panel: 'LABEL  name'. Returns where content starts."""
    row = [(label, label_size, label_color, BODY_FONT, True)]
    if name:
        row += [("   ", label_size, label_color, BODY_FONT, False),
                (name, name_size, name_color, name_font, True)]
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
    """Numbered monospace lines on a code panel; optionally colour the field after the
    last separator with CODE_ACCENT."""
    rows = []
    for i, line in enumerate(lines):
        row = [(f"{i + 1}  ", size, CODE_DIM, MONO_FONT, False)]
        cut = max(line.rfind(sep) + len(sep) if sep in line else -1 for sep in separators)
        if highlight_last_field and cut > 0:
            row += [(line[:cut], size, CODE_FG, MONO_FONT, False),
                    (line[cut:], size, CODE_ACCENT, MONO_FONT, True)]
        else:
            row.append((line, size, CODE_FG, MONO_FONT, False))
        rows.append(row)
    return add_rich(slide, x, y, w, h, rows, space_after=6)


def class_box(slide, x, y, w, h, name, description=(), *, wrap=True, red=False,
              accent=False, mark=None):
    """Class box: the class name and, below it, smaller description lines.
    red: highlighted as affected by a change; accent: highlighted as the new key part;
    mark: a word shown in bold accent colour wherever it occurs in the description."""
    box = add_panel(slide, x, y, w, h, RED_BG if red else CARD)
    box.adjustments[0] = BOX_RADIUS / min(w, h)   # same corners on every class box
    if red or accent:
        box.line.color.rgb = RED if red else ACCENT
        box.line.width = HL_BORDER
    tf = box.text_frame
    tf.word_wrap = wrap
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf.margin_left = tf.margin_right = Inches(0.04)
    name_color = HL_TEXT if red else ACCENT if accent else INK
    desc_color = HL_DESC if red else MUTED
    rows = [[(name, 18, name_color, MONO_FONT, True)]]
    for line in description:
        parts = re.split(rf"\b({re.escape(mark)})\b", line) if mark else [line]
        rows.append([(part, 18, ACCENT if part == mark else desc_color, BODY_FONT,
                      part == mark) for part in parts if part])
    for i, runs in enumerate(rows):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = PP_ALIGN.CENTER
        for text, size, color, font, bold in runs:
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


def call_label(slide, x, y, w, number, call, result=None, h=Inches(0.6), inline=False):
    """Call label: '<n>  call(args)' and, if there is a result, '-> result' below it,
    or behind it on the same line if inline."""
    size = 18
    rows = [[(f"{number}  ", size, ACCENT, BODY_FONT, True),
             (call, size, INK, BODY_FONT, False)]]
    if result and inline:
        rows[0].append((f" → {result}", size, MUTED, BODY_FONT, False))
    elif result:
        rows.append([(f"   → {result}", size, MUTED, BODY_FONT, False)])
    box = add_rich(slide, x, y, w, h, rows, space_after=0)
    box.text_frame.word_wrap = False  # every line is explicit
    return box


def line(slide, x1, y1, x2, y2):
    """Plain straight line (segment of an elbow arrow)."""
    c = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, x1, y1, x2, y2)
    c.line.color.rgb = LINE
    c.line.width = Pt(2)
    return c


def goal_cards(slide, goal, label, questions):
    """Goal slide of a talk: the goal (two lines) in a card, below it a second card with
    a small label in capitals and the numbered guiding questions."""
    goal_h = Inches(1.25)
    add_panel(slide, M, TOP, CW, goal_h, CARD)
    tx, tw = M + PAD, CW - 2 * PAD
    add_text(slide, tx, TOP, tw, goal_h, goal, size=BODY, color=INK, bold=True,
             anchor=MSO_ANCHOR.MIDDLE)

    cy = TOP + goal_h + GAP
    add_panel(slide, M, cy, CW, BOTTOM - cy, CARD)
    label_h = Inches(0.35)
    add_text(slide, tx, cy + PAD, tw, label_h, label.upper(), size=18, color=MUTED, bold=True)
    # the questions share the rest of the card in equal rows
    y = cy + PAD + label_h
    row_h = (BOTTOM - PAD - y) // len(questions)
    num_w = Inches(0.4)
    for i, question in enumerate(questions):
        add_text(slide, tx, y + i * row_h, num_w, row_h, str(i + 1), size=BODY, color=ACCENT,
                 bold=True, anchor=MSO_ANCHOR.MIDDLE)
        add_text(slide, tx + num_w, y + i * row_h, tw - num_w, row_h, question, size=BODY,
                 color=INK, anchor=MSO_ANCHOR.MIDDLE)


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
