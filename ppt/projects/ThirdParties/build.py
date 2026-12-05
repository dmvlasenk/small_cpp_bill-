"""Build ppt/projects/ThirdParties/ThirdParties.pptx: trial lecture (15 min, English)
"Managing Third-Party Dependencies in Long-Lived Software".

Learning objective: you can classify a dependency risk and decide whether isolating
the library helps. What the speaker says is in the speaker notes of every slide.

Usage:
  python ppt/projects/ThirdParties/build.py --slide 3   # rebuild only slide 3, keep the others as they are
  python ppt/projects/ThirdParties/build.py --insert 4  # add new slide 4, keep the others as they are
  python ppt/projects/ThirdParties/build.py --all       # rebuild the whole deck (overwrites manual edits)
The current deck is copied to ppt/projects/ThirdParties/backup/ before every write.
Requires: python-pptx (pip install python-pptx)
"""

import copy
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))  # shared modules

from deck_cli import run  # noqa: E402
from deck_style import *  # noqa: E402,F403
from pptx.enum.dml import MSO_LINE  # noqa: E402
from pptx.oxml.ns import qn  # noqa: E402

TALK = "Managing Third-Party Dependencies in Long-Lived Software"
OBJECTIVE = ("You can classify a dependency risk and decide whether "
             "isolating the library helps.")


def notes(slide, text):
    """Speaker notes: what to say and which questions to expect."""
    notes_slide = slide.notes_slide
    if notes_slide.notes_text_frame is None:
        # A deck saved by PowerPoint may have a notes master without a body placeholder:
        # copy the notes body of another slide
        for other in slide.part.package.presentation_part.presentation.slides:
            if other.has_notes_slide and other.notes_slide.notes_placeholder is not None:
                body = copy.deepcopy(other.notes_slide.notes_placeholder._element)
                notes_slide.shapes._spTree.append(body)
                break
    notes_slide.notes_text_frame.text = text.strip()


def slide_title(prs):
    """Title slide: no slide title line, large heading with an accent bar."""
    s = prs.slides.add_slide(prs.slide_layouts[6])  # blank
    s.background.fill.solid()
    s.background.fill.fore_color.rgb = WHITE
    I = Inches
    bar = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, M, I(1.9), I(0.12), I(3.1))
    bar.fill.solid()
    bar.fill.fore_color.rgb = ACCENT
    bar.line.fill.background()
    bar.shadow.inherit = False
    x = M + I(0.12) + I(0.4)
    add_text(s, x, I(1.8), CW - I(0.6), I(2.1), TALK,
             size=48, color=INK, font=HEAD_FONT, bold=True, anchor=MSO_ANCHOR.BOTTOM)
    add_text(s, x, I(4.15), CW - I(0.6), I(0.6),
             "When a library becomes a risk, and when a wrapper helps",
             size=BODY, color=MUTED)
    add_text(s, x, I(4.7), CW - I(0.6), I(0.4),
             "Dmitry Vlasenko · Trial lecture · 17 December 2026",
             size=SMALL, color=MUTED)
    notes(s, "Short introduction: who I am, 15 minutes, one question in between.")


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
    """Small white box with a thin border: one third-party library."""
    box = add_panel(s, x, y, w, h, WHITE)
    box.adjustments[0] = 0.15
    box.line.color.rgb = MUTED
    box.line.width = Pt(1)
    tf = box.text_frame
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf.word_wrap = False
    no_margins(tf)
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    add_run(p, text, LABEL, INK)
    return box


def layer_box(s, x, y, w, h, name, libs):
    """Light box of an application or a framework: the name, and its third-party
    libraries as a grid of chips below it, rows centred; without libraries the name
    sits in the middle."""
    I = Inches
    add_panel(s, x, y, w, h, CARD)
    if not libs:
        add_text(s, x, y, w, h, name, size=SMALL, color=INK, bold=True,
                 align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
        return
    add_text(s, x, y + I(0.12), w, I(0.4), name, size=SMALL, color=INK, bold=True,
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

    # Always visible: layer labels and the empty library layer
    for y, h, label, sub in ((app_y, group_h, "APPLICATIONS", None),
                             (fw_y, fw_h, "FRAMEWORKS", None),
                             (lib_y, lib_h, "THIRD-PARTY", "libraries, services")):
        rows = [[(label, LABEL, MUTED, BODY_FONT, True)]]
        if sub:
            rows.append([(sub, LABEL, MUTED, BODY_FONT, False)])
        box = add_rich(s, M, y, label_w - I(0.2), h, rows, space_after=2)
        box.text_frame.vertical_anchor = MSO_ANCHOR.MIDDLE
    add_panel(s, x0, lib_y, dw, lib_h, CARD)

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
    cgap = I(0.15)
    lw = (dw - 2 * PAD - (per_row - 1) * cgap) // per_row
    row_gap = (lib_h - 2 * CHIP_H) // 3

    def libs(step):
        first = sum(len(st) for st in LIBRARY_STEPS[:step])
        for i, lib in enumerate(LIBRARY_STEPS[step], first):
            cx = x0 + PAD + (i % per_row) * (lw + cgap)
            cy = lib_y + row_gap + (i // per_row) * (CHIP_H + row_gap)
            chip(s, cx, cy, lw, CHIP_H, lib)

    def frame(g):
        f = add_panel(s, group_x[g], app_y, gws[g], group_h, WHITE)
        f.line.color.rgb = MUTED
        f.line.width = Pt(1.25)
        f.line.dash_style = MSO_LINE.DASH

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
        step("Desktop App 1", lambda: frame(0), lambda: app(0, 0),
             lambda: group_to_libraries(0), lambda: libs(0)),
        step("Desktop App 2", lambda: app(0, 1), lambda: libs(1)),
        step("Core and desktop framework", lambda: app(0, 2),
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
    tx, tw = M + I(0.12) + PAD, CW - I(0.12) - 2 * PAD
    line_h = I(0.45)
    panel, bar = stripe_card(s, M, my, CW, msg_h, ACCENT)
    first = add_text(s, tx, my + I(0.15), tw, line_h,
                     "Millions of lines we wrote, built on dozens of libraries we didn't.",
                     size=BODY, color=INK, bold=True, anchor=MSO_ANCHOR.MIDDLE)
    motto = s.shapes.add_group_shape([panel, bar, first])
    motto.name = "Motto"
    depend = add_text(s, tx, my + msg_h - I(0.15) - line_h, tw, line_h,
                      "We don't own them, but we depend on them.",
                      size=BODY, color=ACCENT, bold=True, anchor=MSO_ANCHOR.MIDDLE)
    depend.name = "Depend"
    appear_on_click(s, *clicks, motto, depend)
    notes(s, """
Imagine a long-lived enterprise product: about thirty years, tens of millions of lines of code.
Build it up click by click:
1. Desktop App 1 with a couple of third-party libraries.
2. Desktop App 2 with a few more.
3. Desktop App 3 together with the core and the desktop framework: the desktop apps
   are built on them, and they bring many more libraries.
4. The online part: two online apps on the online and the core framework,
   with their own libraries.
5. The motto: millions of lines we wrote, built on dozens of libraries we didn't.
6. We don't own them, but we depend on them. This leads to the next slide:
   dependencies.

The applications use third-party libraries directly as well, not only through
the frameworks.

Main idea: we cannot program everything ourselves. Large enterprise applications
are built on third-party libraries.

The 3D toolkit, JSON and the database are the three cases of this talk.
Question to the audience: "What can go wrong with a library?"
""")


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
    stripe_card(s, M, oy, CW, obj_h, ACCENT)
    box = add_rich(s, M + I(0.12) + PAD, oy, CW - I(0.12) - 2 * PAD, obj_h, [
        [("LEARNING OBJECTIVE", LABEL, MUTED, BODY_FONT, True)],
        [(OBJECTIVE, BODY, INK, BODY_FONT, True)],
    ], space_after=6)
    box.text_frame.vertical_anchor = MSO_ANCHOR.MIDDLE
    notes(s, """
Three cases from a product that has been developed for about thirty years:
- 3D visualization: the toolkit lost its support.
- RapidJSON: an update of the library.
- Database: the license changed. Wording: "The license of our database changed. The company
  was not willing to accept the legal risk, so we stayed on the last version under the old
  license and later moved to a relational database."
  Do not name the product, the industry or the employer. Do not claim that we fell under
  the new license.

Question to the audience: "What can go wrong with a library?"
Then read the learning objective.
""")


# (risk, what it means for you)
RISKS = [
    ("License change", "New terms you cannot accept"),
    ("End of support", "No fixes, no new platforms"),
    ("Vulnerability", "You have to update now"),
    ("Breaking change", "The update breaks your code"),
]


def slide_risks(prs):
    """Minutes 3-5: four kinds of risk on the left, one number from research on the right."""
    s = new_slide(prs, "Dependencies are a permanent risk")
    I = Inches
    gw = I(7.6)
    rw, rh = (gw - GAP) // 2, (BOTTOM - TOP - GAP) // 2
    for i, (risk, meaning) in enumerate(RISKS):
        rx = M + (i % 2) * (rw + GAP)
        ry = TOP + (i // 2) * (rh + GAP)
        stripe_card(s, rx, ry, rw, rh, ACCENT, stripe=I(0.1))
        add_text(s, rx + I(0.1) + PAD, ry + PAD, rw - I(0.1) - 2 * PAD, I(0.6), risk,
                 size=28, color=INK, font=HEAD_FONT, bold=True)
        add_text(s, rx + I(0.1) + PAD, ry + rh - PAD - I(0.9), rw - I(0.1) - 2 * PAD, I(0.9),
                 meaning, size=BODY, color=MUTED, anchor=MSO_ANCHOR.BOTTOM)

    nx = M + gw + GAP
    nw = M + CW - nx
    nh = BOTTOM - TOP
    add_panel(s, nx, TOP, nw, nh, CARD)
    add_text(s, nx + PAD, TOP + PAD, nw - 2 * PAD, I(0.4), "RESEARCH",
             size=LABEL, color=MUTED, bold=True)
    add_text(s, nx + PAD, TOP + I(0.9), nw - 2 * PAD, I(1.3), "81.5 %",
             size=72, color=ACCENT, font=HEAD_FONT, bold=True)
    add_text(s, nx + PAD, TOP + I(2.3), nw - 2 * PAD, I(1.6),
             "of more than 4,600 GitHub projects keep outdated dependencies",
             size=BODY, color=INK, bold=True)
    add_text(s, nx + PAD, TOP + nh - PAD - I(0.9), nw - 2 * PAD, I(0.9),
             "Kula et al., Empirical Software Engineering, 2018 (open-source projects)",
             size=LABEL, color=MUTED, anchor=MSO_ANCHOR.BOTTOM)
    notes(s, """
Every dependency carries these four risks for as long as the product lives.

Kula et al. 2018: 81.5 % of the studied systems keep outdated dependencies.
These are open-source projects, not industrial products. https://arxiv.org/abs/1709.04621

"In our product we aimed at: update a library within one week, replace it within six months."
""")


CODE_LINE = Inches(0.33)    # height of one code line at 18 pt


def code_panel(s, x, y, w, h, label, lines, name=None, name_font=MONO_FONT, size=18):
    """Dark panel with a header line and monospace lines without line numbers."""
    add_panel(s, x, y, w, h, CODE_BG)
    cy = panel_header(s, x, y, w, label, CODE_DIM, name, name_font=name_font)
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

    stripe_card(s, rx, y2, rw, h2, ACCENT)
    add_rich(s, rx + I(0.12) + PAD, y2 + PAD, rw - I(0.12) - 2 * PAD, h2 - 2 * PAD, [
        [("Design the interface for your needs, not as a copy of the library.",
          BODY, INK, BODY_FONT, True)],
        [("RapidJsonWriter implements it (adapter) and is injected into the application.",
          SMALL, MUTED, BODY_FONT, False)],
    ], space_after=14)
    notes(s, """
Before: the RapidJSON allocator leaks into every line of the application.
After: the application talks to our interface JsonWriter; RapidJsonWriter is the adapter.

Background: information hiding (Parnas 1972), Ports & Adapters (Cockburn),
dependency injection.
- The application does not depend on the implementation.
- The old and the new implementation pass the same tests; tests use a fake writer.
- Pitfall: with an overload set(..., bool), the literal in set("name", "x") picks bool;
  then a const char* overload is needed as well.

Question to the audience: "What did we lose by hiding the allocator?"

Prepared answers:
- The allocator: memory pools, performance. Was it important for us?
- "Is this hexagonal architecture or just dependency inversion?" One interface with
  injection is dependency inversion; hexagonal means the whole environment of the core
  is isolated like this.
- Cost of virtual calls in hot loops.

TODO: compile the code against our RapidJSON version.
""")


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
                     color=RED if avoid else INK, font=HEAD_FONT, bold=True,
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
    panel, bar = stripe_card(s, M, my, CW, msg_h, ACCENT)
    tb = add_rich(s, M + I(0.12) + PAD, my, CW - I(0.12) - 2 * PAD, msg_h, [
        [("A wrapper does not make a problem less likely. ", BODY, INK, BODY_FONT, True),
         ("It makes it cheaper.", BODY, ACCENT, BODY_FONT, True)],
    ], space_after=0)
    tb.text_frame.vertical_anchor = MSO_ANCHOR.MIDDLE
    rule = s.shapes.add_group_shape([panel, bar, tb])
    rule.name = "Rule"

    appear_on_click(s, isolate, rule)
    notes(s, """
Two minutes of discussion in pairs: place the three events in the matrix.
Then go through them together.

Click 1: the arrow "Isolate". Isolation keeps the probability, it lowers the loss.

Questions after the discussion:
- "What would put a library into the Avoid quadrant?"
  Answer: "If we doubt that a library will be around for long, we do not let it into
  the framework." A framework increases the loss; in one application behind a wrapper
  it is already "Reduce".
- "Would a wrapper have saved us with the database?"
  Partly: moving to a relational database changes the data model, transactions, queries.

Signs that a library will live long: who maintains it, release frequency,
how fast issues are closed, whether there are alternatives.

Click 2: "A wrapper does not make a problem less likely. It makes it cheaper."
""")


TAKEAWAYS = [
    ("You depend on code you don't own",
     "Every library stays with the product for years: license, support, "
     "security and updates come with it."),
    ("Choose less, notice early",
     "A small, well-chosen stack. A register, checks in CI and small regular updates."),
    ("Isolate what you may have to replace",
     "Behind your own interface a swap is cheap. Still test the whole application."),
]


def slide_summary(prs):
    """Last slide: three cards with an accent stripe, one takeaway each, one per click."""
    s = new_slide(prs, "Key takeaways")
    I = Inches
    tw = (CW - 2 * GAP) // 3
    th = BOTTOM - TOP
    cards = []
    for i, (head, text) in enumerate(TAKEAWAYS):
        tx = M + i * (tw + GAP)
        ix, iw = tx + I(0.1) + PAD, tw - I(0.1) - 2 * PAD
        panel, bar = stripe_card(s, tx, TOP, tw, th, ACCENT, stripe=I(0.1))
        number = add_text(s, ix, TOP + PAD, iw, I(0.7), str(i + 1),
                          size=40, color=ACCENT, font=HEAD_FONT, bold=True)
        title = add_text(s, ix, TOP + PAD + I(0.9), iw, I(1.8), head,
                         size=28, color=INK, font=HEAD_FONT, bold=True)
        body = add_text(s, ix, TOP + PAD + I(2.8), iw, th - 2 * PAD - I(2.8), text,
                        size=BODY, color=MUTED)
        card = s.shapes.add_group_shape([panel, bar, number, title, body])
        card.name = f"Takeaway {i + 1}"
        cards.append(card)
    appear_on_click(s, *cards)
    notes(s, """
Three sentences to remember, one per click.

1. We don't own the libraries, but we depend on them for as long as the product lives.
   License, end of support, vulnerabilities and breaking changes come with every one of them.
2. Fewer dependencies, chosen with care, lower the probability. A register, CI checks and
   small regular updates make sure we notice early and can react.
3. Where a library may have to be replaced, put it behind our own interface: the framework
   depends on the interface, the adapter is the only part that knows the library.
   A swap is cheap, but the whole application is still tested.

Then: questions.
""")


def bullet(para, indent=Inches(0.35)):
    """Square ACCENT bullet with a hanging indent: wrapped lines start under the text."""
    pPr = para._p.get_or_add_pPr()
    pPr.set("marL", str(int(indent)))
    pPr.set("indent", str(-int(indent)))
    for tag, attrs in (("a:buClr", None), ("a:buFont", {"typeface": "Arial"}),
                       ("a:buChar", {"char": "▪"})):
        el = pPr.makeelement(qn(tag), attrs or {})
        if tag == "a:buClr":
            clr = el.makeelement(qn("a:srgbClr"), {"val": str(ACCENT)})
            el.append(clr)
        pPr.append(el)


def two_cards(prs, title, cards_data):
    """Two cards with heading, subline and bullets; the right card appears on click."""
    s = new_slide(prs, title)
    I = Inches
    cw, ch = (CW - GAP) // 2, BOTTOM - TOP
    stripe = I(0.12)
    cards = []
    for i, (head, sub, items) in enumerate(cards_data):
        cx = M + i * (cw + GAP)
        tx, tw = cx + stripe + PAD, cw - stripe - 2 * PAD
        panel, bar = stripe_card(s, cx, TOP, cw, ch, ACCENT, stripe=stripe)
        title = add_text(s, tx, TOP + PAD, tw, I(0.6), head,
                         size=28, color=INK, font=HEAD_FONT, bold=True)
        subtitle = add_text(s, tx, TOP + PAD + I(0.6), tw, I(0.45), sub,
                            size=SMALL, color=MUTED)
        body = add_rich(s, tx, TOP + PAD + I(1.35), tw, ch - 2 * PAD - I(1.35),
                        [[(item, BODY, INK, BODY_FONT, False)] for item in items],
                        space_after=14)
        for para in body.text_frame.paragraphs:
            bullet(para)
        card = s.shapes.add_group_shape([panel, bar, title, subtitle, body])
        card.name = head
        cards.append(card)
    appear_on_click(s, cards[1])
    return s


def slide_stack(prs):
    """What to do, part 1: keep the tech stack small and chosen with care."""
    s = two_cards(prs, "What to do (1): watch your tech stack", STACK)
    notes(s, """
After the risks: what can we do? Part 1 happens before a library is in the product.

Left: fewer dependencies, so fewer things can go wrong.
- A library only pays off if writing and maintaining the code ourselves costs clearly more.
- Two libraries for one job (two JSON parsers, two loggers) double the risk without benefit.
- Every library brings its own dependencies: we inherit their risks too.

Click: choose carefully, so a problem becomes less likely.
- License: checked before the library is added, not when the lawyer calls.
- Maintainer: one person (bus factor), a community or a company; release frequency shows if it is alive.
- Open standards and formats: data stays readable without the library, a way out exists.
- Alternatives: if there is none, leaving is expensive.

Transition: this lowers the probability. But a risk never goes to zero: part 2.
""")


REACT = [
    ("Notice early", "Know what you have and what changed", [
        "Dependency register: version, owner, where it is used.",
        "Automatic vulnerability and license checks in CI.",
    ]),
    ("Be ready to react", "Keep every change small and controlled", [
        "Small regular updates instead of rare big jumps.",
        "Pinned versions and our own copy of the packages: "
        "the build needs no one else's server.",
        "Critical vendors: a support contract or source code escrow.",
    ]),
]


def slide_react(prs):
    """What to do, part 2: notice problems early and react in time."""
    s = two_cards(prs, "What to do (2): notice early, react in time", REACT)
    notes(s, """
Part 1 lowers the probability. Part 2: when it happens anyway, we notice it early and can react.

Left: notice early.
- Register: for every library the version, an owner in the team and where it is used.
  Without it, the first question after a security alert is "do we even use this?"
- CI checks vulnerabilities and licenses on every build, not once a year.

Click: be ready to react.
- Small regular updates: each step is cheap and testable. Rare big jumps become projects.
- Pinned versions and our own mirror: the build is reproducible and does not break
  when a package server is down or a package is removed.
- Critical vendors: a support contract, or source code escrow if the vendor goes away.
""")


def layer(s, x, y, w, h, text, red=False):
    """Layer box of the isolation diagram; red: has to change when the library changes."""
    box = add_panel(s, x, y, w, h, RED_BG if red else CARD)
    box.line.color.rgb = RED if red else MUTED
    box.line.width = Pt(1.25)
    tf = box.text_frame
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    add_run(p, text, 22, RED if red else INK)
    return box


# Slide 6: a plain adapter, the framework still knows the adapter class
ADAPTER_PROS = [
    "A library change touches only the adapter code",
    "One place shows how we use the library",
    "Replacing the library = rewriting one adapter",
]
ADAPTER_CONS = [
    "One more layer to write and maintain",
    "Features the adapter doesn't offer are out of reach",
    "Works only if nobody bypasses the adapter",
    "Everything that includes the adapter is rebuilt and retested",
]
# Slide 7: the adapter behind our own interface
INVERSION_PROS = [
    "The framework doesn't see the library: only the adapter is rebuilt",
    "Tests use a fake instead of the library",
    "Two adapters side by side: migrate step by step",
]
INVERSION_CONS = [
    "The interface must be designed up front; a wrong abstraction is expensive",
    "Harder to follow in the debugger; virtual calls, data conversions",
]
TAKEAWAY = ["Swapping the library is cheap now.",
            "But don't forget to test the whole application after every swap."]


def pros_and_cons(s, x, y, w, h, pros, cons):
    """Advantages and disadvantages as two bullet lists in one text box."""
    rows = [[("Advantages", 18, ACCENT, BODY_FONT, True)]]
    rows += [[(item, 16, INK, BODY_FONT, False)] for item in pros]
    rows += [[("Disadvantages", 18, ACCENT, BODY_FONT, True)]]
    rows += [[(item, 16, INK, BODY_FONT, False)] for item in cons]
    box = add_rich(s, x, y, w, h, rows, space_after=6)
    for k, para in enumerate(box.text_frame.paragraphs):
        if k == len(pros) + 1:
            para.space_before = Pt(18)
        elif k:
            bullet(para, Inches(0.25))
    box.name = "Advantages and disadvantages"
    return box


def slide_wrap(prs):
    """What to do, part 3: isolate the library behind an adapter."""
    s = new_slide(prs, "What to do (3): isolate the library")
    I = Inches
    bh, step = I(0.62), I(1.0)
    row = [TOP + I(0.65) + k * step for k in range(5)]
    mid = M + I(5.4)

    # Left: without isolation, applications and framework use the library directly
    lw, lx = I(3.4), M + I(1.0)
    lc = lx + lw // 2
    lane = M + I(0.5)
    add_text(s, lx, TOP, lw, I(0.45), "Without isolation", size=22, color=INK,
             bold=True, align=PP_ALIGN.CENTER)
    layer(s, lx, row[0], lw, bh, "Applications", red=True)
    layer(s, lx, row[1], lw, bh, "Framework", red=True)
    layer(s, lx, row[3], lw, bh, "Library")
    arrow(s, lc, row[0] + bh, lc, row[1])
    arrow(s, lc, row[1] + bh, lc, row[3])
    line(s, lx, row[0] + bh // 2, lane, row[0] + bh // 2)
    line(s, lane, row[0] + bh // 2, lane, row[3] + bh // 2)
    arrow(s, lane, row[3] + bh // 2, lx, row[3] + bh // 2)
    key = add_panel(s, lx, row[4] + I(0.12), I(0.32), I(0.32), RED_BG)
    key.line.color.rgb = RED
    key.line.width = Pt(1.25)
    add_text(s, lx + I(0.5), row[4] + I(0.08), I(4), I(0.4),
             "has to change when the library changes", size=LABEL, color=MUTED)

    divider = line(s, mid, TOP, mid, BOTTOM)
    divider.line.color.rgb = MUTED
    divider.line.width = Pt(1)
    divider.line.dash_style = MSO_LINE.DASH

    # Right: with isolation, only the adapter knows the library
    rw, rx = I(3.0), mid + I(0.45)
    rc = rx + rw // 2
    right = [
        add_text(s, rx, TOP, rw, I(0.45), "With isolation", size=22, color=INK,
                 bold=True, align=PP_ALIGN.CENTER),
        layer(s, rx, row[0], rw, bh, "Applications"),
        layer(s, rx, row[1], rw, bh, "Framework"),
        layer(s, rx, row[3], rw, bh, "Adapter", red=True),
        layer(s, rx, row[4], rw, bh, "Library"),
        arrow(s, rc, row[0] + bh, rc, row[1]),
        arrow(s, rc, row[1] + bh, rc, row[3]),
        arrow(s, rc, row[3] + bh, rc, row[4]),
    ]
    with_isolation = s.shapes.add_group_shape(right)
    with_isolation.name = "With isolation"

    # Advantages and disadvantages of the adapter
    px = rx + rw + I(0.3)
    pros = pros_and_cons(s, px, TOP, M + CW - px, BOTTOM - TOP,
                         ADAPTER_PROS, ADAPTER_CONS)
    appear_on_click(s, with_isolation, pros)
    notes(s, """
Part 3: the risk cannot be avoided, but its impact can be limited.

Left: without isolation, applications and framework call the library directly.
A breaking change or a replacement touches all of them (red).

Click: with isolation, only the adapter knows the library. It implements an interface
that belongs to us and is designed for our needs (dependency inversion); the adapter is
injected at startup (dependency injection). Only the adapter changes.

Click: advantages and disadvantages.
+ A library change touches only the adapter code; one place shows how we use the library;
  a replacement means rewriting one adapter.
- One more layer; features the adapter does not offer are out of reach;
  it works only if nobody calls the library directly (needs review or include rules).
- The framework still knows the adapter class, and the adapter header usually includes
  the library headers: after a library update everything is rebuilt and retested.
  Next slide: how to cut this dependency.

Example: RapidJSON behind a JsonWriter interface, json.set("name", name).
""")


def slide_inversion(prs):
    """Dependency inversion: the framework depends on our interface,
    the adapter implements it and is the only part that knows the library."""
    s = new_slide(prs, "Dependency inversion")
    I = Inches
    bw, bh = I(3.0), I(0.62)
    ax, bx = M + I(0.4), M + I(4.9)
    ac, bc = ax + bw // 2, bx + bw // 2
    row = [TOP + I(0.3) + k * I(1.05) for k in range(4)]

    layer(s, ax, row[0], bw, bh, "Applications")
    layer(s, ax, row[1], bw, bh, "Framework")
    layer(s, ax, row[2], bw, bh, "Interface")
    layer(s, bx, row[2], bw, bh, "Adapter", red=True)
    layer(s, bx, row[3], bw, bh, "Library")

    arrow(s, ac, row[0] + bh, ac, row[1])
    arrow(s, ac, row[1] + bh, ac, row[2])
    # Applications create the adapter and pass it on (dependency injection)
    line(s, ax + bw, row[0] + bh // 2, bc, row[0] + bh // 2)
    arrow(s, bc, row[0] + bh // 2, bc, row[2])
    add_text(s, ax + bw, row[0] + bh // 2 - I(0.38), bc - ax - bw, I(0.32), "creates",
             size=LABEL, color=MUTED, align=PP_ALIGN.CENTER)
    # The adapter implements our interface: the dependency points to us
    impl = arrow(s, bx, row[2] + bh // 2, ax + bw, row[2] + bh // 2)
    impl.line.dash_style = MSO_LINE.DASH
    add_text(s, ax + bw, row[2] + bh // 2 - I(0.38), bx - ax - bw, I(0.32), "implements",
             size=LABEL, color=MUTED, align=PP_ALIGN.CENTER)
    arrow(s, bc, row[2] + bh, bc, row[3])

    # Legend on the level of the library row, below the interface
    ky = row[3] + (bh - I(0.32)) // 2
    key = add_panel(s, ax, ky, I(0.32), I(0.32), RED_BG)
    key.line.color.rgb = RED
    key.line.width = Pt(1.25)
    add_text(s, ax + I(0.5), ky - I(0.04), I(3.6), I(0.4),
             "has to change when the library changes", size=LABEL, color=MUTED)

    # Takeaway bar across the whole slide: isolation does not make testing local
    # in two lines like the motto on slide 2: the warning in ACCENT
    th = I(1.2)
    stripe_card(s, M, BOTTOM - th, CW, th, ACCENT)
    tx, tw, lh = M + I(0.12) + PAD, CW - I(0.12) - 2 * PAD, I(0.45)
    add_text(s, tx, BOTTOM - th + I(0.15), tw, lh, TAKEAWAY[0],
             size=BODY, color=INK, bold=True, anchor=MSO_ANCHOR.MIDDLE)
    add_text(s, tx, BOTTOM - I(0.15) - lh, tw, lh, TAKEAWAY[1],
             size=BODY, color=ACCENT, bold=True, anchor=MSO_ANCHOR.MIDDLE)

    px = bx + bw + I(0.4)
    pros_and_cons(s, px, row[0], M + CW - px, BOTTOM - th - GAP - row[0],
                  INVERSION_PROS, INVERSION_CONS)
    notes(s, """
The same isolation, now with the arrows as they are in the code.

- The framework depends only on the interface. The interface belongs to us
  and is designed for our needs.
- The adapter implements the interface and is the only part that knows the library.
- The application creates the adapter and passes it to the framework
  (dependency injection).

Dependency inversion: the dependency between our code and the library points from
the adapter to our interface, not from our code to the library.
Replacing the library = a new adapter + one line in the application.

Advantages over the plain adapter:
+ The framework includes only our interface: a library update rebuilds only the adapter.
+ Tests give the framework a fake, no library needed.
+ Old and new adapter can live side by side: migrate one feature at a time.
Disadvantages:
- The interface has to be designed before we know all needs; a wrong abstraction is expensive.
- One more indirection: harder to follow in the debugger; virtual calls and data conversions
  (measure before worrying; prefer coarse operations like write(document)).

Takeaway (bar at the bottom): swapping the library is cheap now,
but after every swap the whole application is tested.
After a library update the whole product is still retested; this is not a disadvantage
of isolation, it is true with or without it.
- Library types in the interface destroy the isolation.

What isolation does NOT solve: the license (the library still ships with the product),
vulnerabilities (we still have to update), data formats the library has already written.
Isolation limits the impact of a change; it does not remove license or security risks.
""")


SLIDES = [slide_title, slide_product, slide_risks, slide_stack, slide_react, slide_wrap,
          slide_inversion, slide_summary]


if __name__ == "__main__":
    run(__file__, SLIDES, __doc__)
