#!/usr/bin/env python3
"""Add COLR/CPAL split colours to a built Vaelii Mono font.

The split squares are drawn as two half glyphs and a composite base. This
script gives each base two COLR v0 layers, one per half, and two CPAL
palettes: the dark-theme pair and the light-theme pair. A renderer that
supports COLR uses the layers; one that does not falls back to the
composite base outline in the text colour.

Usage: add_badge_colr.py <font> [<font> ...]
"""

import sys
from pathlib import Path

from fontTools.colorLib.builder import (
    ColorPaletteType,
    buildCOLR,
    buildCPAL,
)
from fontTools.ttLib import TTFont

from fontdata import SPLITS

# Palette 0 is the dark-theme pair (left --rb7, right --rb8); palette 1 is
# the light-theme pair.
PALETTES = [
    [(0x5D / 255, 0x9C / 255, 0xEC / 255, 1.0), (0xAC / 255, 0x92 / 255, 0xEC / 255, 1.0)],
    [(0x16 / 255, 0x61 / 255, 0xC0 / 255, 1.0), (0x4B / 255, 0x20 / 255, 0xB6 / 255, 1.0)],
]
PALETTE_TYPES = [
    ColorPaletteType.USABLE_WITH_DARK_BACKGROUND,
    ColorPaletteType.USABLE_WITH_LIGHT_BACKGROUND,
]


def add(path):
    font = TTFont(path)
    glyph_order = font.getGlyphOrder()
    for base, (left, right) in SPLITS.items():
        for name in (base, left, right):
            if name not in glyph_order:
                raise SystemExit(f"{path}: missing glyph {name}")
    color_glyphs = {
        base: [(left, 0), (right, 1)]
        for base, (left, right) in SPLITS.items()
    }
    font["COLR"] = buildCOLR(color_glyphs, version=0)
    font["CPAL"] = buildCPAL(PALETTES, paletteTypes=PALETTE_TYPES)
    # The variable fonts carry head/hhea bounds widened over the whole
    # variation space in rebase_vf.py; a save that recalculates them from the
    # default instance would undo that.
    font.recalcBBoxes = False
    font.save(path)
    print(f"{path}: COLR v0 + CPAL with {len(color_glyphs)} split glyphs")


def main(argv):
    if len(argv) < 2:
        print(__doc__.strip(), file=sys.stderr)
        return 2
    for argument in argv[1:]:
        path = Path(argument)
        if not path.is_file():
            print(f"not a file: {path}", file=sys.stderr)
            return 1
        add(path)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
