#!/usr/bin/env python3
"""Render the stylistic-set and character-variant cards.

Each row shows the base characters and the same characters with the feature
enabled. The card uses the Roman Regular; the notes list the Italic
differences.
"""

import sys
from pathlib import Path

import make_specimens as specimens

ROOT = Path(__file__).resolve().parent.parent
ROMAN = ROOT / "build/OTF/VaeliiMono-Regular.otf"
OUT = ROOT / "docs"

SETS = [
    ("ss01", "hyphen and asterisk", "- *"),
    ("ss02", "simple a, cursive beta", "a β"),
    ("ss03", "simple g, cursive theta, Serbian be", "g θ б"),
    ("ss04", "serifed i and l", "i l"),
    ("ss05", "Sami Eng, cursive phi", "Ŋ φ"),
    ("ss06", "slashed dollar", "$"),
    ("ss07", "alternate numeral one", "1"),
]

VARIANTS = [
    ("cv01", "simple a", "a"),
    ("cv02", "simple g", "g"),
    ("cv04", "serifed i and l", "i l"),
    ("cv06", "Sami Eng", "Ŋ"),
    ("cv07", "cursive beta", "β"),
    ("cv08", "cursive theta", "θ"),
    ("cv09", "cursive phi", "φ"),
    ("cv10", "Serbian be", "б"),
    ("cv11", "Cyrillic breve", "c̆"),
    ("cv12", "slashed zero", "0"),
    ("cv14", "typographic hyphen", "-"),
    ("cv15", "typographic asterisk", "*"),
    ("cv16", "slashed dollar", "$"),
    ("cv17", "alternate numeral one", "1"),
    ("cv18", "stock q", "q"),
]


def render_card(font, rows, title, subtitle, meta, note, out_name, height):
    parts = [specimens.card_open(1000, height)]
    parts.append(specimens.header(title, subtitle, meta))
    parts.append(specimens.label("BASE", 430, 120, size=11, spacing=2))
    parts.append(specimens.label("ALTERNATE", 640, 120, size=11, spacing=2))
    for index, (tag, description, text) in enumerate(rows):
        baseline = 166 + index * 62
        parts.append(
            specimens.label(
                tag.upper(), 24, baseline, color=specimens.TEXT, size=13, spacing=1.5
            )
        )
        parts.append(
            specimens.label(description, 110, baseline, color=specimens.FAINT, size=12)
        )
        parts.append(
            specimens.run(font, text, 36, specimens.MUTED, "calt", 430, baseline)[0]
        )
        parts.append(
            f'<text x="590" y="{baseline}" fill="{specimens.FAINT}" '
            f'font-size="20">→</text>'
        )
        parts.append(
            specimens.run(
                font, text, 36, specimens.ACCENT, f"calt,{tag}", 640, baseline
            )[0]
        )
    parts.append(
        specimens.label(note, 24, height - 28, color=specimens.FAINT, size=11)
    )
    parts.append("</svg>")
    path = OUT / out_name
    path.write_text("".join(parts), encoding="utf-8")
    print(path)


def main():
    if not ROMAN.is_file():
        raise SystemExit(f"missing {ROMAN}; run make first")
    font, tmp = specimens.monochrome(ROMAN)
    try:
        OUT.mkdir(exist_ok=True)
        render_card(
            font,
            SETS,
            "VAELII MONO",
            "STYLISTIC SETS · BASE AND ALTERNATE",
            "ROMAN · SS01-SS07",
            "ITALIC: SS04 IS ABSENT; SS02, SS03 AND SS05 OMIT THE GREEK AND "
            "CYRILLIC ALTERNATES.",
            "stylistic-sets.svg",
            610,
        )
        render_card(
            font,
            VARIANTS,
            "VAELII MONO",
            "CHARACTER VARIANTS · BASE AND ALTERNATE",
            "ROMAN · CV01-CV18",
            "ITALIC: CV04, CV07, CV08, CV09, CV10 AND CV11 ARE ABSENT.",
            "character-variants.svg",
            1112,
        )
    finally:
        if tmp is not None:
            tmp.unlink()
    return 0


if __name__ == "__main__":
    sys.exit(main())
