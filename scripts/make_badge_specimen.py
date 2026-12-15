#!/usr/bin/env python3
"""Render the badge glyphs at 12.5 px and 4x from the built Regular.

The split squares are drawn from their half glyphs so the two colours show.
The light-theme pair is shown on a light swatch, the dark-theme pair on the
dark card. The examples set a sentex icon before each formula.
"""

import sys
from pathlib import Path

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.ttLib import TTFont

import make_specimens as specimens
from fontdata import BADGES, SPLITS

ROOT = Path(__file__).resolve().parent.parent
FONT = ROOT / "build/OTF/VaeliiMono-Regular.otf"
OUT = ROOT / "docs/badge-specimen.svg"

GLYPHS = [name for name, _codepoint in BADGES]
DARK = ("#5d9cec", "#ac92ec")
LIGHT = ("#1661c0", "#4b20b6")
BG = "#0c0d11"
TEXT = "#e7e9f0"
MUTED = "#9aa1b4"
SWATCH = "#f4f5f8"
W = 1000
H = 440
CELL = 1200

EXAMPLES = [
    (
        "badge_circle",
        ("#ffce54",),
        "(parentOf AdaEx BenEx) ∈ CxKinship",
    ),
    (
        "badge_square",
        ("#5d9cec",),
        "(implies (organism ?x) (alive ?x)) ∈ CxBiology",
    ),
    (
        "badge_diamond",
        ("#e7e9f0",),
        "(exceptWhen (dead ?var0) (implies (organism ?x) (alive ?x))) ∈ CxBiology",
    ),
]


def path_for(glyph_set, name):
    pen = SVGPathPen(glyph_set)
    glyph_set[name].draw(pen)
    return pen.getCommands()


def draw_glyph(parts, glyph_set, name, x, baseline, size, color, colors=None):
    scale = size / 1000
    transform = f"translate({x:.2f},{baseline:.2f}) scale({scale:.6f},{-scale:.6f})"
    if colors is not None:
        left, right = SPLITS[name]
        for half, fill in zip((left, right), colors):
            parts.append(
                f'<path transform="{transform}" d="{path_for(glyph_set, half)}" '
                f'fill="{fill}" fill-rule="nonzero"/>'
            )
    else:
        parts.append(
            f'<path transform="{transform}" d="{path_for(glyph_set, name)}" '
            f'fill="{color}" fill-rule="nonzero"/>'
        )


def label(parts, x, y, text, size=11, fill=MUTED):
    parts.append(
        f'<text x="{x}" y="{y}" font-family="ui-sans-serif, -apple-system, '
        f'Segoe UI, sans-serif" font-size="{size}" fill="{fill}">{text}</text>'
    )


def badge_rich(parts, glyph_set, badge, colors, formula, size, x, baseline, text_font):
    """Draw the sentex icon, then the formula in the browser's term colours."""
    color = colors[0] if len(colors) == 1 else TEXT
    draw_glyph(
        parts,
        glyph_set,
        badge,
        x,
        baseline,
        size,
        color,
        colors if len(colors) == 2 else None,
    )
    x += CELL * size / 1000
    parts.append(
        specimens.rich(text_font, formula, size, x, baseline, roles=specimens.SYMBOLIC)
    )


def main():
    if not FONT.is_file():
        print(f"missing {FONT}; build the fonts first", file=sys.stderr)
        return 1
    font = TTFont(FONT)
    glyph_set = font.getGlyphSet()
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" '
        f'viewBox="0 0 {W} {H}">',
        f'<rect width="{W}" height="{H}" fill="{BG}"/>',
    ]
    label(parts, 20, 22, "Vaelii Mono badge glyphs, U+E100-U+E10F", 12, TEXT)
    label(parts, 20, 40, "12.5 px")
    small = 12.5
    for i, name in enumerate(GLYPHS):
        x = 20 + i * CELL * small / 1000
        baseline = 52 + 278 * small / 1000
        draw_glyph(
            parts,
            glyph_set,
            name,
            x,
            baseline,
            small,
            TEXT,
            DARK if name in SPLITS else None,
        )
    label(parts, 20, 92, "50 px (4x), dark theme: #5d9cec / #ac92ec")
    big = 50
    for i, name in enumerate(GLYPHS):
        x = 20 + i * CELL * big / 1000
        baseline = 142 + 278 * big / 1000
        draw_glyph(
            parts,
            glyph_set,
            name,
            x,
            baseline,
            big,
            TEXT,
            DARK if name in SPLITS else None,
        )
    swatch_w = 4 * CELL * big / 1000 + 16
    parts.append(
        f'<rect x="20" y="186" width="{swatch_w:.2f}" height="70" rx="8" fill="{SWATCH}"/>'
    )
    label(parts, 20 + swatch_w + 14, 206, "light theme: #1661c0 / #4b20b6")
    label(parts, 20 + swatch_w + 14, 224, "the same three split squares, 50 px")
    for i, name in enumerate(SPLITS):
        x = 28 + i * CELL * big / 1000
        baseline = 221 + 278 * big / 1000
        draw_glyph(parts, glyph_set, name, x, baseline, big, TEXT, LIGHT)
    label(parts, 20, 292, "SENTEX ICONS · BEFORE THE FORMULA", 12, TEXT)
    text_font, text_tmp = specimens.monochrome(FONT)
    for index, (badge, colors, formula) in enumerate(EXAMPLES):
        badge_rich(
            parts,
            glyph_set,
            badge,
            colors,
            formula,
            20,
            24,
            330 + index * 38,
            text_font,
        )
    if text_tmp is not None:
        text_tmp.unlink()
    parts.append("</svg>")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("\n".join(parts), encoding="utf-8")
    print(OUT)
    return 0


if __name__ == "__main__":
    sys.exit(main())
