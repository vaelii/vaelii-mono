#!/usr/bin/env python3
"""Print the static style stems, read from the two static designspaces.

The Makefile and scripts/build.sh read the face list here instead of
carrying their own copy, so adding an instance to a designspace adds it to
the build. `--roman` and `--italic` select one family; no flag prints all
14 stems in designspace order.
"""

import argparse
import sys
from pathlib import Path

from fontTools.designspaceLib import DesignSpaceDocument

ROOT = Path(__file__).resolve().parent.parent
DESIGNSPACES = {
    "roman": ROOT / "sources/Roman/Masters/VaeliiMono.designspace",
    "italic": ROOT / "sources/Italic/Masters/VaeliiMono-Italic.designspace",
}


def stems(family):
    document = DesignSpaceDocument.fromfile(DESIGNSPACES[family])
    return [
        instance.postScriptFontName.split("-", 1)[1]
        for instance in document.instances
    ]


def main(argv):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--roman", action="store_true")
    parser.add_argument("--italic", action="store_true")
    args = parser.parse_args(argv)
    families = [
        family
        for family in ("roman", "italic")
        if (family == "roman" and args.roman)
        or (family == "italic" and args.italic)
        or not (args.roman or args.italic)
    ]
    print(" ".join(stem for family in families for stem in stems(family)))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
