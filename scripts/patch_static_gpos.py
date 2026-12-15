#!/usr/bin/env python3
"""Replace each static's GPOS and GDEF with the variable font's at its weight.

fontmake compiles every static from its own instance UFO and its own mark
sidecars, and those sidecars are stale at some weights: the Regular's mark
feature covers 394 base glyphs against 502 in ExtraLight, Black and the
variable font. The variable build compiles one mark feature from the
ExtraLight master with variable anchors, so instancing it at a weight yields
complete coverage and the interpolated anchors. Copying the instanced GPOS
and GDEF into the matching static keeps the mark lookups and the GDEF
classes consistent. The script runs after the variable build and before the
COLR pass, so the woff2 files carry the patched tables.
"""

import copy
import sys
from pathlib import Path

from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

from fontdata import WEIGHTS as WEIGHT_ROWS

ROOT = Path(__file__).resolve().parent.parent
OTF = ROOT / "build/OTF"
TTF = ROOT / "build/TTF"
VAR = ROOT / "build/VAR"

WEIGHTS = {name: nominal for nominal, _, _, _, name in WEIGHT_ROWS}


def style_weight(stem):
    suffix = stem.split("-", 1)[1]
    base = suffix[:-2] if suffix.endswith("It") else suffix
    return WEIGHTS[base or "Regular"]


def vf_path(stem):
    style = "Italic" if stem.endswith("It") else "Roman"
    return VAR / f"VaeliiMonoVariable-{style}-VF.ttf"


def main():
    paths = sorted(OTF.glob("*.otf")) + sorted(TTF.glob("*.ttf"))
    if not paths:
        raise SystemExit("no static fonts in build/; run make")
    instanced = {}
    for path in paths:
        stem = path.stem
        source_path = vf_path(stem)
        weight = style_weight(stem)
        key = (source_path, weight)
        if key not in instanced:
            font = TTFont(source_path)
            instantiateVariableFont(font, {"wght": weight}, inplace=True)
            instanced[key] = font
        source = instanced[key]
        font = TTFont(path)
        if font.getGlyphOrder() != source.getGlyphOrder():
            raise SystemExit(f"{path}: glyph order differs from {source_path.name}")
        font["GPOS"] = copy.deepcopy(source["GPOS"])
        font["GDEF"] = copy.deepcopy(source["GDEF"])
        # Keep the static's own head and hhea; only GPOS and GDEF change.
        font.recalcBBoxes = False
        font.save(path)
    print(
        f"patched GPOS and GDEF in {len(paths)} statics from "
        f"{len(instanced)} VF instances"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
