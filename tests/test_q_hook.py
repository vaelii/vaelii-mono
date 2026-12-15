#!/usr/bin/env python3
"""Check the hooked q, the cv18 stock q and the hook's clearance."""

import sys
from pathlib import Path

from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.recordingPen import RecordingPen
from fontTools.ttLib import TTFont

import fontset
import hbshape

ROOT = Path(__file__).resolve().parent.parent
SUFFIXES = ("u", ",", ")", "_", ".")


def bounds(font, name):
    glyph_set = font.getGlyphSet()
    pen = BoundsPen(glyph_set)
    glyph_set[name].draw(pen)
    if pen.bounds is None:
        raise ValueError(f"{name}: empty outline")
    return pen.bounds


def max_x_in_range(font, name, y_min, y_max):
    pen = RecordingPen()
    font.getGlyphSet()[name].draw(pen)
    xs = []
    for _operation, args in pen.value:
        for point in args:
            if isinstance(point, tuple) and len(point) == 2:
                x, y = point
                if y_min <= y <= y_max:
                    xs.append(x)
    return max(xs) if xs else None


def main():
    fonts = fontset.all_fonts()
    failures = []
    for path in fonts:
        font = TTFont(path)
        cmap = font.getBestCmap()
        typo_descent = font["OS/2"].sTypoDescender
        default = [glyph["g"] for glyph in hbshape.shape_json(path, "q")]
        alternate = [glyph["g"] for glyph in hbshape.shape_json(path, "q", features="cv18")]
        if default != ["q"]:
            failures.append((path.name, "default q", default))
        if alternate != ["q.alt"]:
            failures.append((path.name, "cv18 q", alternate))
        q_bounds = bounds(font, "q")
        alt_bounds = bounds(font, "q.alt")
        if not (q_bounds[1] < alt_bounds[1] and q_bounds[2] >= alt_bounds[2]):
            failures.append((path.name, "hook bounds", q_bounds, alt_bounds))
        if q_bounds[1] < typo_descent:
            failures.append((path.name, "below typo descent", q_bounds[1]))
        for suffix in SUFFIXES:
            text = "q" + suffix
            glyphs = hbshape.shape_json(path, text)
            names = [glyph["g"] for glyph in glyphs]
            total = sum(glyph["ax"] for glyph in glyphs)
            if names[0] != "q" or total != 1200:
                failures.append((path.name, text, names, total))
            next_name = cmap.get(ord(suffix))
            if next_name is None:
                failures.append((path.name, text, "no cmap"))
                continue
            next_bounds = bounds(font, next_name)
            q_max = max_x_in_range(font, "q", next_bounds[1], next_bounds[3])
            if q_max is not None and q_max >= 600 + next_bounds[0]:
                failures.append(
                    (path.name, text, "hook collision", q_max, next_bounds[0])
                )
    if failures:
        for failure in failures:
            print("FAIL", failure)
        return 1
    print(
        f"ok: hooked q and cv18 stock q x {len(fonts)} fonts; "
        f"no collision across {len(SUFFIXES)} suffixes"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
