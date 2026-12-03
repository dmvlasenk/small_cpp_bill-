"""Build ppt/lecture.pptx.

Usage:
  python ppt/build_lecture.py --slide 5   # rebuild only slide 5, keep the others as they are
  python ppt/build_lecture.py --insert 4  # add new slide 4, keep the others as they are
  python ppt/build_lecture.py --all       # rebuild the whole deck (overwrites manual edits)
The current deck is copied to ppt/backup/ before every write.
Requires: python-pptx (pip install python-pptx)

Style: font sizes follow common lecture-hall guidance (titles >= 32 pt, body text 24 pt,
nothing the audience must read below 18 pt; the backup API slide is the only exception).
"""

import argparse
import shutil
from datetime import datetime
from pathlib import Path

from lxml import etree
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Emu, Inches, Pt

OUT = Path(__file__).with_name("lecture.pptx")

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

PROMPT = [
    "Schreibe ein objektorientiertes C++-Programm.",
    "Die Eingabe ist eine Textdatei mit einer Einkaufsliste im Format der angehängten "
    "Datei: Artikel, Preis pro Einheit, Menge. Verwende die angehängte Datei zum Testen.",
    "Aufgabe: Hänge an jeden Eintrag den Betrag der Position an und gib am Ende "
    "die Gesamtsumme aus.",
]

ATTACHMENT_NAME = "input.txt"
ATTACHMENT = [
    "Milk, 2.20, 2l",
    "Apples, 3.50, 1.5kg",
    "Bread, 1.80, 1",
]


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


def slide_task(prs):
    s = new_slide(prs, "Aufgabe für Claude")
    h = BOTTOM - TOP

    # Prompt card (left)
    px, pw = M, Inches(7.4)
    add_panel(s, px, TOP, pw, h, CARD)
    y = panel_header(s, px, TOP, pw, "PROMPT", MUTED)
    box = s.shapes.add_textbox(px + PAD, y, pw - 2 * PAD, BOTTOM - PAD - y)
    tf = box.text_frame
    tf.word_wrap = True
    no_margins(tf)
    for i, line in enumerate(PROMPT):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.space_after = Pt(14)
        if line.startswith("Aufgabe:"):
            add_run(p, "Aufgabe: ", BODY, ACCENT, bold=True)
            line = line[len("Aufgabe: "):]
        add_run(p, line, BODY, INK)

    # Attachment panel (right)
    ax = px + pw + GAP
    aw = M + CW - ax
    add_panel(s, ax, TOP, aw, h, CODE_BG)
    y = panel_header(s, ax, TOP, aw, "ANHANG", CODE_DIM, ATTACHMENT_NAME)
    code_lines(s, ax + PAD, y, aw - 2 * PAD, BOTTOM - PAD - y, ATTACHMENT)



COMMAND = r".\build\bin\Release\bill.exe tests\data\sample.txt"

# Real output of the command above (exit code 0), captured from the Release build.
OUTPUT = [
    "Milk, 2.20, 2l, 4.40",
    "Apples, 3.50, 1.5kg, 5.25",
    "Bread, 1.80, 1, 1.80",
    "Total: 11.45",
]


def slide_result(prs):
    s = new_slide(prs, "Das Programm funktioniert")

    # Command line (full width)
    ch = Inches(0.7)
    add_panel(s, M, TOP, CW, ch, CARD)
    box = s.shapes.add_textbox(M + PAD, TOP, CW - 2 * PAD, ch)
    tf = box.text_frame
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    no_margins(tf)
    p = tf.paragraphs[0]
    add_run(p, "PS> ", CODE, MUTED, MONO_FONT, bold=True)
    add_run(p, COMMAND, CODE, INK, MONO_FONT)

    # Input and output panels with an arrow between them
    caption_h = Inches(0.45)
    py = TOP + ch + GAP
    ph = BOTTOM - caption_h - Inches(0.15) - py
    aw = Inches(0.45)
    pw = (CW - aw - 2 * Inches(0.15)) // 2
    panels = (
        (M, "EINGABE", "sample.txt", ATTACHMENT, False),
        (M + CW - pw, "AUSGABE", "Konsole", OUTPUT, True),
    )
    for px, label, name, lines, hl in panels:
        add_panel(s, px, py, pw, ph, CODE_BG)
        y = panel_header(s, px, py, pw, label, CODE_DIM, name)
        code_lines(s, px + PAD, y, pw - 2 * PAD, py + ph - PAD - y, lines,
                   highlight_last_field=hl, separators=(", ", ": "))

    arrow = s.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, M + pw + Inches(0.15),
                               py + ph // 2 - Inches(0.22), aw, Inches(0.44))
    arrow.fill.solid()
    arrow.fill.fore_color.rgb = ACCENT
    arrow.line.fill.background()
    arrow.shadow.inherit = False

    add_text(s, M, BOTTOM - caption_h, CW, caption_h,
             "Jede Zeile erhält den Betrag der Position, am Ende die Gesamtsumme  ·  Exit-Code 0",
             size=SMALL, color=MUTED, italic=True, anchor=MSO_ANCHOR.BOTTOM)



# Test names as CTest reports them (ctest --test-dir build -C Release), all passed.
CTEST_NAMES = [
    "unit_tests",
    "cli_no_args",
    "cli_missing_file",
    "cli_sample",
    "cli_bad_lines",
    "cli_output_file",
    "cli_output_file_content",
]


def slide_tests(prs):
    s = new_slide(prs, "Automatisch generierte Tests: alles grün")

    # Main message: light card with a thin accent stripe on the left
    bh = Inches(1.0)
    stripe = Inches(0.12)
    add_panel(s, M, BOTTOM - bh, CW, bh, CARD)
    bar = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, M, BOTTOM - bh, stripe, bh)
    bar.fill.solid()
    bar.fill.fore_color.rgb = ACCENT
    bar.line.fill.background()
    bar.shadow.inherit = False
    box = s.shapes.add_textbox(M + stripe + PAD, BOTTOM - bh, CW - stripe - 2 * PAD, bh)
    tf = box.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    no_margins(tf)
    p = tf.paragraphs[0]
    add_run(p, "Denken Sie über Ihre Teststrategie nach,", BODY, INK, bold=True)
    p.add_line_break()
    add_run(p, "um die Qualität Ihres Produkts sicherzustellen!", BODY, INK, bold=True)

    h = BOTTOM - bh - GAP - TOP
    bottom = TOP + h

    # CTest output (left)
    tx, tw = M, Inches(6.8)
    add_panel(s, tx, TOP, tw, h, CODE_BG)
    y = panel_header(s, tx, TOP, tw, "TESTS", CODE_DIM, "ctest -C Release")
    n = len(CTEST_NAMES)
    width = max(len(name) for name in CTEST_NAMES) + 1
    rows = [[(f"{i}/{n} ", CODE, CODE_DIM, MONO_FONT, False),
             (name.ljust(width), CODE, CODE_FG, MONO_FONT, False),
             ("Passed", CODE, PASS_GREEN, MONO_FONT, True)]
            for i, name in enumerate(CTEST_NAMES, 1)]
    rows.append([(f"100% tests passed out of {n}", CODE, PASS_GREEN, MONO_FONT, True)])
    box = add_rich(s, tx + PAD, y - Inches(0.05), tw - 2 * PAD, bottom - PAD - y, rows,
                   space_after=0)
    box.text_frame.paragraphs[-1].space_before = Pt(8)

    # Remark and questions for the audience (right)
    rx = tx + tw + GAP
    rw = M + CW - rx
    add_panel(s, rx, TOP, rw, h, CARD)
    add_text(s, rx + PAD, TOP + PAD - Inches(0.1), Inches(0.5), Inches(0.9), "?",
             size=48, color=ACCENT, font=HEAD_FONT, bold=True)
    add_text(s, rx + PAD + Inches(0.55), TOP + PAD, rw - 2 * PAD - Inches(0.55), Inches(0.9),
             "Die Testnamen verraten nicht, was getestet wird.", size=BODY, color=INK, bold=True)
    questions = [
        "Ist ein negativer Preis erlaubt?",
        "Wie wird der Betrag gerundet?",
        "Was, wenn als Menge „ca. 3 kg“ steht?",
        "Was ergibt „Milk, lactose-free“?",
        "Menge fehlt: Abbruch oder Rest berechnen?",
        "…",
    ]
    qy = TOP + PAD + Inches(1.05)
    add_rich(s, rx + PAD, qy, rw - 2 * PAD, bottom - PAD - qy,
             [[(q, SMALL, MUTED, BODY_FONT, False)] for q in questions], space_after=8)



# Test strategy: integration tests run the real program on an input file.
# Examples taken from tests/data/cases/success/ (<case>.in, <case>.out, <case>.err).
SUCCESS_IN = ATTACHMENT     # HappyPath1.in
SUCCESS_OUT = OUTPUT        # HappyPath1.out
# Invalid lines: (bad input line, expected warning on stderr); the line is skipped.
FAIL_CASES = [
    ("Milk, -2.20, 2l", "line 1 skipped: invalid price: '-2.20'"),       # NegativePrice
    ("Apples, 3.50, -1kg", "line 1 skipped: negative quantity: '-1kg'"),  # NegativeQuantity
    ("Bread 1.80, 2", "line 2 skipped: expected 3 fields, found 2"),     # SkipInvalidLines
    ("X, abc, 1", "line 4 skipped: invalid price: 'abc'"),               # SkipInvalidLines
]


def slide_integration(prs):
    s = new_slide(prs, "Teststrategie: Integrationstests")

    # SUCCESS group (top): input and expected report side by side
    sh = Inches(2.9)   # 4 report lines incl. the total
    add_panel(s, M, TOP, CW, sh, CODE_BG)
    y = panel_header(s, M, TOP, CW, "ERFOLG", PASS_GREEN, "gültig → erwartete Rechnung",
                     name_color=WHITE, name_font=BODY_FONT)
    col_w = (CW - 2 * PAD - GAP) // 2
    report = []
    for line in SUCCESS_OUT:
        sep = ", " if ", " in line else ": "
        head, tail = line.rsplit(sep, 1)
        report.append([(head + sep, CODE, CODE_FG, MONO_FONT, False),
                       (tail, CODE, PASS_GREEN, MONO_FONT, True)])
    columns = (
        ("Eingabe", [[(line, CODE, CODE_FG, MONO_FONT, False)] for line in SUCCESS_IN]),
        ("Rechnung", report),
    )
    for i, (label, rows) in enumerate(columns):
        cx = M + PAD + i * (col_w + GAP)
        add_text(s, cx, y, col_w, Inches(0.3), label, size=LABEL, color=CODE_DIM, bold=True)
        add_rich(s, cx, y + Inches(0.35), col_w, TOP + sh - PAD - y - Inches(0.35), rows,
                 space_after=2)

    # FAIL group (bottom): one line per case, bad input and the expected warning
    fy = TOP + sh + GAP
    add_panel(s, M, fy, CW, BOTTOM - fy, CODE_BG)
    y = panel_header(s, M, fy, CW, "FEHLER", ACCENT,
                     "ungültige Zeile → erwartete Warnung + erwartete Rechnung ohne die Zeile",
                     name_color=WHITE, name_font=BODY_FONT)
    width = max(len(bad) for bad, _ in FAIL_CASES) + 2
    rows = [[(bad.ljust(width), CODE, CODE_FG, MONO_FONT, False),
             (warning, CODE, ACCENT, MONO_FONT, True)]
            for bad, warning in FAIL_CASES]
    add_rich(s, M + PAD, y, CW - 2 * PAD, BOTTOM - PAD - y, rows, space_after=6)



# Public API from include/*.h: header -> [(class, [members])].
# Parameter names and const/noexcept qualifiers are omitted to fit the slide.
API_LEFT = [
    ("person.h", [
        ("Person", [
            "Person(std::string, double)",
            "const std::string& name()",
            "double height()",
        ]),
    ]),
    ("people_group.h", [
        ("PeopleGroup", [
            "explicit PeopleGroup(std::vector<Person>)",
            "const std::vector<Person>& people()",
            "std::size_t size()",
            "double mean_height()",
            "double deviation_from_mean(const Person&)",
            "std::vector<Person> sorted_by_height()",
        ]),
    ]),
    ("heights_parser.h", [
        ("ParseError", [
            "ParseError(std::size_t, std::string_view)",
            "std::size_t line()",
        ]),
        ("HeightsParser", [
            "explicit HeightsParser(char = ';')",
            "std::vector<Person> parse(std::istream&)",
        ]),
    ]),
]
API_RIGHT = [
    ("deviation_report.h", [
        ("DeviationReport", [
            "explicit DeviationReport(std::string = \"; \")",
            "void write(const PeopleGroup&, std::ostream&)",
            "static std::string format_number(double)",
            "static std::string format_deviation(double)",
        ]),
    ]),
    ("application.h", [
        ("Application", [
            "Application(std::ostream&, std::ostream&)",
            "int run(const std::vector<std::string>&)",
        ]),
    ]),
]


def api_column(slide, x, y, w, h, headers, size=15):
    box = slide.shapes.add_textbox(x, y, w, h)
    tf = box.text_frame
    tf.word_wrap = True
    no_margins(tf)
    first = True
    for header, classes in headers:
        rows = [(header, ACCENT, True, 6)]
        for cls, members in classes:
            rows.append((f"class {cls}", CODE_DIM, True, 0))
            rows += [(f"  {m}", CODE_FG, False, 0) for m in members]
        for text, color, bold, before in rows:
            p = tf.paragraphs[0] if first else tf.add_paragraph()
            if not first:
                p.space_before = Pt(before)
            first = False
            add_run(p, text, size, color, MONO_FONT, bold)


def slide_api(prs):
    # Backup slide: the full API does not fit at 18 pt, so the code is 15 pt here.
    s = new_slide(prs, "Öffentliche API nach Header")

    add_panel(s, M, TOP, CW, BOTTOM - TOP, CODE_BG)
    col_w = Inches(5.85)
    api_column(s, M + PAD, TOP + PAD, col_w, BOTTOM - TOP - 2 * PAD, API_LEFT)
    rx = M + PAD + col_w + GAP
    rw = M + CW - PAD - rx
    api_column(s, rx, TOP + PAD, rw, Inches(2.7), API_RIGHT)

    # Question card inside the panel, bottom right
    qh = Inches(1.5)
    qy = BOTTOM - PAD - qh
    add_panel(s, rx, qy, rw, qh, CARD)
    add_text(s, rx + PAD, qy, Inches(0.7), qh, "?", size=48, color=ACCENT,
             font=HEAD_FONT, bold=True, anchor=MSO_ANCHOR.MIDDLE)
    add_text(s, rx + PAD + Inches(0.75), qy, rw - 2 * PAD - Inches(0.75), qh,
             "Gibt es hier ein Problem?", size=28, color=INK, bold=True,
             anchor=MSO_ANCHOR.MIDDLE)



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


def class_diagram(s):
    """Classes and calls of slide 5: main -> ShoppingList -> Item -> Quantity."""
    I = Inches

    main_h = I(0.85)
    class_box(s, M, TOP, CW, main_h, "main()",
              ["erstellt die Rechnung aus der Einkaufsliste"])
    main_bottom = TOP + main_h

    # Bottom row
    by, bh = I(3.55), I(2.1)
    list_x, list_w = M, I(2.95)
    item_w = quantity_w = I(2.3)
    quantity_x = M + CW - quantity_w
    gap = (CW - list_w - item_w - quantity_w) // 2
    item_x = list_x + list_w + gap
    class_box(s, list_x, by, list_w, bh, "ShoppingList",
              ["liest die Datei", "berechnet die Gesamtsumme", "gibt die Rechnung aus"])
    class_box(s, item_x, by, item_w, bh, "Item",
              ["zerlegt eine Zeile", "berechnet den Betrag", "formatiert die Zeile"])
    class_box(s, quantity_x, by, quantity_w, bh, "Quantity",
              ["liest Menge und Einheit", "trimmt Strings"])

    # main -> ShoppingList
    ax = list_x + list_w // 2
    arrow(s, ax, main_bottom, ax, by)
    call_label(s, ax + I(0.15), main_bottom + I(0.25), I(3.0), 1, "load(filename)")
    call_label(s, ax + I(0.15), main_bottom + I(0.7), I(3.0), 2, "print(ostream&)")

    # Caller -> callee, three calls each; the label sits above its arrow
    def calls(x1, x2, first, items):
        for i, (call, result) in enumerate(items):
            y = by + I(0.62) + i * I(0.65)
            arrow(s, x1, y, x2, y)
            call_label(s, x1 + I(0.12), y - I(0.58), x2 - x1 - I(0.12), first + i, call, result)

    calls(list_x + list_w, item_x, 3, [("fromLine(line)", "Item"),
                                      ("amount()", "double"),
                                      ("toLine()", "string")])
    calls(item_x + item_w, quantity_x, 6, [("parse(text)", "Quantity"),
                                          ("value()", "double"),
                                          ("trim(field)", "string")])

    # ShoppingList -> Quantity::trim, routed below Item
    ey = by + bh + I(0.3)
    sx = list_x + list_w // 2
    qx = quantity_x + quantity_w // 2
    line(s, sx, by + bh, sx, ey)
    line(s, sx, ey, qx, ey)
    arrow(s, qx, ey, qx, by + bh)
    call_label(s, item_x, ey + I(0.04), item_w + gap, 9, "trim(line)", h=I(0.3))


def slide_classes(prs):
    s = new_slide(prs, "Klassen und Aufrufe")
    class_diagram(s)

    # Question for the audience
    add_text(s, M, Inches(6.6), CW, Inches(0.45), "Gibt es hier ein Problem?",
             size=BODY, color=INK, bold=True, align=PP_ALIGN.CENTER)



# Backlog tickets for slide 6: (key, title).
TICKETS = [
    ("HGT-17", "Sortierung: erst nach Name, dann nach Größe"),
    ("HGT-18", "Quadratische Abweichung statt Abweichung"),
    ("HGT-19", "Mittelwert nur über Personen unter 3 m"),
]


def appear_on_click(slide, shape):
    """Let the shape fade in on the next click (PowerPoint entrance effect "Fade")."""
    spid = shape.shape_id
    xml = f"""
<p:timing xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main">
 <p:tnLst><p:par><p:cTn id="1" dur="indefinite" restart="never" nodeType="tmRoot"><p:childTnLst>
  <p:seq concurrent="1" nextAc="seek"><p:cTn id="2" dur="indefinite" nodeType="mainSeq"><p:childTnLst>
   <p:par><p:cTn id="3" fill="hold"><p:stCondLst><p:cond delay="indefinite"/></p:stCondLst><p:childTnLst>
    <p:par><p:cTn id="4" fill="hold"><p:stCondLst><p:cond delay="0"/></p:stCondLst><p:childTnLst>
     <p:par><p:cTn id="5" presetID="10" presetClass="entr" presetSubtype="0" fill="hold"
                   nodeType="clickEffect"><p:stCondLst><p:cond delay="0"/></p:stCondLst><p:childTnLst>
      <p:set><p:cBhvr><p:cTn id="6" dur="1" fill="hold"><p:stCondLst><p:cond delay="0"/></p:stCondLst></p:cTn>
       <p:tgtEl><p:spTgt spid="{spid}"/></p:tgtEl>
       <p:attrNameLst><p:attrName>style.visibility</p:attrName></p:attrNameLst></p:cBhvr>
       <p:to><p:strVal val="visible"/></p:to></p:set>
      <p:animEffect transition="in" filter="fade"><p:cBhvr><p:cTn id="7" dur="500"/>
       <p:tgtEl><p:spTgt spid="{spid}"/></p:tgtEl></p:cBhvr></p:animEffect>
     </p:childTnLst></p:cTn></p:par>
    </p:childTnLst></p:cTn></p:par>
   </p:childTnLst></p:cTn></p:par>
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


def slide_reasons(prs):
    """Answer to slide 5: three backlog tickets, each touches both classes."""
    s = new_slide(prs, "Was ändert sich im Programm in Zukunft?")
    I = Inches

    # Top: PeopleGroup <- DeviationReport, as on slide 5
    dy, dh = TOP, I(1.6)
    group_w, gap_w, report_w = I(3.65), I(4.0), I(2.6)
    gx = (I(13.333) - group_w - gap_w - report_w) // 2
    rx = gx + group_w + gap_w
    class_box(s, gx, dy, group_w, dh, "PeopleGroup", [
        "speichert Person-Daten",
        "und berechnet die mittlere Größe",
        "und berechnet die Abweichung je Person",
        "und sortiert Personen nach Größe",
    ], wrap=False)
    class_box(s, rx, dy, report_w, dh, "DeviationReport", ["erzeugt den Größenbericht"])
    y1, y2 = dy + I(0.55), dy + I(1.05)
    arrow(s, rx, y1, gx + group_w, y1)
    arrow(s, rx, y2, gx + group_w, y2)
    lx, lw = gx + group_w + I(0.12), gap_w - I(0.12)
    add_rich(s, lx, y1 - I(0.6), lw, I(0.6), [
        [("sorted_by_height()", 16, INK, BODY_FONT, False)],
        [("     → vector<Person>", 16, MUTED, BODY_FONT, False)],
    ], space_after=0)
    add_rich(s, lx, y2 + I(0.08), lw, I(0.6), [
        [("deviation_from_mean(Person&)", 16, INK, BODY_FONT, False)],
        [("     → double", 16, MUTED, BODY_FONT, False)],
    ], space_after=0)

    # Middle: the backlog, one card per ticket
    msg_h = I(1.05)
    my = BOTTOM - msg_h
    by = dy + dh + I(0.2)
    add_text(s, M, by, CW, I(0.35), "BACKLOG", size=LABEL, color=MUTED, bold=True)
    ty = by + I(0.4)
    th = my - GAP - ty
    tw = (CW - 2 * GAP) // 3
    stripe = I(0.1)
    for i, (key, title) in enumerate(TICKETS):
        tx = M + i * (tw + GAP)
        add_panel(s, tx, ty, tw, th, CARD)
        bar = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, tx, ty, stripe, th)
        bar.fill.solid()
        bar.fill.fore_color.rgb = ACCENT
        bar.line.fill.background()
        bar.shadow.inherit = False
        cx, cw = tx + stripe + PAD, tw - stripe - 2 * PAD
        add_text(s, cx, ty + PAD, cw, I(0.3), key, size=LABEL, color=MUTED,
                 font=MONO_FONT, bold=True)
        chip_w = I(0.95)
        chip = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, cx + cw - chip_w,
                                  ty + PAD - I(0.03), chip_w, I(0.34))
        chip.adjustments[0] = 0.5
        chip.fill.solid()
        chip.fill.fore_color.rgb = WHITE
        chip.line.fill.background()
        chip.shadow.inherit = False
        ctf = chip.text_frame
        no_margins(ctf)
        ctf.vertical_anchor = MSO_ANCHOR.MIDDLE
        ctf.paragraphs[0].alignment = PP_ALIGN.CENTER
        add_run(ctf.paragraphs[0], "Story", LABEL, ACCENT, bold=True)
        add_text(s, cx, ty + PAD + I(0.45), cw, th - 2 * PAD - I(0.45), title,
                 size=22, color=INK, bold=True)

    # Bottom: the conclusion with the term "hohe Kopplung", shown on click
    panel = add_panel(s, M, my, CW, msg_h, CARD)
    bar = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, M, my, I(0.12), msg_h)
    bar.fill.solid()
    bar.fill.fore_color.rgb = RED
    bar.line.fill.background()
    bar.shadow.inherit = False
    tb = add_rich(s, M + I(0.12) + PAD, my, CW - I(0.12) - 2 * PAD, msg_h, [[
        ("PeopleGroup", BODY, INK, MONO_FONT, True),
        (" und ", BODY, INK, BODY_FONT, True),
        ("DeviationReport", BODY, INK, MONO_FONT, True),
        (" haben eine ", BODY, INK, BODY_FONT, True),
        ("hohe Kopplung", BODY, RED, BODY_FONT, True),
    ], [
        ("Bei jeder Änderung müssen wir beide ändern.", 20, MUTED, BODY_FONT, False),
    ]], space_after=2)
    tb.text_frame.vertical_anchor = MSO_ANCHOR.MIDDLE
    conclusion = s.shapes.add_group_shape([panel, bar, tb])
    conclusion.name = "Conclusion"
    appear_on_click(s, conclusion)



def stripe_card(slide, x, y, w, h, color, stripe=Inches(0.12)):
    """Light card with a coloured stripe on the left. Returns (panel, stripe)."""
    panel = add_panel(slide, x, y, w, h, CARD)
    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, x, y, stripe, h)
    bar.fill.solid()
    bar.fill.fore_color.rgb = color
    bar.line.fill.background()
    bar.shadow.inherit = False
    return panel, bar


# Why "we always change both" is a problem: (heading, explanation).
PROBLEMS = [
    ("Parallele Arbeit blockiert",
     "3 Tickets, 3 Entwickler, dieselben 2 Dateien"),
    ("Fehler bleiben unbemerkt",
     "Zweite Klasse vergessen – es kompiliert"),
    ("Jede Änderung kostet doppelt",
     "2 Klassen, 2 Testsuiten, 2 Reviews"),
    ("Man muss alles verstehen",
     "Wer etwas ändert, muss beide Klassen kennen"),
]


# Short ticket titles for the diagram on slide 7, in the order of TICKETS.
TICKET_SHORT = ["Sortierung nach Name", "Quadratische Abweichung", "Mittelwert unter 3 m"]


def slide_why(prs):
    """Why changing both classes for every ticket is a problem."""
    s = new_slide(prs, "Warum ist hohe Kopplung ein Problem?")
    I = Inches

    msg_h = I(1.0)
    my = BOTTOM - msg_h
    content_bottom = my - GAP

    # Left: every ticket leads into both classes
    tw, th, tgap = I(3.1), I(1.0), I(0.35)
    ty0 = TOP + (content_bottom - TOP - 3 * th - 2 * tgap) // 2
    cx, cw, ch = M + I(3.85), I(2.45), I(1.35)
    class_ys = [TOP + I(0.35), content_bottom - I(0.35) - ch]
    for (y, name) in zip(class_ys, ("PeopleGroup", "DeviationReport")):
        class_box(s, cx, y, cw, ch, name, red=True)
    for i, ((key, _), title) in enumerate(zip(TICKETS, TICKET_SHORT)):
        ty = ty0 + i * (th + tgap)
        stripe_card(s, M, ty, tw, th, ACCENT, stripe=I(0.08))
        add_rich(s, M + I(0.08) + I(0.15), ty, tw - I(0.08) - I(0.25), th, [
            [(key, LABEL, MUTED, MONO_FONT, True)],
            [(title, 18, INK, BODY_FONT, True)],
        ], space_after=2).text_frame.vertical_anchor = MSO_ANCHOR.MIDDLE
        for y in class_ys:
            c = arrow(s, M + tw, ty + th // 2, cx, y + ch * (i + 1) // 4)
            c.line.width = Pt(1.5)

    # Right: the consequences
    rx = cx + cw + I(0.5)
    rw = M + CW - rx
    num_w = I(0.45)
    step = (content_bottom - TOP) // len(PROBLEMS)
    for i, (heading, text) in enumerate(PROBLEMS):
        py = TOP + i * step
        add_text(s, rx, py, num_w, I(0.45), str(i + 1), size=22, color=ACCENT, bold=True)
        add_rich(s, rx + num_w, py, rw - num_w, step, [
            [(heading, 22, INK, BODY_FONT, True)],
            [(text, 18, MUTED, BODY_FONT, False)],
        ], space_after=2)

    # Bottom: the conclusion, shown on click
    panel, bar = stripe_card(s, M, my, CW, msg_h, RED)
    tb = add_rich(s, M + I(0.12) + PAD, my, CW - I(0.12) - 2 * PAD, msg_h, [
        [("Hohe Kopplung", BODY, RED, BODY_FONT, True),
         (" gefährdet die Qualität", BODY, INK, BODY_FONT, True)],
        [("und macht die Entwicklung teuer und langsam.", BODY, INK, BODY_FONT, True)],
    ], space_after=0)
    tb.text_frame.vertical_anchor = MSO_ANCHOR.MIDDLE
    conclusion = s.shapes.add_group_shape([panel, bar, tb])
    conclusion.name = "Conclusion"
    appear_on_click(s, conclusion)



def slide_modularization(prs):
    s = new_slide(prs, "Prinzip: Modularisierung")
    I = Inches

    # Parnas quote: light card with an accent stripe on the left
    qh = I(1.75)
    stripe = I(0.12)
    add_panel(s, M, TOP, CW, qh, CARD)
    bar = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, M, TOP, stripe, qh)
    bar.fill.solid()
    bar.fill.fore_color.rgb = ACCENT
    bar.line.fill.background()
    bar.shadow.inherit = False
    box = add_rich(s, M + stripe + PAD, TOP, CW - stripe - 2 * PAD, qh, [
        [("„Jedes Modul verbirgt eine Entwurfsentscheidung, die sich ändern kann.“",
          28, INK, HEAD_FONT, True)],
        [("D. L. Parnas: On the Criteria To Be Used in Decomposing Systems into Modules, "
          "1972 (sinngemäß)", LABEL, MUTED, BODY_FONT, False)],
    ], space_after=10)
    box.text_frame.vertical_anchor = MSO_ANCHOR.MIDDLE

    # Two rules, each with its technical term
    rules = [
        ("Zusammengehörendes zusammenhalten", "hohe Kohäsion",
         "Was sich gemeinsam ändert, liegt in einem Modul."),
        ("Getrenntes nur über schmale Schnittstellen verbinden", "lose Kopplung",
         "Module wissen voneinander nur das Nötigste."),
    ]
    ry = TOP + qh + GAP
    rw = (CW - GAP) // 2
    for i, (rule, term, hint) in enumerate(rules):
        rx = M + i * (rw + GAP)
        add_panel(s, rx, ry, rw, BOTTOM - ry, CARD)
        add_text(s, rx + PAD, ry + PAD, rw - 2 * PAD, I(2.0), rule,
                 size=32, color=INK, font=HEAD_FONT, bold=True)
        add_rich(s, rx + PAD, BOTTOM - PAD - I(1.15), rw - 2 * PAD, I(1.15), [
            [("→ " + term, 28, ACCENT, BODY_FONT, True)],
            [(hint, SMALL, MUTED, BODY_FONT, False)],
        ], space_after=6)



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


def slide_target(prs):
    s = new_slide(prs, "Zielentwurf: vorher / nachher")
    I = Inches

    col_w = (CW - I(0.6)) // 2
    left_x, right_x = M, M + CW - col_w
    label_h = I(0.45)
    y = TOP + label_h
    for x, label, color in ((left_x, "VORHER", RED), (right_x, "NACHHER", PASS_GREEN)):
        add_text(s, x, TOP, col_w, label_h, label, size=LABEL, color=color, bold=True)
    divider = s.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, M + CW // 2, TOP,
                                     M + CW // 2, BOTTOM)
    divider.line.color.rgb = CARD
    divider.line.width = Pt(2)

    step_h = I(0.42)

    # Before: three classes, PeopleGroup with four tasks
    flow(s, left_x, y, col_w, [
        ("HeightsParser", ["liest Person-Daten"], None, "vector<Person>"),
        ("PeopleGroup", ["speichert · Mittelwert · Abweichung · sortiert",
                         "deviation_from_mean() in der Schnittstelle"], "red", "PeopleGroup"),
        ("DeviationReport", ["fragt PeopleGroup nach der Statistik",
                             "und formatiert den Bericht"], "red", None),
    ], I(1.3), step_h)

    # After: one decision per part
    note_h = I(0.75)  # two lines of the note below
    box_h = (BOTTOM - y - 3 * step_h - note_h) // 4
    flow(s, right_x, y, col_w, [
        ("HeightsParser", ["liest Person-Daten"], None, "vector<Person>"),
        ("reference_height(people)", ["Mittelwert oder Median? – nur hier entschieden"],
         "accent", "double ref"),
        ("deviations(people, ref)", ["reine Funktion"], None, "vector<double>"),
        ("DeviationReport", ["formatiert und schreibt – kennt keine Statistik"], None, None),
    ], box_h, step_h)
    add_text(s, right_x, BOTTOM - note_h, col_w, note_h,
             "PeopleGroup entfällt oder bleibt ein einfacher Container.",
             size=18, color=MUTED, italic=True, anchor=MSO_ANCHOR.BOTTOM)



def slide_summary(prs):
    new_slide(prs, "Zusammenfassung")


# Slide order; slide_api comes after the summary as a backup slide.
SLIDES = [slide_task, slide_result, slide_tests, slide_integration, slide_classes,
          slide_reasons, slide_why, slide_modularization, slide_target, slide_summary, slide_api]


def backup():
    """Copy the current deck to ppt/backup/ before writing it."""
    if not OUT.exists():
        return
    folder = OUT.parent / "backup"
    folder.mkdir(exist_ok=True)
    dst = folder / f"{OUT.stem}-{datetime.now():%Y%m%d-%H%M%S}.pptx"
    shutil.copy2(OUT, dst)
    print(f"Backup {dst}")


def replace_slide(number):
    """Rebuild only slide <number> inside the existing deck; other slides stay as they are."""
    prs = Presentation(OUT)
    ids = prs.slides._sldIdLst
    old = ids[number - 1]
    SLIDES[number - 1](prs)          # appended as the last slide
    new = ids[-1]
    ids.remove(new)
    old.addprevious(new)
    prs.part.drop_rel(old.rId)
    ids.remove(old)
    prs.save(OUT)


def insert_slide(number):
    """Add slide <number> to the existing deck; the other slides stay as they are.
    Slide numbers are PowerPoint fields and update themselves."""
    prs = Presentation(OUT)
    ids = prs.slides._sldIdLst
    SLIDES[number - 1](prs)          # appended as the last slide
    new = ids[-1]
    ids.remove(new)
    ids.insert(number - 1, new)
    prs.save(OUT)


def build_all(out=OUT):
    prs = Presentation()
    prs.slide_width, prs.slide_height = Emu(12192000), Inches(7.5)  # exact 16:9, as in lecture.pptx
    for build in SLIDES:
        build(prs)
    prs.save(out)


def main():
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--slide", type=int,
                        help="rebuild only this slide (1-based) in the existing deck")
    parser.add_argument("--insert", type=int,
                        help="add new slide at this position (1-based) to the existing deck")
    parser.add_argument("--all", action="store_true",
                        help="rebuild the whole deck; overwrites manual edits in every slide")
    parser.add_argument("--preview", type=Path,
                        help="build the whole deck into this file; lecture.pptx is not touched")
    args = parser.parse_args()
    if args.preview:
        build_all(args.preview)
        print(f"Saved {args.preview}")
        return
    if args.slide:
        backup()
        replace_slide(args.slide)
    elif args.insert:
        backup()
        insert_slide(args.insert)
    elif args.all or not OUT.exists():
        backup()
        build_all()
    else:
        parser.error(f"{OUT.name} exists; use --slide N or --all (overwrites manual edits)")
    print(f"Saved {OUT}")


if __name__ == "__main__":
    main()
