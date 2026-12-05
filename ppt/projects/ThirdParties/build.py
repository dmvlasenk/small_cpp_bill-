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

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))  # shared modules

from deck_cli import run  # noqa: E402
from deck_style import *  # noqa: E402,F403

TALK = "Managing Third-Party Dependencies in Long-Lived Software"
OBJECTIVE = ("You can classify a dependency risk and decide whether "
             "isolating the library helps.")


def notes(slide, text):
    """Speaker notes: what to say and which questions to expect."""
    slide.notes_slide.notes_text_frame.text = text.strip()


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


# (library, what happened, question it raises)
CASES = [
    ("3D VISUALIZATION", "Support", "Who keeps the library alive?"),
    ("RAPIDJSON", "Update", "Can we update in time?"),
    ("DATABASE", "License", "May we still use it?"),
]


def slide_cases(prs):
    """Minutes 0-3: three cases from our product, then the learning objective."""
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
    "Classify dependency risks by probability and loss.",
    "Isolation does not reduce probability; it reduces loss.",
    "A wrapper has limits: know which dependencies you cannot replace.",
]


def slide_summary(prs):
    """Minutes 13-14: three cards with an accent stripe, one takeaway each."""
    s = new_slide(prs, "Key takeaways")
    I = Inches
    tw = (CW - 2 * GAP) // 3
    th = BOTTOM - TOP
    for i, text in enumerate(TAKEAWAYS):
        tx = M + i * (tw + GAP)
        stripe_card(s, tx, TOP, tw, th, ACCENT, stripe=I(0.1))
        add_text(s, tx + I(0.1) + PAD, TOP + PAD, tw - I(0.1) - 2 * PAD, I(0.6), str(i + 1),
                 size=36, color=ACCENT, font=HEAD_FONT, bold=True)
        add_text(s, tx + I(0.1) + PAD, TOP + PAD + I(0.8), tw - I(0.1) - 2 * PAD, I(3.5),
                 text, size=28, color=INK, bold=True)
    notes(s, "Three sentences. Minute 14-15 is reserve for questions.")


SLIDES = [slide_title, slide_cases, slide_risks, slide_isolate, slide_matrix,
          slide_summary]


if __name__ == "__main__":
    run(__file__, SLIDES, __doc__)
