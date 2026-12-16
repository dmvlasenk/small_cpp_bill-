"""Build ppt/projects/ThirdParties/ThirdParties.pptx: trial lecture (15 min, English)
"Managing Third-Party Dependencies in Long-Lived Software".

Learning objective: you can classify a dependency risk and decide whether isolating
the library helps.

Usage:
  python ppt/projects/ThirdParties/build.py --slide 3   # rebuild only slide 3, keep the others as they are
  python ppt/projects/ThirdParties/build.py --insert 4  # add new slide 4, keep the others as they are
  python ppt/projects/ThirdParties/build.py --all       # rebuild the whole deck (overwrites manual edits)
The current deck is copied to ppt/projects/ThirdParties/backup/ before every write.
Requires: python-pptx (pip install python-pptx)
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))  # shared modules

from deck_cli import run  # noqa: E402
from deck_style import *  # noqa: E402,F403
from pptx.enum.dml import MSO_LINE  # noqa: E402
from pptx.oxml.ns import qn  # noqa: E402

# Palette, cards and highlight colours come from deck_style (shared with the other decks).

# Font sizes as in the modularization deck: BODY (24) for slide text and headings,
# DIAGRAM for text in diagrams, labels and secondary notes.
DIAGRAM = 18

TALK = "Managing Third-Party Dependencies in Long-Lived Software"
OBJECTIVE = ("You can classify a dependency risk and decide whether "
             "isolating the library helps.")


def slide_title(prs):
    """Title slide: no slide title line, large heading with a short accent rule below."""
    s = prs.slides.add_slide(prs.slide_layouts[6])  # blank
    s.background.fill.solid()
    s.background.fill.fore_color.rgb = WHITE
    I = Inches
    x, w = M + I(0.52), CW - I(0.6)
    add_text(s, x, I(1.8), w, I(2.1), TALK,
             size=48, color=INK, font=HEAD_FONT, bold=True, anchor=MSO_ANCHOR.BOTTOM)
    rule = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, x, I(4.12), I(1.6), I(0.07))
    rule.fill.solid()
    rule.fill.fore_color.rgb = ACCENT
    rule.line.fill.background()
    rule.shadow.inherit = False
    add_text(s, x, I(4.4), w, I(0.6),
             "Choose, watch, isolate",
             size=BODY, color=MUTED)
    add_text(s, x, I(4.95), w, I(0.4),
             "Dr. Dmitry Vlasenko",
             size=SMALL, color=MUTED)


GOAL = ("To become familiar with the approaches to handling the long-term risks "
        "of using third-party libraries.")
QUESTIONS = [
    "Why are third-party libraries a risk?",
    "What can we do about the risk?",
    "How do we isolate a library?",
]


def slide_goal(prs):
    """Goal of the talk as a large statement, the three questions in one card below it,
    styled like the takeaways on the last slide (same layout as in modularization)."""
    s = new_slide(prs, "Today's goal")
    I = Inches
    goal_h = I(1.15)  # two lines
    add_text(s, M, TOP, CW, goal_h, GOAL, size=28, color=INK, font=HEAD_FONT, bold=True,
             anchor=MSO_ANCHOR.MIDDLE)
    cy = TOP + goal_h + GAP
    ch = BOTTOM - cy
    add_panel(s, M, cy, CW, ch, CARD)
    tx, tw = M + 2 * PAD, CW - 4 * PAD
    head_h, item_h = I(0.6), I(0.5)
    gap = (ch - head_h - len(QUESTIONS) * item_h) // (len(QUESTIONS) + 2)
    y = cy + gap
    add_text(s, tx, y, tw, head_h, "What we will look at", size=BODY, color=INK, font=HEAD_FONT,
             bold=True, anchor=MSO_ANCHOR.MIDDLE)
    y += head_h + gap
    for i, question in enumerate(QUESTIONS):
        add_rich(s, tx, y, tw, item_h, [
            [(f"{i + 1}   ", BODY, MUTED, BODY_FONT, True),
             (question, BODY, INK, BODY_FONT, False)],
        ], space_after=0).text_frame.vertical_anchor = MSO_ANCHOR.MIDDLE
        y += item_h + gap


# Application groups, left to right
GROUPS = [("Desktop App 1", "Desktop App 2", "Desktop App 3"),
          ("Online App 1", "Online App 2")]
# Left to right: desktop, core, online
FRAMEWORKS = ["Desktop framework", "Core framework", "Online framework"]
# Third-party libraries in the order they appear, one list per click:
# Desktop App 1, Desktop App 2, core and desktop framework, online part
LIBRARY_STEPS = [
    ["UI Forms", "3D toolkit"],
    ["Charts", "Image I/O"],
    ["JSON", "XML", "Logging", "Crypto", "Database", "Reporting"],
    ["Web server", "Cloud", "Compression", "…"],
]
CHIP_W, CHIP_H, CHIP_GAP = Inches(1.22), Inches(0.42), Inches(0.1)


def chip(s, x, y, w, h, text):
    """Small card: one third-party library, styled like applications and frameworks."""
    box = add_panel(s, x, y, w, h, CARD)
    tf = box.text_frame
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf.word_wrap = False
    no_margins(tf)
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    add_run(p, text, DIAGRAM, INK)
    return box


def layer_box(s, x, y, w, h, name, libs):
    """Light box of an application or a framework: the name, and its third-party
    libraries as a grid of chips below it, rows centred; without libraries the name
    sits in the middle."""
    I = Inches
    add_panel(s, x, y, w, h, CARD)
    if not libs:
        add_text(s, x, y, w, h, name, size=DIAGRAM, color=INK, bold=True,
                 align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
        return
    add_text(s, x, y + I(0.12), w, I(0.4), name, size=DIAGRAM, color=INK, bold=True,
             align=PP_ALIGN.CENTER)
    cols = max(1, min(len(libs), (w - 2 * I(0.1) + CHIP_GAP) // (CHIP_W + CHIP_GAP)))
    gy = y + I(0.6)
    for i, lib in enumerate(libs):
        r, c = divmod(i, cols)
        in_row = min(cols, len(libs) - r * cols)
        gx = x + (w - in_row * CHIP_W - (in_row - 1) * CHIP_GAP) // 2
        chip(s, gx + c * (CHIP_W + CHIP_GAP), gy + r * (CHIP_H + CHIP_GAP),
             CHIP_W, CHIP_H, lib)


def slide_product(prs):
    """Minutes 0-3: structure of a long-lived enterprise product, built up click by click:
    Desktop App 1, Desktop App 2, core and desktop framework, the online part, the motto,
    'we depend on them'.
    Each step brings its third-party libraries."""
    s = new_slide(prs, "A long-lived enterprise product")
    I = Inches
    msg_h = I(1.2)
    label_w = I(1.9)
    x0 = M + label_w
    dw = M + CW - x0
    group_h, fw_h = I(1.3), I(0.9)
    app_y = TOP
    fw_y = app_y + group_h + I(0.45)
    lib_y = fw_y + fw_h + I(0.45)
    lib_h = BOTTOM - msg_h - I(0.25) - lib_y

    # Layer labels: applications and third-party come with the first click (together
    # with the empty library layer), frameworks with the first framework
    LAYERS = ((app_y, group_h, "APPLICATIONS", None),
              (fw_y, fw_h, "FRAMEWORKS", None),
              (lib_y, lib_h, "THIRD-PARTY", "libraries, services"))

    def layer_label(k):
        y, h, label, sub = LAYERS[k]
        rows = [[(label, DIAGRAM, MUTED, BODY_FONT, True)]]
        if sub:
            rows.append([(sub, DIAGRAM, MUTED, BODY_FONT, False)])
        box = add_rich(s, M, y, label_w - I(0.2), h, rows, space_after=2)
        box.text_frame.vertical_anchor = MSO_ANCHOR.MIDDLE

    def dashed_frame(x, y, w, h, color=MUTED, width=Pt(1.25)):
        """Dashed outline around a group of boxes."""
        f = add_panel(s, x, y, w, h, WHITE)
        f.line.color.rgb = color
        f.line.width = width
        f.line.dash_style = MSO_LINE.DASH
        return f

    def library_layer():
        dashed_frame(x0, lib_y, dw, lib_h)

    # Geometry: two application groups, three frameworks; a lane on the outer side of
    # the frameworks lets the arrow of each group pass down to the libraries
    # All applications have the same width; a group is as wide as its applications
    group_gap = I(0.4)
    gpad, in_gap = I(0.12), I(0.12)
    n_apps = sum(len(g) for g in GROUPS)
    aw = (dw - group_gap - len(GROUPS) * 2 * gpad
          - (n_apps - len(GROUPS)) * in_gap) // n_apps
    gws = [2 * gpad + len(g) * aw + (len(g) - 1) * in_gap for g in GROUPS]
    group_x = [x0, x0 + gws[0] + group_gap]
    group_bottom = app_y + group_h
    lane, f_gap = I(0.6), I(0.3)
    side_w = I(2.6)
    fw_x = [x0 + lane, x0 + lane + side_w + f_gap, M + CW - lane - side_w]
    fw_w = [side_w, dw - 2 * lane - 2 * side_w - 2 * f_gap, side_w]

    libraries = [lib for step in LIBRARY_STEPS for lib in step]
    per_row = (len(libraries) + 1) // 2
    cgap, cpad = I(0.08), I(0.2)   # tight, so the longest name fits at DIAGRAM size
    lw = (dw - 2 * cpad - (per_row - 1) * cgap) // per_row
    row_gap = (lib_h - 2 * CHIP_H) // 3

    def libs(step):
        first = sum(len(st) for st in LIBRARY_STEPS[:step])
        for i, lib in enumerate(LIBRARY_STEPS[step], first):
            cx = x0 + cpad + (i % per_row) * (lw + cgap)
            cy = lib_y + row_gap + (i // per_row) * (CHIP_H + row_gap)
            chip(s, cx, cy, lw, CHIP_H, lib)

    def frame(g):
        dashed_frame(group_x[g], app_y, gws[g], group_h)

    def app(g, k):
        layer_box(s, group_x[g] + gpad + k * (aw + in_gap), app_y + gpad, aw,
                  group_h - 2 * gpad, GROUPS[g][k], [])

    def group_to_framework(g, f):
        """Arrow where the group and the framework overlap."""
        left = max(group_x[g], fw_x[f])
        right = min(group_x[g] + gws[g], fw_x[f] + fw_w[f])
        arrow(s, (left + right) // 2, group_bottom, (left + right) // 2, fw_y)

    def group_to_libraries(g):
        """Arrow in the outer lane: left of the frameworks for the left group,
        right of them for the right group."""
        x = x0 + lane // 2 if g == 0 else M + CW - lane // 2
        arrow(s, x, group_bottom, x, lib_y)

    def framework(f):
        layer_box(s, fw_x[f], fw_y, fw_w[f], fw_h, FRAMEWORKS[f], [])
        x = fw_x[f] + fw_w[f] // 2
        arrow(s, x, fw_y + fw_h, x, lib_y)

    def step(name, *draws):
        """Draw the parts of one click and group them."""
        n = len(s.shapes)
        for draw in draws:
            draw()
        g = s.shapes.add_group_shape(list(s.shapes)[n:])
        g.name = name
        return g

    clicks = [
        step("Desktop App 1", lambda: layer_label(0), lambda: layer_label(2),
             library_layer, lambda: frame(0), lambda: app(0, 0),
             lambda: group_to_libraries(0), lambda: libs(0)),
        step("Desktop App 2", lambda: app(0, 1), lambda: libs(1)),
        step("Core and desktop framework", lambda: layer_label(1), lambda: app(0, 2),
             lambda: framework(0), lambda: framework(1),
             lambda: group_to_framework(0, 0), lambda: group_to_framework(0, 1),
             lambda: libs(2)),
        step("Online", lambda: frame(1), lambda: app(1, 0), lambda: app(1, 1),
             lambda: framework(2), lambda: group_to_framework(1, 1),
             lambda: group_to_framework(1, 2), lambda: group_to_libraries(1),
             lambda: libs(3)),
    ]

    # Motto in two lines, the second one on its own click
    my = BOTTOM - msg_h
    tx, tw = M + PAD, CW - 2 * PAD
    line_h = I(0.45)
    panel = add_panel(s, M, my, CW, msg_h, CARD)
    first = add_text(s, tx, my + I(0.15), tw, line_h,
                     "Millions of lines we wrote, built on dozens of libraries we didn't.",
                     size=BODY, color=INK, bold=True, anchor=MSO_ANCHOR.MIDDLE)
    motto = s.shapes.add_group_shape([panel, first])
    motto.name = "Motto"
    depend = add_text(s, tx, my + msg_h - I(0.15) - line_h, tw, line_h,
                      "We don't own them, but we depend on them.",
                      size=BODY, color=ACCENT, bold=True, anchor=MSO_ANCHOR.MIDDLE)
    # With the conclusion the third-party layer is outlined in ACCENT: an outline
    # without fill over the grey one, fading in together with the second line
    outline = dashed_frame(x0, lib_y, dw, lib_h, color=ACCENT, width=Pt(2.25))
    outline.fill.background()
    depend = s.shapes.add_group_shape([outline, depend])
    depend.name = "Depend"
    appear_on_click(s, *clicks, motto, depend)


# (library, what happened, question it raises)
CASES = [
    ("3D VISUALIZATION", "Support", "Who keeps the library alive?"),
    ("RAPIDJSON", "Update", "Can we update in time?"),
    ("DATABASE", "License", "May we still use it?"),
]


def slide_cases(prs):
    """Backup: three cases from our product, then the learning objective."""
    s = new_slide(prs, "Thirty years, many libraries")
    I = Inches
    obj_h = I(1.45)
    card_h = BOTTOM - TOP - GAP - obj_h
    cw = (CW - 2 * GAP) // 3
    for i, (library, event, question) in enumerate(CASES):
        cx = M + i * (cw + GAP)
        add_panel(s, cx, TOP, cw, card_h, CARD)
        add_text(s, cx + PAD, TOP + PAD, cw - 2 * PAD, I(0.4), library,
                 size=LABEL, color=MUTED, bold=True)
        add_text(s, cx + PAD, TOP + PAD + I(0.6), cw - 2 * PAD, I(0.8), event,
                 size=40, color=ACCENT, font=HEAD_FONT, bold=True)
        add_text(s, cx + PAD, TOP + card_h - PAD - I(1.0), cw - 2 * PAD, I(1.0), question,
                 size=BODY, color=INK, anchor=MSO_ANCHOR.BOTTOM)

    oy = BOTTOM - obj_h
    add_panel(s, M, oy, CW, obj_h, CARD)
    box = add_rich(s, M + PAD, oy, CW - 2 * PAD, obj_h, [
        [("LEARNING OBJECTIVE", LABEL, MUTED, BODY_FONT, True)],
        [(OBJECTIVE, BODY, INK, BODY_FONT, True)],
    ], space_after=6)
    box.text_frame.vertical_anchor = MSO_ANCHOR.MIDDLE


# (risk, what it means for you, known examples)
RISKS = [
    ("License change", "New terms you cannot accept", "Terraform, MongoDB"),
    ("End of support", "No fixes, no new platforms", "Python 2"),
    ("Vulnerability", "You have to update now", "Nginx2root, PHP2Shell"),
    ("Breaking change", "The update breaks your code", "AngularJS → Angular 2"),
]


RISK_CONCLUSION = "Managing the dependency risk is a complex process."


def slide_risks(prs):
    """Minutes 3-5: four kinds of risk with known examples on the left; one number from
    research on the right (first click) and the conclusion below (second click)."""
    s = new_slide(prs, "Dependencies are a permanent risk")
    I = Inches
    th = I(0.8)                      # conclusion bar
    bottom = BOTTOM - th - GAP       # risks and research end here
    gw = I(8.5)
    rw, rh = (gw - GAP) // 2, (bottom - TOP - GAP) // 2
    for i, (risk, meaning, examples) in enumerate(RISKS):
        rx = M + (i % 2) * (rw + GAP)
        ry = TOP + (i // 2) * (rh + GAP)
        add_panel(s, rx, ry, rw, rh, CARD)
        tx, tw = rx + PAD, rw - 2 * PAD
        add_text(s, tx, ry + I(0.2), tw, I(0.5), risk,
                 size=BODY, color=INK, font=HEAD_FONT, bold=True)
        add_text(s, tx, ry + I(0.7), tw, I(0.8), meaning, size=BODY, color=INK)
        add_text(s, tx, ry + rh - I(0.2) - I(0.4), tw, I(0.4), examples,
                 size=DIAGRAM, color=MUTED, anchor=MSO_ANCHOR.BOTTOM)

    nx = M + gw + GAP
    nw = M + CW - nx
    nh = bottom - TOP
    research = [
        add_panel(s, nx, TOP, nw, nh, CARD),
        add_text(s, nx + PAD, TOP + PAD, nw - 2 * PAD, I(0.4), "RESEARCH",
                 size=DIAGRAM, color=MUTED, bold=True),
        add_text(s, nx + PAD, TOP + I(0.6), nw - 2 * PAD, I(1.2), "81.5 %",
                 size=66, color=ACCENT, font=HEAD_FONT, bold=True),
        add_text(s, nx + PAD, TOP + I(1.8), nw - 2 * PAD, I(1.2),
                 "of the studied projects keep outdated dependencies",
                 size=BODY, color=INK, bold=True),
        add_text(s, nx + PAD, TOP + nh - PAD - I(0.6), nw - 2 * PAD, I(0.6),
                 "Kula et al., Empirical Software Engineering, 2018 (open-source projects)",
                 size=DIAGRAM, color=MUTED, anchor=MSO_ANCHOR.BOTTOM),
    ]
    research = s.shapes.add_group_shape(research)
    research.name = "Research"

    # Conclusion: one line in ACCENT
    panel = add_panel(s, M, BOTTOM - th, CW, th, CARD)
    tx, tw = M + PAD, CW - 2 * PAD
    text = add_text(s, tx, BOTTOM - th, tw, th, RISK_CONCLUSION,
                    size=BODY, color=ACCENT, bold=True, anchor=MSO_ANCHOR.MIDDLE)
    conclusion = s.shapes.add_group_shape([panel, text])
    conclusion.name = "Conclusion"
    appear_on_click(s, research, conclusion)


CODE_LINE = Inches(0.33)    # height of one code line at 18 pt


def code_panel(s, x, y, w, h, label, lines, name=None, name_font=MONO_FONT, size=18):
    """Dark panel with a header line and monospace lines without line numbers."""
    add_panel(s, x, y, w, h, CODE_BG)
    cy = panel_header(s, x, y, w, label, CODE_DIM, name,
                      name_font=name_font)
    pad = Inches(0.2)
    box = add_rich(s, x + pad, cy, w - 2 * pad, y + h - cy,
                   [[(line, size, CODE_FG, MONO_FONT, False)] for line in lines],
                   space_after=2)
    box.text_frame.word_wrap = False


BEFORE = [
    "rapidjson::Value v(name.c_str(), doc.GetAllocator());",
    'doc.AddMember("name", v, doc.GetAllocator());',
    'doc.AddMember("tolerance", tol, doc.GetAllocator());',
]
AFTER = [
    'json.set("name", name);',
    'json.set("tolerance", tol);',
]
PORT = [
    "struct JsonWriter {  // port: owned by us",
    "    virtual ~JsonWriter() {}",
    "    virtual void set(const std::string& key,",
    "                     const std::string& value) = 0;",
    "    virtual void set(const std::string& key,",
    "                     double value) = 0;",
    "};",
]


def slide_isolate(prs):
    """Minutes 5-8: before / after code on top, our interface and the rule below."""
    s = new_slide(prs, "Isolate: design your own interface")
    I = Inches
    lw = I(7.9)
    rx = M + lw + GAP
    rw = M + CW - rx
    h1 = PAD + HEADER + len(BEFORE) * CODE_LINE + I(0.2)
    code_panel(s, M, TOP, lw, h1, "BEFORE", BEFORE, "library API everywhere",
               name_font=BODY_FONT)
    code_panel(s, rx, TOP, rw, h1, "AFTER", AFTER, "our API", name_font=BODY_FONT)

    y2 = TOP + h1 + GAP
    h2 = BOTTOM - y2
    code_panel(s, M, y2, lw, h2, "OUR INTERFACE", PORT, "json_writer.h")

    add_panel(s, rx, y2, rw, h2, CARD)
    add_rich(s, rx + PAD, y2 + PAD, rw - 2 * PAD, h2 - 2 * PAD, [
        [("Design the interface for your needs, not as a copy of the library.",
          BODY, INK, BODY_FONT, True)],
        [("RapidJsonWriter implements it (adapter) and is injected into the application.",
          SMALL, MUTED, BODY_FONT, False)],
    ], space_after=14)


# Risk matrix: rows = probability, columns = loss
COLUMNS = ["Low loss", "High loss"]
ROWS = [("Unlikely", ["Retain", "Transfer"]),
        ("Likely", ["Reduce", "Avoid"])]

EVENTS = [
    "Minor update of a JSON library",
    "License change of your database",
    "End of support of a 3D toolkit",
]


def slide_matrix(prs):
    """Minutes 8-13: risk matrix and three events; clicks show 'Isolate', then the rule."""
    s = new_slide(prs, "Where is your risk?")
    I = Inches
    msg_h = I(0.9)
    head_w, head_h = I(1.5), I(0.5)
    cell_w, cell_h, cell_gap = I(2.6), I(1.85), I(0.12)
    bottom = BOTTOM - msg_h - GAP
    cell_h = (bottom - TOP - head_h - cell_gap) // 2

    for c, col in enumerate(COLUMNS):
        cx = M + head_w + c * (cell_w + cell_gap)
        add_text(s, cx, TOP, cell_w, head_h, col, size=SMALL, color=MUTED, bold=True,
                 align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    cells = {}
    for r, (row, names) in enumerate(ROWS):
        ry = TOP + head_h + r * (cell_h + cell_gap)
        add_text(s, M, ry, head_w - I(0.15), cell_h, row, size=SMALL, color=MUTED,
                 bold=True, align=PP_ALIGN.RIGHT, anchor=MSO_ANCHOR.MIDDLE)
        for c, name in enumerate(names):
            cx = M + head_w + c * (cell_w + cell_gap)
            avoid = name == "Avoid"
            add_panel(s, cx, ry, cell_w, cell_h, RED_BG if avoid else CARD)
            add_text(s, cx, ry + I(0.3), cell_w, I(0.6), name, size=28,
                     color=HL_TEXT if avoid else INK, font=HEAD_FONT, bold=True,
                     align=PP_ALIGN.CENTER)
            cells[name] = (cx, ry)

    # Isolation keeps the probability, lowers the loss: Avoid -> Reduce
    (ax, ay), (bx, _) = cells["Avoid"], cells["Reduce"]
    y = ay + cell_h - I(0.45)
    iso = arrow(s, ax + cell_w // 2, y, bx + cell_w // 2, y)
    iso.line.color.rgb = ACCENT
    iso.line.width = Pt(4)
    iso_label = add_text(s, bx + cell_w // 2, y - I(0.5), ax - bx, I(0.45), "Isolate",
                         size=SMALL, color=ACCENT, bold=True, align=PP_ALIGN.CENTER)
    isolate = s.shapes.add_group_shape([iso, iso_label])
    isolate.name = "Isolate"

    ex = M + head_w + 2 * cell_w + cell_gap + I(0.5)
    ew = M + CW - ex
    eh = bottom - TOP
    add_panel(s, ex, TOP, ew, eh, CARD)
    ey = panel_header(s, ex, TOP, ew, "THREE EVENTS: WHERE DO THEY BELONG?", MUTED)
    step = (TOP + eh - PAD - ey) // len(EVENTS)
    for i, event in enumerate(EVENTS):
        yy = ey + i * step
        add_text(s, ex + PAD, yy, I(0.5), I(0.6), str(i + 1), size=28, color=ACCENT,
                 bold=True)
        add_text(s, ex + PAD + I(0.5), yy + I(0.05), ew - 2 * PAD - I(0.5), step, event,
                 size=BODY, color=INK)

    my = BOTTOM - msg_h
    panel = add_panel(s, M, my, CW, msg_h, CARD)
    tb = add_rich(s, M + PAD, my, CW - 2 * PAD, msg_h, [
        [("A wrapper does not make a problem less likely. ", BODY, INK, BODY_FONT, True),
         ("It makes it cheaper.", BODY, ACCENT, BODY_FONT, True)],
    ], space_after=0)
    tb.text_frame.vertical_anchor = MSO_ANCHOR.MIDDLE
    rule = s.shapes.add_group_shape([panel, tb])
    rule.name = "Rule"

    appear_on_click(s, isolate, rule)


TAKEAWAYS = [
    ("You depend on code you don't own",
     "Every library stays with the product for years: license, support, "
     "security and updates come with it."),
    ("Manage the dependency risk",
     "Watch, prevent, and make changes cheap."),
    ("Isolate what you may have to replace",
     "A swap gets cheaper, not free: you still have to maintain the adapter."),
]


def slide_summary(prs):
    """Last slide: one card with three takeaways, each a heading with its explanation
    below; the takeaways appear one per click, the card with the first one."""
    s = new_slide(prs, "Key takeaways")
    I = Inches
    ch = BOTTOM - TOP
    panel = add_panel(s, M, TOP, CW, ch, CARD)
    tx, tw = M + 2 * PAD, CW - 4 * PAD
    # Block height from its text (about 90 characters per body line); equal gaps
    # above, between and below the blocks
    head_h, line_h = I(0.6), I(0.42)
    heights = [head_h + math.ceil(len(text) / 90) * line_h for _, text in TAKEAWAYS]
    gap = (ch - sum(heights)) // (len(TAKEAWAYS) + 1)
    takeaways = []
    by = TOP + gap
    for i, ((head, text), bh) in enumerate(zip(TAKEAWAYS, heights)):
        title = add_text(s, tx, by, tw, head_h, head, size=BODY, color=INK,
                         font=HEAD_FONT, bold=True)
        body = add_text(s, tx, by + head_h, tw, bh - head_h, text, size=BODY,
                        color=MUTED)
        by += bh + gap
        group = [panel, title, body] if i == 0 else [title, body]
        takeaway = s.shapes.add_group_shape(group)
        takeaway.name = f"Takeaway {i + 1}"
        takeaways.append(takeaway)
    appear_on_click(s, *takeaways)


# slide_cases, slide_isolate and slide_matrix are not in the deck for now
# (what to do, its key points); one card per action; a key point is a text
# or (text, sub-points)
ACTIONS = [
    ("Know and watch", ["Dependency register",
                        "Automatic vulnerability and license checks"]),
    ("Prevent", [("Third-party evaluation process",
                  ["License check", "Estimation of maintenance costs", "Etc."])]),
    ("Make change cheap", ["Test automation", "CI/CD",
                           ("Architecture changes", ["Library isolation", "Etc."])]),
]
SUB_SIZE = 18   # sub-points of a key point


def bullet(para, indent=Inches(0.35), level=0):
    """Square ACCENT bullet with a hanging indent: wrapped lines start under the text.
    Level 1 puts the bullet where the text of level 0 starts."""
    pPr = para._p.get_or_add_pPr()
    pPr.set("marL", str(int(indent) * (level + 1)))
    pPr.set("indent", str(-int(indent)))
    for tag, attrs in (("a:buClr", None), ("a:buFont", {"typeface": "Arial"}),
                       ("a:buChar", {"char": "▪"})):
        el = pPr.makeelement(qn(tag), attrs or {})
        if tag == "a:buClr":
            clr = el.makeelement(qn("a:srgbClr"), {"val": str(ACCENT)})
            el.append(clr)
        pPr.append(el)


def slide_actions(prs):
    """What to do: one card with three actions, each a heading with its key points
    below; sub-points follow their key point on the same line. The actions appear one
    per click, the card with the first one."""
    s = new_slide(prs, "What can we do about the risk?")
    I = Inches
    ch = BOTTOM - TOP
    panel = add_panel(s, M, TOP, CW, ch, CARD)
    tx, tw = M + 2 * PAD, CW - 4 * PAD
    # Equal gaps above, between and below the actions; one line per key point
    head_h, line_h = I(0.6), I(0.45)
    heights = [head_h + len(items) * line_h for _, items in ACTIONS]
    gap = (ch - sum(heights)) // (len(ACTIONS) + 1)
    actions = []
    by = TOP + gap
    for i, ((head, items), bh) in enumerate(zip(ACTIONS, heights)):
        title = add_text(s, tx, by, tw, head_h, head, size=BODY, color=INK,
                         font=HEAD_FONT, bold=True)
        rows = []
        for item in items:
            text, subs = item if isinstance(item, tuple) else (item, [])
            row = [(text, BODY, INK, BODY_FONT, False)]
            if subs:
                row.append((": " + ", ".join(sub[0].lower() + sub[1:] for sub in subs),
                            DIAGRAM, MUTED, BODY_FONT, False))
            rows.append(row)
        body = add_rich(s, tx, by + head_h, tw, bh - head_h, rows, space_after=4)
        for para in body.text_frame.paragraphs:
            bullet(para)
        by += bh + gap
        group = [panel, title, body] if i == 0 else [title, body]
        action = s.shapes.add_group_shape(group)
        action.name = head
        actions.append(action)
    appear_on_click(s, *actions)


def layer(s, x, y, w, h, text, red=False):
    """Layer box of the isolation diagram; red: has to change when the library changes."""
    box = add_panel(s, x, y, w, h, RED_BG if red else CARD)
    box.adjustments[0] = BOX_RADIUS / min(w, h)
    box.line.color.rgb = RED_BG if red else MUTED
    box.line.width = Pt(1.25)
    tf = box.text_frame
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    add_run(p, text, DIAGRAM, WHITE if red else INK, bold=red)
    return box


# Slide 6: a plain adapter, the framework still knows the adapter class
ADAPTER_PROS = [
    "Cheaper library swap: only the adapter is rewritten",
    "Our own API: the adapter is tailored to our needs",
]
ADAPTER_CONS = [
    "One more layer to write and maintain",
    "Works only if nobody bypasses the adapter",
    "Some libraries are too big to hide",
]
# Slide 7: the adapter behind our own interface
INVERSION_PROS = [
    "Minimal product changes on a library swap: easier to build and test",
]
INVERSION_CONS = [
    "An initialization mechanism is needed to plug in the adapter",
    "Harder to follow in the debugger; virtual calls, data conversions",
]

def bullet_list(s, x, y, w, h, head, items, head_size=BODY, size=BODY):
    """Heading in ACCENT (bold) over a bullet list, in one text box."""
    rows = [[(head, head_size, ACCENT, BODY_FONT, True)]]
    rows += [[(item, size, INK, BODY_FONT, False)] for item in items]
    box = add_rich(s, x, y, w, h, rows, space_after=6)
    for para in box.text_frame.paragraphs[1:]:
        bullet(para, Inches(0.25))
    box.name = head
    return box


def slide_wrap(prs):
    """What to do, part 3: isolate the library behind an adapter."""
    s = new_slide(prs, "Isolate the library: Adapter pattern")
    I = Inches
    # boxes, rows and key as on slide 7: the diagrams below their headings and the
    # key below them fill the height of the slide
    bh = I(0.62)
    ky = BOTTOM - I(0.45)
    top, last = TOP + I(0.65), ky - I(0.35) - bh
    row = [top + k * (last - top) // 3 for k in range(4)]
    dw, lane_gap = I(2.0), I(0.4)   # both diagrams equally wide
    head_w = dw + I(0.6)            # headings are wider than the boxes

    # Left: without isolation, applications and framework use the library directly
    lw, lx = dw, M + lane_gap
    lc = lx + lw // 2
    lane = lx - lane_gap
    mid = lx + lw + I(0.45)
    add_text(s, lc - head_w // 2, TOP, head_w, I(0.45), "Without isolation", size=BODY,
             color=INK, bold=True, align=PP_ALIGN.CENTER)
    layer(s, lx, row[0], lw, bh, "Applications", red=True)
    layer(s, lx, row[1], lw, bh, "Framework", red=True)
    layer(s, lx, row[2], lw, bh, "Library")
    arrow(s, lc, row[0] + bh, lc, row[1])
    arrow(s, lc, row[1] + bh, lc, row[2])
    line(s, lx, row[0] + bh // 2, lane, row[0] + bh // 2)
    line(s, lane, row[0] + bh // 2, lane, row[2] + bh // 2)
    arrow(s, lane, row[2] + bh // 2, lx, row[2] + bh // 2)

    # Bottom: the key, at the left as on slide 7
    key = add_panel(s, lane, ky, I(0.32), I(0.32), RED_BG)
    key.adjustments[0] = 0.25
    add_text(s, lane + I(0.45), ky - I(0.04), I(5), I(0.4),
             "has to change when the library changes", size=DIAGRAM, color=MUTED)

    divider = line(s, mid, TOP, mid, row[3] + bh)
    divider.line.color.rgb = MUTED
    divider.line.width = Pt(1)
    divider.line.dash_style = MSO_LINE.DASH

    # Right: with isolation, only the adapter knows the library
    rw, rx = dw, mid + I(0.45) + lane_gap
    rc = rx + rw // 2
    rlane = rx - lane_gap   # applications call the adapter directly, past the framework
    right = [
        add_text(s, rc - head_w // 2, TOP, head_w, I(0.45), "With isolation", size=BODY,
                 color=INK, bold=True, align=PP_ALIGN.CENTER),
        layer(s, rx, row[0], rw, bh, "Applications"),
        layer(s, rx, row[1], rw, bh, "Framework"),
        layer(s, rx, row[2], rw, bh, "Adapter", red=True),
        layer(s, rx, row[3], rw, bh, "Library"),
        arrow(s, rc, row[0] + bh, rc, row[1]),
        arrow(s, rc, row[1] + bh, rc, row[2]),
        arrow(s, rc, row[2] + bh, rc, row[3]),
        line(s, rx, row[0] + bh // 2, rlane, row[0] + bh // 2),
        line(s, rlane, row[0] + bh // 2, rlane, row[2] + bh // 2),
        arrow(s, rlane, row[2] + bh // 2, rx, row[2] + bh // 2),
    ]
    with_isolation = s.shapes.add_group_shape(right)
    with_isolation.name = "With isolation"

    # Advantages and disadvantages of the adapter
    px = rx + rw + I(0.5)   # where it starts on slide 7
    pw, ph = M + CW - px, (BOTTOM - TOP) * 42 // 100
    pros = bullet_list(s, px, TOP, pw, ph, "Advantages", ADAPTER_PROS)
    cons = bullet_list(s, px, TOP + ph, pw, BOTTOM - TOP - ph, "Disadvantages", ADAPTER_CONS)
    appear_on_click(s, pros, cons)


def slide_inversion(prs):
    """Dependency inversion: the framework depends on our interface,
    the adapter implements it and is the only part that knows the library."""
    s = new_slide(prs, "Isolate the library: Dependency inversion")
    I = Inches
    bw, bh = I(2.0), I(0.62)
    ax = M + I(0.4)
    bx = ax + bw + I(1.4)   # room for "implements" between interface and adapter
    ac, bc = ax + bw // 2, bx + bw // 2
    # the diagram and the legend below it fill the height of the slide
    ky = BOTTOM - I(0.45)
    top, last = TOP + I(0.1), ky - I(0.35) - bh
    row = [top + k * (last - top) // 3 for k in range(4)]

    layer(s, ax, row[0], bw, bh, "Applications")
    layer(s, ax, row[1], bw, bh, "Framework")
    layer(s, ax, row[2], bw, bh, "Interface")
    layer(s, bx, row[2], bw, bh, "Adapter", red=True)
    layer(s, bx, row[3], bw, bh, "Library")

    arrow(s, ac, row[0] + bh, ac, row[1])
    arrow(s, ac, row[1] + bh, ac, row[2])
    # applications use the interface directly, past the framework, as on slide 6
    lane = ax - I(0.4)
    line(s, ax, row[0] + bh // 2, lane, row[0] + bh // 2)
    line(s, lane, row[0] + bh // 2, lane, row[2] + bh // 2)
    arrow(s, lane, row[2] + bh // 2, ax, row[2] + bh // 2)
    # The adapter implements our interface: the dependency points to us
    # (UML realization: dashed line, hollow triangle; PowerPoint has no hollow arrowhead,
    # so the triangle is a shape of its own)
    iy = row[2] + bh // 2
    tip, base, half = ax + bw + I(0.03), ax + bw + I(0.22), I(0.1)
    impl = line(s, bx, iy, base, iy)
    impl.line.dash_style = MSO_LINE.DASH
    path = s.shapes.build_freeform(tip, iy)
    path.add_line_segments([(base, iy - half), (base, iy + half)], close=True)
    head = path.convert_to_shape()
    head.name = "Implements arrowhead"
    head.fill.solid()
    head.fill.fore_color.rgb = WHITE
    head.line.color.rgb = LINE
    head.line.width = Pt(2)
    head.shadow.inherit = False
    add_text(s, ax + bw, row[2] + bh // 2 - I(0.38), bx - ax - bw, I(0.32), "implements",
             size=DIAGRAM, color=MUTED, align=PP_ALIGN.CENTER)
    arrow(s, bc, row[2] + bh, bc, row[3])

    # Legend below the diagram, as on slide 6
    key = add_panel(s, lane, ky, I(0.32), I(0.32), RED_BG)
    key.adjustments[0] = 0.25
    add_text(s, lane + I(0.45), ky - I(0.04), I(5), I(0.4),
             "has to change when the library changes", size=DIAGRAM, color=MUTED)

    # Advantages and disadvantages, one box per click
    px = bx + bw + I(0.4)
    pw, ph = M + CW - px, BOTTOM - TOP
    split = ph * 2 // 5
    pros = bullet_list(s, px, TOP, pw, split, "Advantage", INVERSION_PROS)
    cons = bullet_list(s, px, TOP + split, pw, ph - split, "Disadvantages", INVERSION_CONS)
    appear_on_click(s, pros, cons)


SLIDES = [slide_title, slide_goal, slide_product, slide_risks, slide_actions, slide_wrap,
          slide_inversion, slide_summary]


if __name__ == "__main__":
    run(__file__, SLIDES, __doc__)
