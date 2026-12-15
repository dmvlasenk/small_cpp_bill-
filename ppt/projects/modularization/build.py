"""Build ppt/projects/modularization/modularization.pptx.

Usage:
  python ppt/projects/modularization/build.py --slide 5   # rebuild only slide 5, keep the others as they are
  python ppt/projects/modularization/build.py --insert 4  # add new slide 4, keep the others as they are
  python ppt/projects/modularization/build.py --move 4 5  # move slide 4 to position 5
  python ppt/projects/modularization/build.py --all       # rebuild the whole deck (overwrites manual edits)
The current deck is copied to ppt/projects/modularization/backup/ before every write.
Requires: python-pptx (pip install python-pptx)

Style comes from ppt/scripts/deck_style.py.
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))  # shared modules

from deck_cli import run  # noqa: E402
from deck_style import *  # noqa: E402,F403

TALK = ("Modularisierung in der Softwareentwicklung mit KI "
        "an einem praktischen Beispiel")
SUBTITLE = "Vom Problem zur qualitätsgesicherten Implementierung"

# Description of the old Quantity class in the diagrams (short lines fit 18 pt)
QUANTITY_DESC = ["liest und speichert", "Menge, Einheit", "und trimmt Strings"]

# Font sizes: titles TITLE (36), all text BODY (24), diagrams, code and labels DIAGRAM;
# 18 pt is the usual minimum for anything on a slide
DIAGRAM = 18


def slide_title(prs):
    """Title slide in the ThirdParties style: no slide title line, large heading
    with a short accent rule below, subtitle and author."""
    s = prs.slides.add_slide(prs.slide_layouts[6])  # blank
    s.background.fill.solid()
    s.background.fill.fore_color.rgb = WHITE
    I = Inches
    x, w = M + I(0.52), CW - I(0.6)
    add_text(s, x, I(1.4), w, I(2.5), TALK,
             size=40, color=INK, font=HEAD_FONT, bold=True, anchor=MSO_ANCHOR.BOTTOM)
    rule = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, x, I(4.12), I(1.6), I(0.07))
    rule.fill.solid()
    rule.fill.fore_color.rgb = ACCENT
    rule.line.fill.background()
    rule.shadow.inherit = False
    add_text(s, x, I(4.4), w, I(0.6), SUBTITLE, size=BODY, color=MUTED)
    add_text(s, x, I(4.95), w, I(0.4), "Dr. Dmitry Vlasenko", size=BODY, color=MUTED)


GOAL = "Ein Programm so bauen, dass es sich weiterentwickeln lässt."
QUESTIONS = [
    "Welche Strukturprobleme zeigt KI-generierter Code?",
    "Woran erkennt man gute Modularisierung?",
    "Wie wendet man Modularisierung an?",
]


def slide_goal(prs):
    """Goal of the talk as a large statement, the three questions in one card below it,
    styled like the takeaways on the last slide."""
    s = new_slide(prs, "Ziel heute")
    I = Inches
    goal_h = I(0.9)
    add_text(s, M, TOP, CW, goal_h, GOAL, size=28, color=INK, font=HEAD_FONT, bold=True,
             anchor=MSO_ANCHOR.MIDDLE)
    cy = TOP + goal_h + GAP
    ch = BOTTOM - cy
    add_panel(s, M, cy, CW, ch, CARD)
    tx, tw = M + 2 * PAD, CW - 4 * PAD
    head_h, item_h = I(0.6), I(0.5)
    gap = (ch - head_h - len(QUESTIONS) * item_h) // (len(QUESTIONS) + 2)
    y = cy + gap
    add_text(s, tx, y, tw, head_h, "Leitfragen", size=BODY, color=INK, font=HEAD_FONT,
             bold=True, anchor=MSO_ANCHOR.MIDDLE)
    y += head_h + gap
    for i, question in enumerate(QUESTIONS):
        add_rich(s, tx, y, tw, item_h, [
            [(f"{i + 1}   ", BODY, MUTED, BODY_FONT, True),
             (question, BODY, INK, BODY_FONT, False)],
        ], space_after=0).text_frame.vertical_anchor = MSO_ANCHOR.MIDDLE
        y += item_h + gap


PROMPT = [
    "Schreibe ein objektorientiertes C++-Programm.",
    "Die Eingabe ist eine Textdatei mit einer Einkaufsliste im Format der angehängten "
    "Datei: Artikel, Preis pro Einheit, Menge.",
    "Aufgabe: Hänge an jeden Eintrag den Betrag der Position an und gib am Ende "
    "die Gesamtsumme aus.",
    "Die Implementierung muss alle Tests bestehen.",
]

ATTACHMENT_NAME = "input.txt"
ATTACHMENT = [
    "Milk, 2.20, 2l",
    "Apples, 3.50, 1.5kg",
    "Bread, 1.80, 1",
]


def slide_task(prs):
    s = new_slide(prs, "Aufgabe für Claude")
    h = BOTTOM - TOP

    # Prompt card (left)
    px, pw = M, Inches(7.4)
    add_panel(s, px, TOP, pw, h, CARD)
    y = panel_header(s, px, TOP, pw, "PROMPT", MUTED,
                     label_size=DIAGRAM, name_size=DIAGRAM)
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
    y = panel_header(s, ax, TOP, aw, "ANHANG", CODE_DIM, ATTACHMENT_NAME,
                     label_size=DIAGRAM, name_size=DIAGRAM)
    code_lines(s, ax + PAD, y, aw - 2 * PAD, BOTTOM - PAD - y, ATTACHMENT, size=DIAGRAM)



COMMAND = "bill.exe Input.txt Output.txt"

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
    add_run(p, COMMAND, DIAGRAM, INK, MONO_FONT)

    # Input and output panels with an arrow between them
    msg_h = STRATEGY_SHORT_H
    py = TOP + ch + GAP
    ph = BOTTOM - Inches(1.0) - GAP - msg_h - GAP - py   # above both message cards
    aw = Inches(0.45)
    pw = (CW - aw - 2 * Inches(0.15)) // 2
    panels = (
        (M, "Input.txt", ATTACHMENT, False),
        (M + CW - pw, "Output.txt", OUTPUT, True),
    )
    for px, name, lines, hl in panels:
        add_panel(s, px, py, pw, ph, CODE_BG)
        add_text(s, px + PAD, py + PAD, pw - 2 * PAD, Inches(0.4), name, size=DIAGRAM,
                 color=CODE_ACCENT, font=MONO_FONT, bold=True)   # file name only
        y = py + PAD + HEADER
        code_lines(s, px + PAD, y, pw - 2 * PAD, py + ph - PAD - y, lines,
                   size=DIAGRAM, highlight_last_field=hl, separators=(", ", ": "))

    arrow = s.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, M + pw + Inches(0.15),
                               py + ph // 2 - Inches(0.22), aw, Inches(0.44))
    arrow.fill.solid()
    arrow.fill.fore_color.rgb = ACCENT
    arrow.line.fill.background()
    arrow.shadow.inherit = False

    # Bottom: the conclusion in a light card, below it on click the doubt, large, in a
    # blue one; both full width
    dh = Inches(1.0)
    cy = BOTTOM - dh - GAP - msg_h
    add_panel(s, M, cy, CW, msg_h, CARD)
    add_text(s, M + PAD, cy, CW - 2 * PAD, msg_h,
             "Alles funktioniert, die Tests sind bestanden – fertig!",
             size=BODY, color=INK, bold=True, anchor=MSO_ANCHOR.MIDDLE)
    dy = BOTTOM - dh
    panel = add_panel(s, M, dy, CW, dh, RED_BG)
    text = add_text(s, M, dy, CW, dh, "Oder nicht?", size=TITLE, color=HL_TEXT,
                    bold=True, anchor=MSO_ANCHOR.MIDDLE, align=PP_ALIGN.CENTER)
    doubt = s.shapes.add_group_shape([panel, text])
    doubt.name = "Doubt"
    appear_on_click(s, doubt)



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


STRATEGY_H = Inches(1.0)   # height of the strategy message card
STRATEGY_SHORT_H = Inches(0.75)  # height of a one-line card


def strategy_message(s, lines=("Denken Sie über Ihre Teststrategie nach,",
                                "um die Qualität Ihres Produkts sicherzustellen!")):
    """Light card at the bottom with a two-line conclusion (default: think about your
    test strategy)."""
    bh = STRATEGY_H
    add_panel(s, M, BOTTOM - bh, CW, bh, CARD)
    box = s.shapes.add_textbox(M + PAD, BOTTOM - bh, CW - 2 * PAD, bh)
    tf = box.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    no_margins(tf)
    p = tf.paragraphs[0]
    add_run(p, lines[0], BODY, INK, bold=True)
    p.add_line_break()
    add_run(p, lines[1], BODY, INK, bold=True)


def slide_tests(prs):
    """Backup slide at the end of the deck: the generated tests are all green."""
    s = new_slide(prs, "Automatisch generierte Tests: alles grün")
    strategy_message(s)
    bh = STRATEGY_H

    h = BOTTOM - bh - GAP - TOP
    bottom = TOP + h

    # CTest output (left)
    tx, tw = M, Inches(5.3)
    add_panel(s, tx, TOP, tw, h, CODE_BG)
    y = panel_header(s, tx, TOP, tw, "TESTS", CODE_DIM, "ctest -C Release",
                     label_size=DIAGRAM, name_size=DIAGRAM)
    n = len(CTEST_NAMES)
    width = max(len(name) for name in CTEST_NAMES) + 1
    rows = [[(f"{i}/{n} ", DIAGRAM, CODE_DIM, MONO_FONT, False),
             (name.ljust(width), DIAGRAM, CODE_FG, MONO_FONT, False),
             ("Passed", DIAGRAM, PASS_GREEN, MONO_FONT, True)]
            for i, name in enumerate(CTEST_NAMES, 1)]
    rows.append([(f"100% tests passed out of {n}", DIAGRAM, PASS_GREEN, MONO_FONT, True)])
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
             [[(q, BODY, MUTED, BODY_FONT, False)] for q in questions], space_after=8)



# Test strategy: integration tests run the real program on an input file.
# Examples taken from tests/data/cases/success/ (<case>.in, <case>.out, <case>.err).
SUCCESS_IN = ATTACHMENT     # HappyPath1.in
SUCCESS_OUT = OUTPUT        # HappyPath1.out
# Invalid lines: (bad input line, expected warning on stderr); the line is skipped.
FAIL_CASES = [
    ("Milk, -2.20, 2l", "line 1 skipped: invalid price: '-2.20'"),       # NegativePrice
    ("Bread 1.80, 2", "line 2 skipped: expected 3 fields, found 2"),     # SkipInvalidLines
]


def slide_integration(prs):
    s = new_slide(prs, "Qualitätsgesicherte Entwicklung")

    # SUCCESS group (top): input and expected report side by side
    sh = Inches(2.55)  # 4 report lines incl. the total
    add_panel(s, M, TOP, CW, sh, CODE_BG)
    y = panel_header(s, M, TOP, CW, "ERFOLG", PASS_GREEN, "gültig → erwartete Rechnung",
                     name_color=WHITE, name_font=BODY_FONT,
                     label_size=DIAGRAM, name_size=DIAGRAM)
    col_w = (CW - 2 * PAD - GAP) // 2
    report = []
    for line in SUCCESS_OUT:
        sep = ", " if ", " in line else ": "
        head, tail = line.rsplit(sep, 1)
        report.append([(head + sep, DIAGRAM, CODE_FG, MONO_FONT, False),
                       (tail, DIAGRAM, PASS_GREEN, MONO_FONT, True)])
    columns = (
        ("Eingabe", [[(line, DIAGRAM, CODE_FG, MONO_FONT, False)] for line in SUCCESS_IN]),
        ("Rechnung", report),
    )
    for i, (label, rows) in enumerate(columns):
        cx = M + PAD + i * (col_w + GAP)
        add_text(s, cx, y, col_w, Inches(0.3), label, size=DIAGRAM, color=CODE_DIM, bold=True)
        add_rich(s, cx, y + Inches(0.35), col_w, TOP + sh - PAD - y - Inches(0.35), rows,
                 space_after=2)

    # FAIL group (bottom): one line per case, bad input and the expected warning
    fy = TOP + sh + GAP
    fb = BOTTOM - STRATEGY_H - GAP   # bottom of the FAIL group, above the message
    add_panel(s, M, fy, CW, fb - fy, CODE_BG)
    y = panel_header(s, M, fy, CW, "FEHLER", CODE_ACCENT,
                     "ungültige Zeile → erwartete Warnung + erwartete Rechnung ohne die Zeile",
                     name_color=WHITE, name_font=BODY_FONT,
                     label_size=DIAGRAM, name_size=DIAGRAM)
    width = max(len(bad) for bad, _ in FAIL_CASES) + 2
    rows = [[(bad.ljust(width), DIAGRAM, CODE_FG, MONO_FONT, False),
             (warning, DIAGRAM, CODE_ACCENT, MONO_FONT, True)]
            for bad, warning in FAIL_CASES]
    add_rich(s, M + PAD, y, CW - 2 * PAD, fb - PAD - y, rows, space_after=6)

    # Bottom: the conclusion
    strategy_message(s, ("Das Programm wird weiterentwickelt –",
                         "Tests stellen sicher, dass Änderungen nichts kaputt machen."))



def class_diagram(s, mark=None, compact=False, staged=False):
    """Classes and calls of slide 7: main -> ShoppingList -> Product -> Quantity.
    In the descriptions "und" marks a place where the class could be split;
    mark="und" highlights it. compact: flatter, leaves about 1 inch at the bottom.
    staged: at first only the class names; on the first click calls 1-5, on the
    second calls 6-9, on the third the class descriptions."""
    I = Inches
    first, second, described = [], [], []   # shapes shown on the clicks, if staged

    def cls(x, y, w, h, name, description):
        if not staged:
            class_box(s, x, y, w, h, name, description, mark=mark)
            return
        # The box holds name and description, the description invisible; a copy on
        # top with an invisible name and no fill shows the description on the third
        # click. Both lay out the same text, so the name stays where it is.
        box = class_box(s, x, y, w, h, name, description, mark=mark)
        overlay = class_box(s, x, y, w, h, name, description, mark=mark)
        overlay.fill.background()
        overlay.line.fill.background()
        for shape, hidden in ((box, slice(1, None)), (overlay, slice(0, 1))):
            for p in shape.text_frame.paragraphs[hidden]:
                for r in p.runs:
                    clr = r.font.color._xFill.find(qn("a:srgbClr"))
                    etree.SubElement(clr, qn("a:alpha"), val="0")
        described.append(overlay)

    main_h = I(0.65) if compact else I(0.85)
    cls(M, TOP, CW, main_h, "main()", ["erstellt die Rechnung aus der Einkaufsliste"])
    main_bottom = TOP + main_h

    # Bottom row
    # tall narrow boxes: room between the call arrows and for their labels
    by, bh = (main_bottom + I(0.8), I(2.5)) if compact else (I(3.4), I(2.95))
    list_x, list_w = M, I(1.8)
    item_w, quantity_w = I(2.0), I(2.15)
    quantity_x = M + CW - quantity_w
    gap = (CW - list_w - item_w - quantity_w) // 2
    item_x = list_x + list_w + gap
    cls(list_x, by, list_w, bh, "ShoppingList",
        ["liest die Datei", "und summiert", "die Beträge", "und gibt", "die Rechnung aus"])
    cls(item_x, by, item_w, bh, "Product",
        ["zerlegt eine Zeile", "und speichert", "die Daten",
         "und berechnet", "den Betrag", "und gibt", "die Zeile aus"])
    cls(quantity_x, by, quantity_w, bh, "Quantity", QUANTITY_DESC)

    # main -> ShoppingList; numbers follow the call order, * = called in a loop
    ax = list_x + list_w // 2
    first.append(arrow(s, ax, main_bottom, ax, by))
    l1, l6 = (I(0.08), I(0.42)) if compact else (I(0.25), I(0.7))
    first.append(call_label(s, ax + I(0.15), main_bottom + l1, I(3.0), "1", "load(filename)"))
    second.append(call_label(s, ax + I(0.15), main_bottom + l6, I(3.0), "6", "print(filename)"))

    # Caller -> callee, three calls each; the one-line label sits above its arrow
    def calls(x1, x2, items):
        for i, (number, call, result) in enumerate(items):
            y = (by + I(0.7) + i * (bh - I(0.95)) // 2 if compact
                 else by + I(0.8) + i * (bh - I(1.1)) // 2)
            stage = first if int(number.rstrip("*")) <= 5 else second
            stage.append(arrow(s, x1, y, x2, y))
            stage.append(call_label(s, x1 + I(0.08), y - I(0.4), x2 - x1 - I(0.08), number,
                                    call, result, h=I(0.3), inline=True))

    calls(list_x + list_w, item_x, [("3*", "create(string)", "Product"),
                                    ("7*", "dump()", "string"),
                                    ("8*", "totalPrice()", "double")])
    calls(item_x + item_w, quantity_x, [("4", "trim(string)", "string"),
                                        ("5", "create(string)", "Quantity"),
                                        ("9", "value()", "double")])

    # ShoppingList -> Quantity::trim, routed below Product
    ey = by + bh + (I(0.22) if compact else I(0.3))
    sx = list_x + list_w // 2
    qx = quantity_x + quantity_w // 2
    first.append(line(s, sx, by + bh, sx, ey))
    first.append(line(s, sx, ey, qx, ey))
    first.append(arrow(s, qx, ey, qx, by + bh))
    first.append(call_label(s, item_x, ey + I(0.04), item_w + gap, "2*", "trim(string)",
                            "string", h=I(0.3), inline=True))

    if staged:
        appear_on_click(s, *(s.shapes.add_group_shape(g) for g in (first, second, described)))


def slide_classes(prs):
    # The question for the audience is the title
    s = new_slide(prs, "Unter der Haube: Lässt sich das leicht ändern?")
    class_diagram(s, staged=True)


def slide_classes_und(prs):
    """Slide 7 again: every "und" in the class descriptions is highlighted, a place
    where the class could be split."""
    s = new_slide(prs, "Signal zur Modularisierung: „und“")
    class_diagram(s, mark="und", compact=True)

    # Bottom: the rule of thumb
    msg_h = Inches(0.95)
    my = BOTTOM - msg_h
    add_panel(s, M, my, CW, msg_h, CARD)
    add_rich(s, M + PAD, my, CW - 2 * PAD, msg_h, [[
        ("Faustregel", BODY, INK, BODY_FONT, True),
        (" (vgl. R. C. Martin, Clean Code, Kap. 10)", BODY, MUTED, BODY_FONT, False),
        (": In der Beschreibung einer Klasse soll kein ", BODY, INK, BODY_FONT, True),
        ("„und“", BODY, ACCENT, BODY_FONT, True),
        (" vorkommen.", BODY, INK, BODY_FONT, True),
    ]], space_after=0).text_frame.vertical_anchor = MSO_ANCHOR.MIDDLE



# What is to be done next (slide 6 and the slides after it): (kind, title, example
# input). Each task changes Quantity for a different reason.
NEXT_TASKS = [
    ("Feature", "Menge in Gramm, Preis pro kg", "Cheese, 12.90, 250g"),
    ("Feature", "CSV-Eingabe (de-DE)",
     "Apples; 3,50; 1,5kg"),
    ("Bug", "Zeile nur mit Tab wird nicht ignoriert", "<Tab>"),
]
# The tasks of slide 6 itself: the separator feature, the EUR suffix in the output
# (example: the Apples line and the Total line of the output) and the bug
BACKLOG_TASKS = [
    NEXT_TASKS[1],
    ("Feature", "EUR neben den Preisen", "Apples, 3.50 EUR, 1.5kg, 5.25 EUR\nTotal: 5.25 EUR"),
    NEXT_TASKS[2],
]


def example_box(s, x, y, w, h, text):
    """White box with an example input line, as on slide 6. Several lines
    (separated by newlines) are left-aligned with each other."""
    box = add_panel(s, x, y, w, h, WHITE)
    box.adjustments[0] = 0.2
    box.line.color.rgb = CARD_LINE
    box.line.width = CARD_BORDER
    tf = box.text_frame
    no_margins(tf)
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    lines = text.split("\n")
    if len(lines) > 1:
        tf.margin_left = Inches(0.17)
    for i, line in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = PP_ALIGN.CENTER if len(lines) == 1 else PP_ALIGN.LEFT
        add_run(p, line, DIAGRAM, INK, MONO_FONT)
    return box


def task_card(s, x, y, w, h, task):
    """One task of slide 6 in a column card: kind, title, example input at the bottom."""
    I = Inches
    kind, title, example = task
    add_panel(s, x, y, w, h, CARD)
    ex_h = I(0.5)
    add_rich(s, x + PAD, y + I(0.2), w - 2 * PAD, h - ex_h - I(0.45), [
        [(kind.upper(), DIAGRAM, MUTED, BODY_FONT, True)],
        [(title, BODY, INK, BODY_FONT, True)],
    ], space_after=2)
    example_box(s, x + PAD, y + h - I(0.2) - ex_h, w - 2 * PAD, ex_h, example)


# Height of a card of slide 6: three cards above the one-inch question
WIDE_CARD_H = (BOTTOM - Inches(1.0) - GAP - TOP - 2 * GAP) // 3


def wide_card(s, x, y, w, h, task, ex_w=Inches(5.0), ex_h=Inches(0.6)):
    """One task as on slide 6: kind and title on the left, the example input on
    the right in a white box, like a line of the input file. Returns the shapes."""
    I = Inches
    kind, title, example = task
    panel = add_panel(s, x, y, w, h, CARD)
    tb = add_rich(s, x + PAD, y, w - 2 * PAD - ex_w - GAP, h, [
        [(kind.upper(), DIAGRAM, MUTED, BODY_FONT, True)],
        [(title, BODY, INK, BODY_FONT, True)],
    ], space_after=2)
    tb.text_frame.vertical_anchor = MSO_ANCHOR.MIDDLE
    # One more line of the example makes the box taller
    box_h = ex_h + example.count("\n") * I(0.35)
    ex = example_box(s, x + w - PAD - ex_w, y + (h - box_h) // 2, ex_w, box_h, example)
    return [panel, tb, ex]


def backlog(s, by, conclusion_rows, tasks=NEXT_TASKS, msg_h=Inches(1.05), boxes=None,
            box_gap=GAP, extras=None, wide=False, before=()):
    """The tasks of slide 6 as cards from y = by down, and the conclusion below them
    (msg_h high), shown on click. boxes, if given, replaces the conclusion with several
    boxes one below the other, a list of (rows, height), each shown on its own click.
    extras, if given, holds per box a list of further shapes shown on the same click.
    wide: the cards as on slide 6, one below the other, example on the right.
    before: shapes shown one per click before the boxes."""
    I = Inches
    if boxes is None:
        boxes = [(conclusion_rows, msg_h)]

    # Middle: one card per task
    my = BOTTOM - sum(h for _, h in boxes) - (len(boxes) - 1) * box_gap
    ty = by + I(0.4)
    th = my - box_gap - ty
    if wide:
        # as high as on slide 6, centred in the free space
        ch = min(WIDE_CARD_H, (th - (len(tasks) - 1) * box_gap) // len(tasks))
        y0 = ty + (th - len(tasks) * ch - (len(tasks) - 1) * box_gap) // 2
        for i, task in enumerate(tasks):
            wide_card(s, M, y0 + i * (ch + box_gap), CW, ch, task)
    else:
        tw = (CW - (len(tasks) - 1) * GAP) // len(tasks)
        for i, task in enumerate(tasks):
            task_card(s, M + i * (tw + GAP), ty, tw, th, task)

    # Bottom: the conclusion boxes, shown one per click
    shown = []
    for i, (rows, h) in enumerate(boxes):
        panel = add_panel(s, M, my, CW, h, CARD)
        tb = add_rich(s, M + PAD, my, CW - 2 * PAD, h, rows, space_after=2)
        tb.text_frame.vertical_anchor = MSO_ANCHOR.MIDDLE
        conclusion = s.shapes.add_group_shape([panel, tb] + (extras[i] if extras else []))
        conclusion.name = "Conclusion" if len(boxes) == 1 else f"Conclusion {i + 1}"
        shown.append(conclusion)
        my += h + box_gap
    appear_on_click(s, *before, *shown)




def slide_backlog(prs):
    """The program is to be developed further: two features and a bug
    as light cards one below the other, and a large blue question at the end;
    everything is shown at once."""
    s = new_slide(prs, "Was als Nächstes zu tun ist")
    I = Inches
    question_h = I(1.0)
    qy = BOTTOM - question_h
    cards_top = TOP
    ch = WIDE_CARD_H
    ex_w, ex_h = I(5.0), I(0.6)   # example box, wide enough for the Apples output line
    for i, (kind, title, example) in enumerate(BACKLOG_TASKS):
        cy = cards_top + i * (ch + GAP)
        card = s.shapes.add_group_shape(wide_card(s, M, cy, CW, ch, (kind, title, example),
                                                  ex_w, ex_h))
        card.name = f"Requirement {i + 1}"
    panel = add_panel(s, M, qy, CW, question_h, RED_BG)
    text = add_text(s, M, qy, CW, question_h, "Wie leicht können wir unser Programm ändern?",
                    size=TITLE, color=HL_TEXT, bold=True, anchor=MSO_ANCHOR.MIDDLE,
                    align=PP_ALIGN.CENTER)
    question = s.shapes.add_group_shape([panel, text])
    question.name = "Question"


def slide_reasons(prs):
    """Answer to slide 5: two backlog tickets, each changes Quantity."""
    s = new_slide(prs, "Was ändert sich an Quantity?")
    I = Inches

    # Top: Quantity and its public interface; trim comes from another side
    dy, dh = TOP, I(1.5)
    quantity_w, side_w = I(2.6), I(3.0)
    qx = (I(13.333) - quantity_w) // 2
    diagram = [class_box(s, qx, dy, quantity_w, dh, "Quantity", QUANTITY_DESC)]

    highlights = []   # create on the first click, trim on the second, as on slide 10

    def call(x1, x2, y, text, result, align=PP_ALIGN.LEFT, marked=False):
        diagram.append(arrow(s, x1, y, x2, y))
        lx = min(x1, x2) + I(0.1)
        label = add_rich(s, lx, y - I(0.33), abs(x2 - x1) - I(0.2), I(0.3), [
            [(text, DIAGRAM, INK, BODY_FONT, False), (f" → {result}", DIAGRAM, MUTED, BODY_FONT, False)],
        ], space_after=0)
        label.text_frame.paragraphs[0].alignment = align
        diagram.append(label)
        if marked:
            hl = add_panel(s, min(x1, x2) + I(0.04), y - I(0.37), abs(x2 - x1) - I(0.12),
                           I(0.36), RED_BG)
            hl.adjustments[0] = 0.2
            tf = hl.text_frame
            no_margins(tf)
            tf.margin_left = tf.margin_right = I(0.06)
            tf.vertical_anchor = MSO_ANCHOR.MIDDLE
            tf.paragraphs[0].alignment = align
            add_run(tf.paragraphs[0], text, DIAGRAM, HL_TEXT)
            add_run(tf.paragraphs[0], f" → {result}", DIAGRAM, HL_DESC)
            highlights.append(hl)

    # the calls of slide 7: Product calls create and value, trim comes from
    # ShoppingList and Product
    for i, (text, result) in enumerate([("create(string)", "Quantity"),
                                        ("value()", "double")]):
        call(qx - side_w, qx, dy + I(0.7) + i * I(0.5), text, result,
             marked=text.startswith("create"))
    call(qx + quantity_w + side_w, qx + quantity_w, dy + I(0.95), "trim(string)", "string",
         PP_ALIGN.RIGHT, marked=True)
    s.shapes.add_group_shape(diagram)  # Quantity and its calls move as one
    # The highlights lie above the group, so they cover the plain labels
    for hl in highlights:
        s.shapes._spTree.append(hl._element)

    # Middle and bottom: the backlog without the grams ticket and the
    # conclusion "niedrige Kohäsion"
    backlog(s, dy + dh - I(0.25), None, tasks=NEXT_TASKS[1:], box_gap=I(0.15),
            before=highlights, boxes=[
        ([[("Quantity", BODY, INK, MONO_FONT, True),
           (" ändert sich aus ganz verschiedenen Gründen.", BODY, INK, BODY_FONT, True)]],
         I(0.6)),
        ([[("Kohäsion: wie eng die Teile einer Klasse zusammengehören.", BODY, INK, BODY_FONT, True)],
          [("Quantity", BODY, INK, MONO_FONT, True),
           (" hat eine ", BODY, INK, BODY_FONT, True),
           ("niedrige Kohäsion", BODY, RED, BODY_FONT, True)]],
         I(1.0)),
    ])


# Why low cohesion of Quantity is a problem: (heading, explanation).
COHESION_PROBLEMS = [
    ("Unnötige Abhängigkeiten",
     "ShoppingList braucht Quantity nur für trim"),
    ("Schwer zu finden",
     "Wer sucht trim in der Klasse Quantity?"),
    ("Die Klasse wächst weiter",
     "Jede Formatfrage landet in Quantity"),
]

# Part of Quantity each task changes, in the order of NEXT_TASKS.
TICKET_PART = ["value()", "create()", "trim()"]


def slide_cohesion(prs):
    """Why low cohesion is a problem: two tickets, three unrelated parts of one class."""
    s = new_slide(prs, "Warum ist niedrige Kohäsion ein Problem?")
    I = Inches

    msg_h = I(1.0)
    my = BOTTOM - msg_h
    content_bottom = my - GAP

    # Left: every ticket next to its own part of Quantity
    tw, th, tgap = I(2.6), I(1.2), I(0.25)
    ty0 = TOP + I(0.25) + (content_bottom - TOP - I(0.25) - 3 * th - 2 * tgap) // 2
    cx, cw = M + tw + I(0.35), I(2.7)
    add_panel(s, cx, TOP, cw, content_bottom - TOP, CARD).adjustments[0] = 0.06
    add_text(s, cx, TOP + I(0.08), cw, I(0.4), "Quantity", size=DIAGRAM, color=INK,
             font=MONO_FONT, bold=True, align=PP_ALIGN.CENTER)
    part_h = I(0.8)
    # the tasks of slide 6 (without the grams ticket): kind and title as there,
    # smaller, each next to the part of Quantity it changes; value() below,
    # changed by no ticket, highlighted like the other parts
    rows = list(zip(NEXT_TASKS[1:], TICKET_PART[1:])) + [(None, TICKET_PART[0])]
    for i, (task, part) in enumerate(rows):
        ty = ty0 + i * (th + tgap)
        if task:
            kind, title, _ = task
            add_panel(s, M, ty, tw, th, CARD)
            add_rich(s, M + I(0.2), ty, tw - I(0.35), th, [
                [(kind.upper(), DIAGRAM, MUTED, BODY_FONT, True)],
                [(title, DIAGRAM, INK, BODY_FONT, True)],
            ], space_after=2).text_frame.vertical_anchor = MSO_ANCHOR.MIDDLE
        py = ty + (th - part_h) // 2
        box = class_box(s, cx + I(0.15), py, cw - I(0.3), part_h, part, wrap=False, red=True)
        box.text_frame.paragraphs[0].runs[0].font.size = Pt(DIAGRAM)

    # Right: the consequences
    rx = cx + cw + I(0.3)
    rw = M + CW - rx
    num_w = I(0.4)
    step = (content_bottom - TOP) // len(COHESION_PROBLEMS)
    for i, (heading, text) in enumerate(COHESION_PROBLEMS):
        py = TOP + i * step
        add_text(s, rx, py, num_w, I(0.45), str(i + 1), size=BODY, color=ACCENT, bold=True)
        add_rich(s, rx + num_w, py, rw - num_w, step, [
            [(heading, BODY, INK, BODY_FONT, True)],
            [(text, BODY, MUTED, BODY_FONT, False)],
        ], space_after=2)

    # Bottom: the conclusion, shown on click
    panel = add_panel(s, M, my, CW, msg_h, CARD)
    tb = add_rich(s, M + PAD, my, CW - 2 * PAD, msg_h, [
        [("Niedrige Kohäsion", BODY, RED, BODY_FONT, True),
         (" macht Klassen schwer verständlich", BODY, INK, BODY_FONT, True)],
        [("und schwer änderbar.", BODY, INK, BODY_FONT, True)],
    ], space_after=0)
    tb.text_frame.vertical_anchor = MSO_ANCHOR.MIDDLE
    conclusion = s.shapes.add_group_shape([panel, tb])
    conclusion.name = "Conclusion"
    appear_on_click(s, conclusion)


def change_pair(prs, title, left, right, left_calls, right_calls, marked, task, boxes):
    """Two classes of slide 7 with their incoming calls (no call numbers), a ticket
    of slide 6 below them and the conclusion boxes, one per click. left, right:
    (name, description lines, width); *_calls: (call, result or None); marked:
    (class name, call) of the calls the ticket changes, highlighted on the first click."""
    s = new_slide(prs, title)
    I = Inches

    # Top: the classes; the arrows into the left one start at the left edge
    dy, dh = TOP, I(2.2)
    (lname, ldesc, lw), (rname, rdesc, rw) = left, right
    gap_w = (CW - lw - rw) // 2
    x0 = M
    lx = x0 + gap_w
    rx = lx + lw + gap_w
    class_box(s, lx, dy, lw, dh, lname, ldesc)
    class_box(s, rx, dy, rw, dh, rname, rdesc)

    highlights = []   # the marked calls, highlighted on the first click

    def calls(x1, x2, callee, items):
        step = I(0.7)
        top = dy + (dh - (len(items) - 1) * step) // 2 + I(0.2)
        for i, (call, result) in enumerate(items):
            y = top + i * step
            arrow(s, x1, y, x2, y)
            tail = [(f" → {result}", DIAGRAM, MUTED, BODY_FONT, False)] if result else []
            add_rich(s, x1 + I(0.12), y - I(0.36), x2 - x1 - I(0.12), I(0.32), [
                [(call, DIAGRAM, INK, BODY_FONT, False)] + tail,
            ], space_after=0)
            if (callee, call) in marked:
                hl = add_panel(s, x1 + I(0.04), y - I(0.4), x2 - x1 - I(0.12), I(0.36), RED_BG)
                hl.adjustments[0] = 0.2
                tf = hl.text_frame
                no_margins(tf)
                tf.margin_left = I(0.08)
                tf.vertical_anchor = MSO_ANCHOR.MIDDLE
                tf.paragraphs[0].alignment = PP_ALIGN.LEFT
                add_run(tf.paragraphs[0], call, DIAGRAM, HL_TEXT)
                if result:
                    add_run(tf.paragraphs[0], f" → {result}", DIAGRAM, HL_DESC)
                highlights.append(hl)

    calls(x0, lx, lname, left_calls)
    calls(lx + lw, rx, rname, right_calls)

    # Middle and bottom: the ticket right below the diagram (backlog puts it
    # 0.4 in below by) and the conclusions
    backlog(s, dy + dh + GAP - I(0.4), None, tasks=[task], box_gap=I(0.15),
            extras=[highlights] + [[]] * (len(boxes) - 1), wide=True, boxes=boxes)


PRODUCT_DESC = ["zerlegt eine Zeile", "und speichert die Daten",
                "und berechnet den Betrag", "und gibt die Zeile aus"]


def slide_coupling(prs):
    """The semicolon ticket next to the calls of slide 5: on the first click both
    create() calls are highlighted with the conclusion that both classes change,
    on the second click the conclusion "hohe Kopplung"."""
    change_pair(
        prs, "Was ändert sich an Product und Quantity?",
        ("Product", PRODUCT_DESC, Inches(2.9)), ("Quantity", QUANTITY_DESC, Inches(2.4)),
        [("create(string)", "Product"), ("dump()", "string"), ("totalPrice()", "double")],
        [("trim(string)", "string"), ("create(string)", "Quantity"), ("value()", "double")],
        {("Product", "create(string)"), ("Quantity", "create(string)")},
        NEXT_TASKS[1], [
            ([[("Wir müssen ", BODY, INK, BODY_FONT, True),
               ("Product", BODY, INK, MONO_FONT, True),
               (" und ", BODY, INK, BODY_FONT, True),
               ("Quantity", BODY, INK, MONO_FONT, True),
               (" ändern.", BODY, INK, BODY_FONT, True)]],
             Inches(0.6)),
            ([[("Kopplung: wie stark Klassen voneinander abhängen.", BODY, INK, BODY_FONT, True)],
              [("Product", BODY, INK, MONO_FONT, True),
               (" und ", BODY, INK, BODY_FONT, True),
               ("Quantity", BODY, INK, MONO_FONT, True),
               (" haben eine ", BODY, INK, BODY_FONT, True),
               ("hohe Kopplung", BODY, RED, BODY_FONT, True)]],
             Inches(1.0)),
        ])


def slide_coupling_eur(prs):
    """The EUR ticket next to the calls into ShoppingList and Product: on the first
    click print() and dump() are highlighted with the conclusion that both classes
    change, on the second click "also hohe Kopplung"."""
    change_pair(
        prs, "Was ändert sich an ShoppingList und Product?",
        ("ShoppingList", ["liest die Datei", "und summiert die Beträge",
                          "und gibt die Rechnung aus"], Inches(2.9)),
        ("Product", PRODUCT_DESC, Inches(2.9)),
        [("load(filename)", None), ("print(filename)", None)],
        [("create(string)", "Product"), ("dump()", "string"), ("totalPrice()", "double")],
        {("ShoppingList", "print(filename)"), ("Product", "dump()")},
        BACKLOG_TASKS[1], [
            ([[("Wir müssen ", BODY, INK, BODY_FONT, True),
               ("ShoppingList", BODY, INK, MONO_FONT, True),
               (" und ", BODY, INK, BODY_FONT, True),
               ("Product", BODY, INK, MONO_FONT, True),
               (" ändern.", BODY, INK, BODY_FONT, True)]],
             Inches(0.6)),
            ([[("Auch ", BODY, INK, BODY_FONT, True),
               ("ShoppingList", BODY, INK, MONO_FONT, True),
               (" und ", BODY, INK, BODY_FONT, True),
               ("Product", BODY, INK, MONO_FONT, True),
               (" haben eine ", BODY, INK, BODY_FONT, True),
               ("hohe Kopplung", BODY, RED, BODY_FONT, True)]],
             Inches(0.6)),
        ])


# Why "we always change both" is a problem: (heading, explanation).
PROBLEMS = [
    ("Parallele Arbeit blockiert",
     "2 Tickets, 2 Entwickler, beide ändern Product"),
    ("Fehler bleiben unbemerkt",
     "Zweite Klasse vergessen – es kompiliert"),
    ("Jede Änderung kostet doppelt",
     "2 Klassen verstehen, ändern und prüfen"),
    ("Zusammenhänge im Kopf behalten",
     "Wer sie vergisst, baut Fehler ein"),
]




def slide_why(prs):
    """Why changing two classes for every ticket is a problem: the EUR ticket changes
    ShoppingList and Product, the semicolon ticket Product and Quantity."""
    s = new_slide(prs, "Warum ist hohe Kopplung ein Problem?")
    I = Inches

    msg_h = I(1.0)
    my = BOTTOM - msg_h
    content_bottom = my - GAP

    # Left: ShoppingList, Product and Quantity one below the other; each ticket
    # sits between the two classes it changes, Product is changed by both
    cx, cw, ch = M + I(2.6) + I(0.35), I(2.6), I(1.1)
    cy0 = TOP + I(0.1)
    cgap = (content_bottom - cy0 - I(0.1) - 3 * ch) // 2
    class_ys = [cy0 + i * (ch + cgap) for i in range(3)]
    for y, name in zip(class_ys, ("ShoppingList", "Product", "Quantity")):
        class_box(s, cx, y, cw, ch, name, red=True)
    tw, th = I(2.6), I(1.2)
    # (ticket, index of the upper of its two classes)
    for task, k in ((BACKLOG_TASKS[1], 0), (NEXT_TASKS[1], 1)):
        kind, title, _ = task
        ty = (class_ys[k] + class_ys[k + 1] + ch - th) // 2
        add_panel(s, M, ty, tw, th, CARD)
        add_rich(s, M + I(0.2), ty, tw - I(0.35), th, [
            [(kind.upper(), DIAGRAM, MUTED, BODY_FONT, True)],
            [(title, DIAGRAM, INK, BODY_FONT, True)],
        ], space_after=2).text_frame.vertical_anchor = MSO_ANCHOR.MIDDLE
        # into the lower part of the upper class and the upper part of the lower one
        for y, f in ((class_ys[k], 0.7), (class_ys[k + 1], 0.3)):
            c = arrow(s, M + tw, ty + th // 2, cx, y + int(ch * f))
            c.line.width = Pt(1.5)

    # Right: the consequences
    rx = cx + cw + I(0.3)
    rw = M + CW - rx
    num_w = I(0.4)
    step = (content_bottom - TOP) // len(PROBLEMS)
    for i, (heading, text) in enumerate(PROBLEMS):
        py = TOP + i * step
        add_text(s, rx, py, num_w, I(0.45), str(i + 1), size=BODY, color=ACCENT, bold=True)
        add_rich(s, rx + num_w, py, rw - num_w, step, [
            [(heading, BODY, INK, BODY_FONT, True)],
            [(text, BODY, MUTED, BODY_FONT, False)],
        ], space_after=2)

    # Bottom: the conclusion, shown on click
    panel = add_panel(s, M, my, CW, msg_h, CARD)
    tb = add_rich(s, M + PAD, my, CW - 2 * PAD, msg_h, [
        [("Hohe Kopplung", BODY, RED, BODY_FONT, True),
         (" macht die Entwicklung teuer, langsam und fehleranfällig.", BODY, INK, BODY_FONT,
          True)],
    ], space_after=0)
    tb.text_frame.vertical_anchor = MSO_ANCHOR.MIDDLE
    conclusion = s.shapes.add_group_shape([panel, tb])
    conclusion.name = "Conclusion"
    appear_on_click(s, conclusion)



def slide_modularization(prs):
    """Definition with a small diagram, Parnas' principle with the two rules that follow
    from it inside the same card, and the goal in a dark bar."""
    s = new_slide(prs, "Modularisierung")
    I = Inches

    # Definition: text on the left, Programm -> Modul Modul Modul on the right
    dh = I(1.4)
    add_panel(s, M, TOP, CW, dh, CARD)
    bw_prog, bw_mod, bh, mgap, agap = I(1.5), I(1.0), I(0.65), I(0.15), I(0.7)
    diag_w = bw_prog + agap + 3 * bw_mod + 2 * mgap
    dx = M + CW - PAD - diag_w
    by = TOP + (dh - bh) // 2

    def small_box(x, w, text):
        b = add_panel(s, x, by, w, bh, WHITE)
        b.adjustments[0] = 0.15
        b.line.color.rgb = ACCENT
        b.line.width = Pt(1.5)
        add_text(s, x, by, w, bh, text, size=DIAGRAM, color=INK, align=PP_ALIGN.CENTER,
                 anchor=MSO_ANCHOR.MIDDLE)

    small_box(dx, bw_prog, "Programm")
    c = arrow(s, dx + bw_prog + I(0.12), by + bh // 2, dx + bw_prog + agap - I(0.12),
              by + bh // 2)
    c.line.color.rgb = ACCENT
    for k in range(3):
        small_box(dx + bw_prog + agap + k * (bw_mod + mgap), bw_mod, "Modul")
    add_rich(s, M + PAD, TOP, dx - M - PAD - GAP, dh, [
        [("Modularisierung = Zerlegung eines Programms in Module",
          BODY, INK, HEAD_FONT, True)],
        [("Entscheidend ist, wo man schneidet.", BODY, MUTED, BODY_FONT, False)],
    ], space_after=4).text_frame.vertical_anchor = MSO_ANCHOR.MIDDLE

    # Goal: dark bar at the bottom
    gh = I(0.55)
    gy = BOTTOM - gh
    add_panel(s, M, gy, CW, gh, ACCENT)
    goal = add_rich(s, M + PAD, gy, CW - 2 * PAD, gh, [[
        ("Ziel:  ", BODY, HL_DESC, BODY_FONT, False),
        ("Eine Änderung betrifft genau ein Modul.", BODY, WHITE, BODY_FONT, True),
    ]], space_after=0)
    goal.text_frame.vertical_anchor = MSO_ANCHOR.MIDDLE
    goal.text_frame.paragraphs[0].alignment = PP_ALIGN.CENTER

    # Principle (Parnas) in one card with the two rules that follow from it:
    # the rules sit inside the card as white boxes under the label "FOLGERUNGEN"
    py = TOP + dh + GAP
    ph = gy - I(0.2) - py
    add_panel(s, M, py, CW, ph, CARD)
    head_h = I(1.2)
    quote = add_rich(s, M + PAD, py + I(0.05), CW - 2 * PAD, head_h, [
        [("PRINZIP", DIAGRAM, ACCENT, BODY_FONT, True)],
        [("Jedes Modul verbirgt eine Entwurfsentscheidung, die sich ändern kann.",
          BODY, INK, HEAD_FONT, True)],
        [("D. L. Parnas, 1972", DIAGRAM, MUTED, BODY_FONT, False)],
    ], space_after=4).text_frame
    quote.vertical_anchor = MSO_ANCHOR.MIDDLE
    quote.paragraphs[2].alignment = PP_ALIGN.RIGHT  # source flush right under the quote
    label_y = py + head_h + I(0.05)
    add_text(s, M + PAD, label_y, CW - 2 * PAD, I(0.35), "FOLGERUNGEN", size=DIAGRAM,
             color=ACCENT, bold=True, anchor=MSO_ANCHOR.MIDDLE)
    rules = [
        ("hohe Kohäsion", "Was sich aus demselben Grund ändert, liegt in einem Modul."),
        ("lose Kopplung", "Module sind nur über schmale Schnittstellen verbunden."),
    ]
    ry = label_y + I(0.4)
    rh = py + ph - PAD - ry
    rw = (CW - 2 * PAD - GAP) // 2
    for i, (term, text) in enumerate(rules):
        rx = M + PAD + i * (rw + GAP)
        box = add_panel(s, rx, ry, rw, rh, WHITE)
        box.adjustments[0] = 0.08
        box.line.color.rgb = CARD_LINE
        box.line.width = CARD_BORDER
        add_rich(s, rx + PAD, ry, rw - 2 * PAD, rh, [
            [(term, BODY, ACCENT, BODY_FONT, True)],
            [(text, BODY, INK, BODY_FONT, False)],
        ], space_after=4).text_frame.vertical_anchor = MSO_ANCHOR.MIDDLE


# Slide 13: the refactoring task for Claude
REFACTOR_PROMPT = ["Ändere den Code nach dem Prinzip der Modularisierung.",
                   "Es soll folgende Klassen geben:"]
REFACTOR_CLASSES = [  # (class, responsibility)
    ("ShoppingListParser", "liest die Einkaufsliste"),
    ("ShoppingListReport", "gibt die Rechnung aus"),
    ("ShoppingList", "Daten der Einkaufsliste"),
    ("Product", "Daten einer Ware"),
]
REFACTOR_UTILS = ("Die Funktion ", "trim", " kommt in eine eigene Datei ", "utils")


def slide_refactor_task(prs):
    """The prompt for the refactoring, in the prompt card of slide 3."""
    s = new_slide(prs, "Aufgabe für Claude: Modularisierung")
    add_panel(s, M, TOP, CW, BOTTOM - TOP, CARD)
    # not one prompt: the gist of several prompts
    y = panel_header(s, M, TOP, CW, "KURZFASSUNG MEHRERER PROMPTS", MUTED,
                     label_size=DIAGRAM, name_size=DIAGRAM)
    rows = [[(line, BODY, INK, BODY_FONT, False)] for line in REFACTOR_PROMPT]
    for name, duty in REFACTOR_CLASSES:
        rows.append([("•  ", BODY, INK, BODY_FONT, False),
                     (name, BODY, INK, MONO_FONT, True),
                     (f" – {duty}", BODY, INK, BODY_FONT, False)])
    rows.append([(part, BODY, INK, MONO_FONT if i % 2 else BODY_FONT, bool(i % 2))
                 for i, part in enumerate(REFACTOR_UTILS)])
    add_rich(s, M + PAD, y, CW - 2 * PAD, BOTTOM - PAD - y, rows, space_after=14)


def new_architecture(s, top=TOP, compact=False, changed_on_click=(), staged=False):
    """Classes and calls of the new architecture, like slide 6: numbered in call order,
    * = called in a loop. compact: lower boxes, one-line labels and Product on the right,
    for a slide with a ticket above the diagram. Classes named in changed_on_click get a
    dark blue frame around them on the next click. staged (compact only): at first only
    the classes; on the first click calls 1-4, on the second calls 5-8."""
    assert compact or not staged
    I = Inches
    highlights = []
    first, second = [], []   # arrows and labels of calls 1-4 and 5-8

    def box(x, y, w, h, name, description):
        # narrow compact boxes break long class names after "ShoppingList"
        shown = name.replace("ShoppingListP", "ShoppingList​P").replace(
            "ShoppingListR", "ShoppingList​R") if compact else name
        class_box(s, x, y, w, h, shown, description)
        if name in changed_on_click:  # frame around the box, shown on click
            d = I(0.03)  # thick frame hugging the box, clear of the call labels
            frame = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, x - d, y - d,
                                       w + 2 * d, h + 2 * d)
            frame.adjustments[0] = (BOX_RADIUS + d) / min(w + 2 * d, h + 2 * d)
            frame.fill.background()
            frame.line.color.rgb = ACCENT
            frame.line.width = Pt(6)
            frame.shadow.inherit = False
            highlights.append(frame)

    def one_line(x, y, number, call, result=None, w=I(6.0), align=PP_ALIGN.LEFT):
        row = [(f"{number}  ", DIAGRAM, ACCENT, BODY_FONT, True), (call, DIAGRAM, INK, BODY_FONT, False)]
        if result:
            row.append((f"  → {result}", DIAGRAM, MUTED, BODY_FONT, False))
        label = add_rich(s, x, y, w, I(0.27), [row], space_after=0)
        label.text_frame.word_wrap = False
        label.text_frame.paragraphs[0].alignment = align
        return label

    main_h = I(0.85)
    box(M, top, CW, main_h, "main()", ["öffnet die Dateien und verbindet die Teile"])
    main_bottom = top + main_h

    # Middle row: parser -> ShoppingList <- report
    by = main_bottom + (I(0.6) if compact else I(0.8))
    bh = I(1.8) if compact else I(2.0)
    parser_x = M
    if compact:  # narrow boxes, long arrows with one-line labels
        side_w, box_w = I(1.9), I(1.86)
        list_x, report_x = I(4.59), I(10.42)
    else:
        side_w, box_w = I(2.62), I(2.45)  # side boxes just fit the 18-letter class names
        report_x = M + CW - side_w
        list_x = parser_x + side_w + (CW - 2 * side_w - box_w) // 2
    box(parser_x, by, side_w, bh, "ShoppingListParser",
        ["liest die Einkaufsliste"])
    box(list_x, by, box_w, bh, "ShoppingList", ["Daten der Einkaufsliste"])
    box(report_x, by, side_w, bh, "ShoppingListReport", ["gibt die Rechnung aus"])

    # Bottom row: Utils under the parser; Product under ShoppingList, or on the right
    cy = by + bh + (I(0.5) if compact else I(0.95))
    ch = I(0.9) if compact else I(0.95)
    box(M, cy, I(2.0) if compact else I(2.4), ch, "Utils", ["Hilfsfunktionen"])
    if compact:  # Product under the report, which asks it for the name
        product_x, product_y = M + CW - I(2.95), cy + I(0.1)
    else:
        product_x, product_y = list_x, cy - I(0.11)
    box(product_x, product_y, I(2.45), ch, "Product", ["Daten einer Ware"])

    # main -> parser and main -> report
    ax = parser_x + side_w // 2
    first.append(arrow(s, ax, main_bottom, ax, by))
    rx = report_x + side_w // 2
    second.append(arrow(s, rx, main_bottom, rx, by))
    if compact:
        label_y = main_bottom + (by - main_bottom - I(0.27)) // 2
        first.append(one_line(ax + I(0.12), label_y, "1", "read()", "ShoppingList"))
    else:
        label_y = main_bottom + I(0.15)
        one_line(ax + I(0.15), main_bottom + I(0.1), "1", "read(istream)", "ShoppingList")
    write = add_rich(s, rx - I(4.15), label_y, I(4.0), I(0.27), [
        [("5  ", DIAGRAM, ACCENT, BODY_FONT, True), ("write(", DIAGRAM, INK, BODY_FONT, False),
         ("ShoppingList", DIAGRAM, MUTED, BODY_FONT, False),
         (")" if compact else ", ostream)", DIAGRAM, INK, BODY_FONT, False)],
    ], space_after=0)
    second.append(write)
    write.text_frame.word_wrap = False
    write.text_frame.paragraphs[0].alignment = PP_ALIGN.RIGHT  # ends left of the arrow

    # Parser -> ShoppingList (left to right), report -> ShoppingList (right to left)
    def calls(x_from, x_to, items):
        left = min(x_from, x_to)
        for dy, number, call, result in items:
            y = by + dy
            arrow(s, x_from, y, x_to, y)
            label_h = I(0.58) if result else I(0.3)  # the label sits right above its arrow
            call_label(s, left + I(0.12), y - label_h, abs(x_to - x_from) - I(0.12),
                       number, call, result, h=label_h)

    if compact:  # one-line labels; 6 ends at the report, 8 starts under 6
        y4, y6, y7 = by + I(0.57), by + I(0.57), by + bh - I(0.37)
        first.append(arrow(s, parser_x + side_w, y4, list_x, y4))
        first.append(one_line(parser_x + side_w + I(0.1), y4 - I(0.34), "4*", "add(Product)"))
        lx = report_x - I(3.5)  # "6  products()  → vector<Product>" is about 3.4 in wide
        for y, number, call, result in ((y6, "6", "products()", "vector<Product>"),
                                        (y7, "8", "total()", "double")):
            second.append(arrow(s, report_x, y, list_x + box_w, y))
            second.append(one_line(lx, y - I(0.34), number, call, result, w=I(3.5)))
    else:
        calls(parser_x + side_w, list_x, [(I(0.62), "4*", "add(Product)", None)])
        calls(report_x, list_x + box_w, [(I(0.62), "6", "products()", "vector<Product>"),
                                         (bh - I(0.38), "7", "total()", "double")])

    # Parser -> utils, straight down
    hx = M + I(0.45)
    first.append(arrow(s, hx, by + bh, hx, cy))
    trim_y = by + bh + (cy - by - bh - I(0.3)) // 2
    first.append(call_label(s, hx + I(0.15), trim_y, I(1.9), "2*", "trim(string)", h=I(0.3)))

    if compact:
        # Parser -> Product: out of the side, down, then right along the bottom row
        px = I(3.02)
        py = product_y + ch // 2
        exit_y = by + I(1.28)
        first.append(line(s, parser_x + side_w, exit_y, px, exit_y))
        first.append(line(s, px, exit_y, px, py))
        first.append(arrow(s, px, py, product_x, py))
        first.append(one_line(px + I(0.12), py - I(0.33), "3*",
                              'create("Apples", 3.50, 1.5, "kg")', "Product"))
        # Report -> Product, straight down
        nx = report_x + side_w - I(0.1)
        second.append(arrow(s, nx, by + bh, nx, product_y))
        name_w = I(2.2)
        second.append(one_line(nx - I(0.12) - name_w,
                               by + bh + (product_y - by - bh - I(0.27)) // 2,
                               "7", "name()", "string", w=name_w, align=PP_ALIGN.RIGHT))
    else:
        # Parser -> Product: out of the side, down the gap, into Product
        exit_y = by + bh - I(0.3)
        enter_y = cy + I(0.3)
        px = list_x - I(0.35)
        line(s, parser_x + side_w, exit_y, px, exit_y)
        line(s, px, exit_y, px, enter_y)
        arrow(s, px, enter_y, list_x, enter_y)
        # create(name, unit price, quantity, unit), the parameters on their own lines
        add_rich(s, parser_x + side_w + I(0.12), by + bh + I(0.2), I(1.54), I(1.08), [
            [("3*  ", DIAGRAM, ACCENT, BODY_FONT, True), ("create(string,", DIAGRAM, INK, BODY_FONT, False)],
            [("double, double,", DIAGRAM, INK, BODY_FONT, False)],
            [("string)", DIAGRAM, INK, BODY_FONT, False)],
            [("     → Product", DIAGRAM, MUTED, BODY_FONT, False)],
        ], space_after=0).text_frame.word_wrap = False

    if len(highlights) > 1:  # all frames come with one click
        highlights = [s.shapes.add_group_shape(highlights)]
    stages = [s.shapes.add_group_shape(g) for g in (first, second)] if staged else []
    if stages or highlights:
        appear_on_click(s, *stages, *highlights)


def slide_new_classes(prs):
    # the diagram of the ticket slides, without a ticket, and a one-line message below
    s = new_slide(prs, "Neue Architektur: Klassen und Aufrufe")
    new_architecture(s, top=TOP, compact=True, staged=True)
    bh = STRATEGY_SHORT_H
    add_panel(s, M, BOTTOM - bh, CW, bh, CARD)
    tb = add_rich(s, M + PAD, BOTTOM - bh, CW - 2 * PAD, bh, [[
        ("Die Tests zeigen:", BODY, RED, BODY_FONT, True),
        (" Das neue Programm verhält sich wie das alte.", BODY, INK, BODY_FONT, True),
    ]], space_after=0)
    tb.text_frame.vertical_anchor = MSO_ANCHOR.MIDDLE


def ticket_card(s, x, y, w, h, kind, title):
    """Task in the "affected by a change" colours, like the classes it changes."""
    card = add_panel(s, x, y, w, h, RED_BG)
    card.line.color.rgb = RED
    card.line.width = HL_BORDER
    add_rich(s, x + PAD, y, w - 2 * PAD, h, [
        [(kind.upper(), DIAGRAM, HL_DESC, BODY_FONT, True)],
        [(title, DIAGRAM, HL_TEXT, BODY_FONT, True)],
    ], space_after=2).text_frame.vertical_anchor = MSO_ANCHOR.MIDDLE


def change_slide(prs, ticket, changed, card_w=Inches(4.1)):
    """Task against the new architecture: on click a frame marks the classes that
    change. ticket: (kind, title, example) of slide 6; card_w fits the title on one line."""
    s = new_slide(prs, "Was ändert sich jetzt?")
    kind, title, _ = ticket
    cw, ch = card_w, Inches(0.8)
    ticket_card(s, (Inches(13.333) - cw) // 2, Inches(1.2), cw, ch, kind, title)
    new_architecture(s, top=Inches(2.15), compact=True, changed_on_click=changed)


def slide_change_separator(prs):
    change_slide(prs, NEXT_TASKS[1], {"ShoppingListParser"}, card_w=Inches(5.6))  # CSV-Eingabe (de-DE)


def slide_change_eur(prs):
    change_slide(prs, BACKLOG_TASKS[1], {"ShoppingListReport"})  # EUR neben den Preisen


def slide_change_whitespace(prs):
    # Bug "Zeile nur mit Tab wird nicht ignoriert": only trim in Utils has to treat the
    # tab as whitespace
    change_slide(prs, NEXT_TASKS[2], {"Utils"}, card_w=Inches(5.2))


# Last slide: (heading, explanation) per takeaway
TAKEAWAYS = [
    ("Mit KI entsteht schnell viel funktionierender Code",
     "Ob er sich später leicht ändern lässt, darauf achtet die KI nicht von selbst."),
    ("Kriterien der Modularisierung",
     ["– Was sich gemeinsam ändert, liegt in einem Modul (hohe Kohäsion).",
      "– Module sind nur über schmale Schnittstellen verbunden (lose Kopplung)."]),
    ("Wozu brauchen wir Modularisierung?",
     "Ziel: Eine Änderung betrifft genau ein Modul – so bleibt die Weiterentwicklung "
     "günstig und schnell."),
]


def slide_blank(prs):
    """Empty white slide."""
    s = prs.slides.add_slide(prs.slide_layouts[6])  # blank
    s.background.fill.solid()
    s.background.fill.fore_color.rgb = WHITE


def slide_summary(prs):
    """Last slide, like the last slide of ThirdParties: one card with three takeaways,
    each a heading with its explanation below; the takeaways appear one per click,
    the card with the first one."""
    s = new_slide(prs, "Kernaussagen")
    I = Inches
    ch = BOTTOM - TOP
    panel = add_panel(s, M, TOP, CW, ch, CARD)
    tx, tw = M + 2 * PAD, CW - 4 * PAD
    # Block height from its text (about 90 characters per body line); equal gaps
    # above, between and below the blocks
    head_h, line_h = I(0.45), I(0.42)  # body right below its heading
    # a body is a text or a list of lines
    lines = [[text] if isinstance(text, str) else text for _, text in TAKEAWAYS]
    heights = [head_h + sum(math.ceil(len(line) / 90) for line in body) * line_h
               for body in lines]
    gap = (ch - sum(heights)) // (len(TAKEAWAYS) + 1)
    takeaways = []
    by = TOP + gap
    for i, ((head, _), text, bh) in enumerate(zip(TAKEAWAYS, lines, heights)):
        title = add_text(s, tx, by, tw, head_h, head, size=BODY, color=INK,
                         font=HEAD_FONT, bold=True)
        body = add_rich(s, tx, by + head_h, tw, bh - head_h,
                        [[(line, BODY, MUTED, BODY_FONT, False)] for line in text],
                        space_after=0)
        by += bh + gap
        group = [panel, title, body] if i == 0 else [title, body]
        takeaway = s.shapes.add_group_shape(group)
        takeaway.name = f"Takeaway {i + 1}"
        takeaways.append(takeaway)
    appear_on_click(s, *takeaways)


SLIDES = [slide_title, slide_goal, slide_task, slide_integration, slide_result,
          slide_backlog, slide_classes, slide_reasons, slide_cohesion, slide_coupling, slide_coupling_eur, slide_why, slide_modularization,
          slide_classes_und, slide_refactor_task,
          slide_new_classes, slide_change_separator, slide_change_eur,
          slide_change_whitespace, slide_summary, slide_blank,
          slide_tests]  # backup


if __name__ == "__main__":
    run(Path(__file__).resolve(), SLIDES, __doc__)
