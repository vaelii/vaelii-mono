#!/usr/bin/env python3
"""Check the PUA badge glyphs and the COLR/CPAL split layers."""

import subprocess
import sys
from pathlib import Path

from fontTools.pens.boundsPen import BoundsPen
from fontTools.ttLib import TTFont

import fontset
import hbshape

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

from fontdata import BADGES, SPLITS

ADVANCE = 1200
INK = (300, -22, 900, 578)
CENTER = 278


def check_colr(font, label, failures):
    if "COLR" not in font or "CPAL" not in font:
        failures.append((label, "COLR/CPAL missing"))
        return
    colr = font["COLR"]
    cpal = font["CPAL"]
    if colr.version != 0:
        failures.append((label, "COLR version", colr.version))
        return
    for base, halves in SPLITS.items():
        layers = colr.ColorLayers.get(base)
        if layers is None:
            failures.append((label, "COLR base", base))
            continue
        got = [(layer.name, layer.colorID) for layer in layers]
        expected = [(halves[0], 0), (halves[1], 1)]
        if got != expected:
            failures.append((label, "COLR layers", base, got))
    if len(cpal.palettes) != 2:
        failures.append((label, "CPAL palettes", len(cpal.palettes)))
    if list(cpal.paletteTypes) != [2, 1]:
        failures.append((label, "CPAL types", list(cpal.paletteTypes)))


def check_font(path, failures):
    font = TTFont(path)
    cmap = font.getBestCmap()
    glyph_set = font.getGlyphSet()
    for name, codepoint in BADGES:
        if cmap.get(codepoint) != name:
            failures.append((path.name, f"U+{codepoint:04X}", "cmap", cmap.get(codepoint), name))
            continue
        try:
            items = hbshape.shape(path, chr(codepoint))
        except (subprocess.CalledProcessError, ValueError) as error:
            failures.append((path.name, name, "shape", str(error)))
            continue
        if items != [(name, ADVANCE)]:
            failures.append((path.name, name, "shape", items))
        pen = BoundsPen(glyph_set)
        glyph_set[name].draw(pen)
        if pen.bounds is None:
            failures.append((path.name, name, "empty outline"))
            continue
        bounds = tuple(round(value, 2) for value in pen.bounds)
        if bounds != INK:
            failures.append((path.name, name, "bounds", bounds, INK))
        center = (pen.bounds[1] + pen.bounds[3]) / 2
        if abs(center - CENTER) > 0.5:
            failures.append((path.name, name, "center", center, CENTER))
    check_colr(font, path.name, failures)


def main():
    fonts = fontset.all_fonts()
    failures = []
    if len(BADGES) != 16 or len(SPLITS) != 4:
        failures.append(("badge counts", len(BADGES), len(SPLITS), (16, 4)))
    for font in fonts:
        check_font(font, failures)
    if failures:
        for failure in failures:
            print("FAIL", failure)
        return 1
    print(
        f"ok: {len(BADGES)} badge glyphs x {len(fonts)} fonts; "
        f"advance {ADVANCE}, ink {INK}, center {CENTER}"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
