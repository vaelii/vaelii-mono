#!/usr/bin/env python3
"""Compare each variable font with the static faces at every weight.

The VF and the statics are built through different pipelines: the VF keeps
composites and overlapping contours, the statics decompose and remove
overlaps. The advances must match exactly; the bounds may differ by the
quadratic conversion, so they are compared within a small tolerance.
"""

import sys
from pathlib import Path

from fontTools.pens.boundsPen import BoundsPen
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

import fontset

ROOT = Path(__file__).resolve().parent.parent
TOLERANCE = 2
CASES = [
    ("VaeliiMonoVariable-Roman-VF.ttf", 200, "VaeliiMono-ExtraLight.otf"),
    ("VaeliiMonoVariable-Roman-VF.ttf", 300, "VaeliiMono-Light.otf"),
    ("VaeliiMonoVariable-Roman-VF.ttf", 400, "VaeliiMono-Regular.otf"),
    ("VaeliiMonoVariable-Roman-VF.ttf", 500, "VaeliiMono-Medium.otf"),
    ("VaeliiMonoVariable-Roman-VF.ttf", 600, "VaeliiMono-Semibold.otf"),
    ("VaeliiMonoVariable-Roman-VF.ttf", 700, "VaeliiMono-Bold.otf"),
    ("VaeliiMonoVariable-Roman-VF.ttf", 900, "VaeliiMono-Black.otf"),
    ("VaeliiMonoVariable-Italic-VF.ttf", 200, "VaeliiMono-ExtraLightIt.otf"),
    ("VaeliiMonoVariable-Italic-VF.ttf", 300, "VaeliiMono-LightIt.otf"),
    ("VaeliiMonoVariable-Italic-VF.ttf", 400, "VaeliiMono-It.otf"),
    ("VaeliiMonoVariable-Italic-VF.ttf", 500, "VaeliiMono-MediumIt.otf"),
    ("VaeliiMonoVariable-Italic-VF.ttf", 600, "VaeliiMono-SemiboldIt.otf"),
    ("VaeliiMonoVariable-Italic-VF.ttf", 700, "VaeliiMono-BoldIt.otf"),
    ("VaeliiMonoVariable-Italic-VF.ttf", 900, "VaeliiMono-BlackIt.otf"),
]


def bounds(font, name):
    glyph_set = font.getGlyphSet()
    pen = BoundsPen(glyph_set)
    glyph_set[name].draw(pen)
    return pen.bounds


def main():
    fontset.all_fonts()
    failures = []
    checked = 0
    for vf_name, weight, static_name in CASES:
        vf = TTFont(ROOT / "build/VAR" / vf_name)
        instantiateVariableFont(vf, {"wght": weight}, inplace=True)
        static = TTFont(ROOT / "build/OTF" / static_name)
        label = f"{vf_name} at {weight} vs {static_name}"
        if vf.getGlyphOrder() != static.getGlyphOrder():
            failures.append((label, "glyph order"))
            continue
        for name in vf.getGlyphOrder():
            vf_advance = vf["hmtx"][name][0]
            static_advance = static["hmtx"][name][0]
            if vf_advance != static_advance:
                failures.append((label, name, "advance", vf_advance, static_advance))
            vf_bounds = bounds(vf, name)
            static_bounds = bounds(static, name)
            if (vf_bounds is None) != (static_bounds is None):
                failures.append((label, name, "bounds presence", vf_bounds, static_bounds))
                continue
            if vf_bounds is None:
                continue
            difference = max(
                abs(left - right) for left, right in zip(vf_bounds, static_bounds)
            )
            if difference > TOLERANCE:
                failures.append((label, name, "bounds", vf_bounds, static_bounds))
            checked += 1
    if failures:
        for failure in failures:
            print("FAIL", failure)
        return 1
    print(
        f"ok: {len(CASES)} VF/static pairs x {checked // len(CASES)} glyphs; "
        f"advances exact, bounds within {TOLERANCE} units"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
