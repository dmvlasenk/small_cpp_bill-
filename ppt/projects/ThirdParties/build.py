"""Build ppt/projects/ThirdParties/ThirdParties.pptx: skeleton of the second deck.

Every slide shows one layout of the lecture style with placeholder text.
Replace the text, drop the layouts you do not need, copy the ones you need more often.
To rename the deck, rename the folder: the .pptx is named after it.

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


def slide_title(prs):
    """Title slide: no slide title line, large heading with an accent bar."""
    s = prs.slides.add_slide(prs.slide_layouts[6])  # blank
    s.background.fill.solid()
    s.background.fill.fore_color.rgb = WHITE
    I = Inches
    bar = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, M, I(2.6), I(0.12), I(2.2))
    bar.fill.solid()
    bar.fill.fore_color.rgb = ACCENT
    bar.line.fill.background()
    bar.shadow.inherit = False
    x = M + I(0.12) + I(0.4)
    add_text(s, x, I(2.5), CW - I(0.6), I(1.4), "Title of the talk",
             size=48, color=INK, font=HEAD_FONT, bold=True, anchor=MSO_ANCHOR.BOTTOM)
    add_text(s, x, I(4.0), CW - I(0.6), I(0.6), "Subtitle: what the audience will take away",
             size=BODY, color=MUTED)
    add_text(s, x, I(4.55), CW - I(0.6), I(0.4), "Speaker · Event · Date",
             size=SMALL, color=MUTED)


# (heading, one-line explanation)
AGENDA = [
    ("First part", "What the problem is"),
    ("Second part", "How it shows up in code"),
    ("Third part", "Principle that solves it"),
    ("Fourth part", "Target design and summary"),
]


def slide_agenda(prs):
    """Numbered list: accent number, bold heading, muted explanation."""
    s = new_slide(prs, "Agenda")
    I = Inches
    num_w = I(0.6)
    step = (BOTTOM - TOP) // len(AGENDA)
    for i, (heading, text) in enumerate(AGENDA):
        y = TOP + i * step
        add_text(s, M, y, num_w, I(0.5), str(i + 1), size=28, color=ACCENT, bold=True)
        add_rich(s, M + num_w, y, CW - num_w, step, [
            [(heading, 28, INK, BODY_FONT, True)],
            [(text, SMALL, MUTED, BODY_FONT, False)],
        ], space_after=2)


CODE_NAME = "example.cpp"
CODE_SAMPLE = [
    "int main() {",
    "    // placeholder code",
    "    return 0;",
    "}",
]


def slide_text_code(prs):
    """Light text card on the left, dark code panel on the right."""
    s = new_slide(prs, "Text and code")
    h = BOTTOM - TOP

    px, pw = M, Inches(6.4)
    add_panel(s, px, TOP, pw, h, CARD)
    y = panel_header(s, px, TOP, pw, "LABEL", MUTED)
    box = s.shapes.add_textbox(px + PAD, y, pw - 2 * PAD, BOTTOM - PAD - y)
    tf = box.text_frame
    tf.word_wrap = True
    no_margins(tf)
    paragraphs = [
        ("Key point: ", "the important sentence of this slide."),
        (None, "A second paragraph with an explanation."),
        (None, "A third paragraph, if needed."),
    ]
    for i, (lead, text) in enumerate(paragraphs):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.space_after = Pt(14)
        if lead:
            add_run(p, lead, BODY, ACCENT, bold=True)
        add_run(p, text, BODY, INK)

    cx = px + pw + GAP
    cw = M + CW - cx
    add_panel(s, cx, TOP, cw, h, CODE_BG)
    y = panel_header(s, cx, TOP, cw, "CODE", CODE_DIM, CODE_NAME)
    code_lines(s, cx + PAD, y, cw - 2 * PAD, BOTTOM - PAD - y, CODE_SAMPLE)


def slide_diagram(prs):
    """Three boxes left to right with labelled arrows and a question below."""
    s = new_slide(prs, "Diagram")
    I = Inches
    bw, bh = I(3.2), I(2.0)
    gap = (CW - 3 * bw) // 2
    by = TOP + I(1.0)
    boxes = [
        ("ComponentA", ["what it does"], None),
        ("ComponentB", ["what it does", "and what else"], "accent"),
        ("ComponentC", ["what it does"], "red"),
    ]
    for i, (name, description, style) in enumerate(boxes):
        bx = M + i * (bw + gap)
        class_box(s, bx, by, bw, bh, name, description,
                  red=style == "red", accent=style == "accent")
        if i < len(boxes) - 1:
            ay = by + bh // 2
            arrow(s, bx + bw, ay, bx + bw + gap, ay)
            call_label(s, bx + bw + I(0.12), ay - I(0.6), gap - I(0.12), i + 1,
                       "call()", "result")
    add_text(s, M, I(6.4), CW, I(0.45), "Question for the audience?",
             size=BODY, color=INK, bold=True, align=PP_ALIGN.CENTER)


def slide_compare(prs):
    """Before / after in two columns, separated by a thin line."""
    s = new_slide(prs, "Before / after")
    I = Inches
    col_w = (CW - I(0.6)) // 2
    label_h = I(0.45)
    y = TOP + label_h
    step_h = I(0.42)
    divider = s.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, M + CW // 2, TOP,
                                     M + CW // 2, BOTTOM)
    divider.line.color.rgb = CARD
    divider.line.width = Pt(2)
    for x, label, color, style in ((M, "BEFORE", RED, "red"),
                                   (M + CW - col_w, "AFTER", PASS_GREEN, "accent")):
        add_text(s, x, TOP, col_w, label_h, label, size=LABEL, color=color, bold=True)
        flow(s, x, y, col_w, [
            ("Step one", ["description"], None, "data"),
            ("Step two", ["description"], style, "data"),
            ("Step three", ["description"], None, None),
        ], I(1.3), step_h)


def slide_message(prs):
    """Quote card on top, two rules below, conclusion appears on click."""
    s = new_slide(prs, "Principle")
    I = Inches

    qh = I(1.5)
    stripe_card(s, M, TOP, CW, qh, ACCENT)
    box = add_rich(s, M + I(0.12) + PAD, TOP, CW - I(0.12) - 2 * PAD, qh, [
        [("„A quote or a central statement.“", 28, INK, HEAD_FONT, True)],
        [("Author: Source, year", LABEL, MUTED, BODY_FONT, False)],
    ], space_after=10)
    box.text_frame.vertical_anchor = MSO_ANCHOR.MIDDLE

    msg_h = I(1.0)
    my = BOTTOM - msg_h
    ry = TOP + qh + GAP
    rw = (CW - GAP) // 2
    for i, (rule, term) in enumerate((("First rule", "term"), ("Second rule", "term"))):
        rx = M + i * (rw + GAP)
        add_panel(s, rx, ry, rw, my - GAP - ry, CARD)
        add_text(s, rx + PAD, ry + PAD, rw - 2 * PAD, I(1.0), rule,
                 size=32, color=INK, font=HEAD_FONT, bold=True)
        add_text(s, rx + PAD, my - GAP - PAD - I(0.5), rw - 2 * PAD, I(0.5), "→ " + term,
                 size=28, color=ACCENT, bold=True)

    panel, bar = stripe_card(s, M, my, CW, msg_h, RED)
    tb = add_rich(s, M + I(0.12) + PAD, my, CW - I(0.12) - 2 * PAD, msg_h, [
        [("Conclusion", BODY, RED, BODY_FONT, True),
         (" shown on click", BODY, INK, BODY_FONT, True)],
    ], space_after=0)
    tb.text_frame.vertical_anchor = MSO_ANCHOR.MIDDLE
    conclusion = s.shapes.add_group_shape([panel, bar, tb])
    conclusion.name = "Conclusion"
    appear_on_click(s, conclusion)


TAKEAWAYS = ["First takeaway", "Second takeaway", "Third takeaway"]


def slide_summary(prs):
    """Three cards with an accent stripe, one takeaway each."""
    s = new_slide(prs, "Summary")
    I = Inches
    tw = (CW - 2 * GAP) // 3
    th = BOTTOM - TOP
    for i, text in enumerate(TAKEAWAYS):
        tx = M + i * (tw + GAP)
        stripe_card(s, tx, TOP, tw, th, ACCENT, stripe=I(0.1))
        add_text(s, tx + I(0.1) + PAD, TOP + PAD, tw - I(0.1) - 2 * PAD, I(0.6), str(i + 1),
                 size=36, color=ACCENT, font=HEAD_FONT, bold=True)
        add_text(s, tx + I(0.1) + PAD, TOP + PAD + I(0.8), tw - I(0.1) - 2 * PAD, I(2.0),
                 text, size=28, color=INK, bold=True)


SLIDES = [slide_title, slide_agenda, slide_text_code, slide_diagram, slide_compare,
          slide_message, slide_summary]


if __name__ == "__main__":
    run(__file__, SLIDES, __doc__)
