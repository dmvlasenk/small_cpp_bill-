"""Shared command line for every deck in ppt/projects/.

A deck lives in its own folder ppt/projects/<name>/: build.py (the slides), <name>.pptx,
backup/ and preview/. Decks share nothing but ppt/scripts/ (deck_style.py and this module),
so several decks can be worked on in parallel.
"""

import argparse
import shutil
from datetime import datetime
from pathlib import Path

from pptx import Presentation
from pptx.util import Emu, Inches


def deck_path(script):
    """ppt/projects/<name>/build.py -> ppt/projects/<name>/<name>.pptx"""
    folder = Path(script).resolve().parent
    return folder / f"{folder.name}.pptx"


def backup(out):
    """Copy the current deck to <deck folder>/backup/ before writing it."""
    if not out.exists():
        return
    folder = out.parent / "backup"
    folder.mkdir(exist_ok=True)
    dst = folder / f"{out.stem}-{datetime.now():%Y%m%d-%H%M%S}.pptx"
    shutil.copy2(out, dst)
    print(f"Backup {dst}")


def replace_slide(out, slides, number):
    """Rebuild only slide <number> inside the existing deck; other slides stay as they are."""
    prs = Presentation(out)
    ids = prs.slides._sldIdLst
    old = ids[number - 1]
    slides[number - 1](prs)          # appended as the last slide
    new = ids[-1]
    ids.remove(new)
    old.addprevious(new)
    prs.part.drop_rel(old.rId)
    ids.remove(old)
    prs.save(out)


def insert_slide(out, slides, number):
    """Add slide <number> to the existing deck; the other slides stay as they are.
    Slide numbers are PowerPoint fields and update themselves."""
    prs = Presentation(out)
    ids = prs.slides._sldIdLst
    slides[number - 1](prs)          # appended as the last slide
    new = ids[-1]
    ids.remove(new)
    ids.insert(number - 1, new)
    prs.save(out)


def delete_slides(out, numbers):
    """Remove slides <numbers> (1-based) from the existing deck; the other slides stay as
    they are. Remove their builders from SLIDES too, or --all brings them back."""
    prs = Presentation(out)
    ids = prs.slides._sldIdLst
    for old in [ids[n - 1] for n in sorted(set(numbers))]:
        prs.part.drop_rel(old.rId)
        ids.remove(old)
    prs.save(out)


def move_slide(out, source, target):
    """Move slide <source> to position <target> (1-based) in the existing deck; the slides
    themselves stay as they are. Reorder SLIDES the same way, or --all undoes the move."""
    prs = Presentation(out)
    ids = prs.slides._sldIdLst
    moved = ids[source - 1]
    ids.remove(moved)
    ids.insert(target - 1, moved)
    prs.save(out)


def build_all(out, slides):
    prs = Presentation()
    prs.slide_width, prs.slide_height = Emu(12192000), Inches(7.5)  # exact 16:9
    for build in slides:
        build(prs)
    prs.save(out)


def run(script, slides, doc):
    """Entry point of a deck's build.py: run(__file__, SLIDES, __doc__)."""
    out = deck_path(script)
    parser = argparse.ArgumentParser(description=doc,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--slide", type=int,
                        help="rebuild only this slide (1-based) in the existing deck")
    parser.add_argument("--insert", type=int,
                        help="add new slide at this position (1-based) to the existing deck")
    parser.add_argument("--delete", type=int, nargs="+", metavar="N",
                        help="remove these slides (1-based) from the existing deck")
    parser.add_argument("--move", type=int, nargs=2, metavar=("FROM", "TO"),
                        help="move slide FROM to position TO (1-based) in the existing deck")
    parser.add_argument("--all", action="store_true",
                        help="rebuild the whole deck; overwrites manual edits in every slide")
    parser.add_argument("--preview", type=Path,
                        help=f"build the whole deck into this file; {out.name} is not touched")
    args = parser.parse_args()
    if args.preview:
        build_all(args.preview, slides)
        print(f"Saved {args.preview}")
        return
    if args.slide:
        backup(out)
        replace_slide(out, slides, args.slide)
    elif args.insert:
        backup(out)
        insert_slide(out, slides, args.insert)
    elif args.delete:
        backup(out)
        delete_slides(out, args.delete)
    elif args.move:
        backup(out)
        move_slide(out, *args.move)
    elif args.all or not out.exists():
        backup(out)
        build_all(out, slides)
    else:
        parser.error(f"{out.name} exists; use --slide N or --all (overwrites manual edits)")
    print(f"Saved {out}")
