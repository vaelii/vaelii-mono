#!/usr/bin/env python3
"""Compare combining-mark positioning in every static with the VF at its weight.

The static builds compiled per-weight mark sidecars, and some were stale: the
Regular's mark feature covered 394 base glyphs against 502 in the variable
font. `scripts/patch_static_gpos.py` copies the VF's GPOS and GDEF into each
static, so every base+mark sequence must shape identically in the two. The VF
keeps fractional GPOS values and HarfBuzz rounds them at shaping time; the
instancer rounds when it writes the static, so offsets may differ by one unit.
"""

import sys
from pathlib import Path

import fontset
from hbshape import shape_json

ROOT = Path(__file__).resolve().parent.parent
TOLERANCE = 1
CASES = [
    ("VaeliiMono-ExtraLight", "VaeliiMonoVariable-Roman-VF", 200),
    ("VaeliiMono-Light", "VaeliiMonoVariable-Roman-VF", 300),
    ("VaeliiMono-Regular", "VaeliiMonoVariable-Roman-VF", 400),
    ("VaeliiMono-Medium", "VaeliiMonoVariable-Roman-VF", 500),
    ("VaeliiMono-Semibold", "VaeliiMonoVariable-Roman-VF", 600),
    ("VaeliiMono-Bold", "VaeliiMonoVariable-Roman-VF", 700),
    ("VaeliiMono-Black", "VaeliiMonoVariable-Roman-VF", 900),
    ("VaeliiMono-ExtraLightIt", "VaeliiMonoVariable-Italic-VF", 200),
    ("VaeliiMono-LightIt", "VaeliiMonoVariable-Italic-VF", 300),
    ("VaeliiMono-It", "VaeliiMonoVariable-Italic-VF", 400),
    ("VaeliiMono-MediumIt", "VaeliiMonoVariable-Italic-VF", 500),
    ("VaeliiMono-SemiboldIt", "VaeliiMonoVariable-Italic-VF", 600),
    ("VaeliiMono-BoldIt", "VaeliiMonoVariable-Italic-VF", 700),
    ("VaeliiMono-BlackIt", "VaeliiMonoVariable-Italic-VF", 900),
]
# Bases the Regular's stale sidecar missed, above and below marks, and a
# mark-to-mark sequence.
TEXTS = [
    "\u0042\u0308",
    "\u004e\u0303",
    "\u004d\u0301",
    "\u0057\u0302",
    "e\u0301",
    "g\u0308",
    "m\u0303",
    "w\u0300",
    "\u00d8\u0301",
    "\u00e6\u0308",
    "\u00f0\u0301",
    "\u0042\u0327",
    "\u004e\u0327",
    "\u004d\u0327",
    "\u0057\u0327",
    "e\u0301\u0308",
]


def shaped(font, text, variations=None):
    return [
        (item["g"], item["ax"], item["dx"], item["dy"])
        for item in shape_json(font, text, variations=variations)
    ]


def matches(got, want):
    if len(got) != len(want):
        return False
    for left, right in zip(got, want):
        if left[0] != right[0] or left[1] != right[1]:
            return False
        if abs(left[2] - right[2]) > TOLERANCE:
            return False
        if abs(left[3] - right[3]) > TOLERANCE:
            return False
    return True


def main():
    fontset.all_fonts()
    failures = []
    checked = 0
    cache = {}
    for static_stem, vf_stem, weight in CASES:
        vf = ROOT / "build/VAR" / f"{vf_stem}.ttf"
        for directory, extension in (("OTF", "otf"), ("TTF", "ttf")):
            static = ROOT / "build" / directory / f"{static_stem}.{extension}"
            for text in TEXTS:
                key = (str(vf), weight, text)
                if key not in cache:
                    cache[key] = shaped(vf, text, variations=f"wght={weight}")
                want = cache[key]
                got = shaped(static, text)
                if not matches(got, want):
                    failures.append((static.name, text, got, want))
                checked += 1
    if failures:
        for failure in failures:
            print("FAIL", failure)
        return 1
    print(
        f"ok: {len(CASES)} static styles x 2 formats x {len(TEXTS)} mark "
        f"sequences ({checked} shapes); offsets match the VF"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
