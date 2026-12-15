#!/usr/bin/env python3
"""Shape the Vaelii math symbols and check their advance and optical center."""

import subprocess
import sys
from pathlib import Path

from fontTools.pens.boundsPen import BoundsPen
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

import fontset
import hbshape

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import gen_math

SIZES = (None, 11, 13, 16)
AXIS = 330

# Character, expected glyph name, tolerance in font units.
SYMBOLS = [
    ("¬", "logicalnot", 10, 330),
    ("∃", "uni2203", 10, 330),
    ("∧", "uni2227", 10, 330),
    ("∘", "uni2218", 10, 330),
    ("⇒", "uni21D2", 10, 330),
    ("−", "minus", 10, 330),
    ("⊆", "uni2286", 25, 330),
    ("∈", "uni2208", 10, 330),
    ("∀", "uni2200", 10, 330),
    ("∅", "uni2205", 10, 330),
    ("≠", "uni2260", 10, 330),
    ("⊂", "uni2282", 10, 330),
]

ALL_CODEPOINTS = sorted(
    {codepoint for _name, codepoints in gen_math.CATEGORIES for codepoint in codepoints}
)


def center_y(font, name):
    glyph_set = font.getGlyphSet()
    pen = BoundsPen(glyph_set)
    glyph_set[name].draw(pen)
    if pen.bounds is None:
        raise ValueError(f"{name}: empty outline")
    return (pen.bounds[1] + pen.bounds[3]) / 2


def check_font(path, failures):
    font = TTFont(path)
    cmap = font.getBestCmap()
    for char, expected, tolerance, build in SYMBOLS:
        name = cmap.get(ord(char))
        if name != expected:
            failures.append((path.name, char, "cmap", name, expected))
            continue
        for size in SIZES:
            try:
                items = hbshape.shape(path, char, size=size)
            except (subprocess.CalledProcessError, ValueError) as error:
                failures.append((path.name, char, size, str(error)))
                continue
            names = [item[0] for item in items]
            total = sum(item[1] for item in items)
            if names != [expected]:
                failures.append((path.name, char, size, names))
            if size is None and total != 600:
                failures.append((path.name, char, "advance", total))
        center = center_y(font, name)
        if abs(center - build) > tolerance:
            failures.append((path.name, char, "center", center, build, tolerance))

    for codepoint in ALL_CODEPOINTS:
        char = chr(codepoint)
        name = cmap.get(codepoint)
        if name is None:
            failures.append((path.name, char, "cmap", name))
            continue
        try:
            items = hbshape.shape(path, char)
        except (subprocess.CalledProcessError, ValueError) as error:
            failures.append((path.name, char, "shape", str(error)))
            continue
        if len(items) != 1 or items[0][0] == ".notdef" or items[0][1] != 600:
            failures.append((path.name, char, "symbol", items))

    if path.suffix == ".ttf" and "fvar" in font:
        for weight in (200, 900):
            instance = instantiateVariableFont(font, {"wght": weight})
            for char, expected, tolerance, build in SYMBOLS:
                center = center_y(instance, expected)
                if abs(center - build) > tolerance:
                    failures.append(
                        (
                            path.name,
                            char,
                            f"wght={weight}",
                            "center",
                            center,
                            build,
                            tolerance,
                        )
                    )


def main():
    fonts = fontset.all_fonts()
    failures = []
    for font in fonts:
        check_font(font, failures)
    if failures:
        for failure in failures:
            print("FAIL", failure)
        return 1
    print(
        f"ok: {len(SYMBOLS)} symbols x {len(fonts)} fonts x {len(SIZES)} sizes; "
        f"{len(ALL_CODEPOINTS)} codepoints at 600 units; optical centers within "
        f"tolerance"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
