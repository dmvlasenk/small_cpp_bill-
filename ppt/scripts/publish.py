"""Copy the decks ppt/projects/<deck>/<deck>.pptx into another folder.

The copies keep the deck's file name and overwrite older copies there.
Without --deck every deck is copied.
"""

import argparse
import shutil
import sys
from pathlib import Path

PROJECTS = Path(__file__).resolve().parent.parent / "projects"


def main():
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("dest", type=Path, help="folder to copy the decks into (must exist)")
    parser.add_argument("--deck", nargs="+", metavar="NAME",
                        help="copy only these decks (folder names in ppt/projects/)")
    args = parser.parse_args()

    if not args.dest.is_dir():
        parser.error(f"{args.dest} is not a folder")

    names = args.deck or sorted(p.name for p in PROJECTS.iterdir() if p.is_dir())
    failed = False
    for name in names:
        src = PROJECTS / name / f"{name}.pptx"
        if not src.exists():
            print(f"Skipped {name}: {src} does not exist")
            failed = failed or bool(args.deck)
            continue
        dst = args.dest / src.name
        try:
            shutil.copy2(src, dst)
        except PermissionError:
            print(f"Not copied {name}: {dst} is locked (open in PowerPoint?)")
            failed = True
            continue
        print(f"Copied {src.name} -> {dst}")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
