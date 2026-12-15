#!/usr/bin/env python3
"""Check the 600-unit grid and that the hash forms do not ligate."""

import sys
from pathlib import Path

import fontset
import hbshape

ROOT = Path(__file__).resolve().parent.parent
EXPRESSION = (
    "(implies (and (parentOf ?x ?y) (parentOf ?y ?z)) "
    "(grandparentOf ?x ?z))"
)
GLOSSARY = "¬ ∃ ∧ ∘ ⇒ − ⊆ ∈"
HASH_FORMS = {
    "#?": ["numbersign", "question"],
    "#'": ["numbersign", "quotesingle"],
    "#_": ["numbersign", "underscore"],
}


def main():
    fonts = fontset.all_fonts()
    failures = []
    for font in fonts:
        for text in (EXPRESSION, GLOSSARY):
            glyphs = hbshape.shape_json(font, text, features="calt")
            if any(glyph["g"] == ".notdef" for glyph in glyphs):
                failures.append((font.name, "notdef", text))
            total = sum(glyph["ax"] for glyph in glyphs)
            if total != len(text) * 600:
                failures.append((font.name, "advance", total, len(text) * 600))
            if len(glyphs) != len(text):
                failures.append((font.name, "glyphs", len(glyphs), len(text)))
            if any(glyph["dx"] or glyph["dy"] for glyph in glyphs):
                failures.append((font.name, "offset", text))
        for text, expected in HASH_FORMS.items():
            glyphs = hbshape.shape_json(font, text, features="calt")
            names = [glyph["g"] for glyph in glyphs]
            if names != expected:
                failures.append((font.name, text, names, expected))
            if sum(glyph["ax"] for glyph in glyphs) != 1200:
                failures.append((font.name, text, "advance"))
            small = hbshape.shape_json(font, text, features="calt", size=11)
            small_names = [glyph["g"] for glyph in small]
            if small_names != expected:
                failures.append((font.name, text, "11px", small_names, expected))
            small_advance = sum(glyph["ax"] for glyph in small)
            if abs(small_advance - 13.2) > 1:
                failures.append((font.name, text, "11px advance", small_advance))
    if failures:
        for failure in failures:
            print("FAIL", failure)
        return 1
    print(
        f"ok: grid and hash forms x {len(fonts)} fonts; "
        f"{len(HASH_FORMS)} hash forms stay two glyphs"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
