#!/usr/bin/env python3
"""Render the kept math symbols against the stock Hasklig glyphs.

The stock column comes from the installed Hasklig Regular, the Hasklig face
derived from Source Code Pro. Set `HASKLIG_FONT` to its path; it defaults to
`~/Library/Fonts/Hasklig-Regular.otf`. Both columns align on the font's math
axis, so the stock column shows the shape the custom set replaces and the
cells with no stock glyph stay empty.
"""

import os
import subprocess
import sys
import unicodedata
from pathlib import Path

from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.ttLib import TTFont

import gen_math

ROOT = Path(__file__).resolve().parent.parent
OURS = ROOT / "build/OTF/VaeliiMono-Regular.otf"
STOCK = Path(
    os.environ.get("HASKLIG_FONT")
    or Path.home() / "Library/Fonts/Hasklig-Regular.otf"
)
OUT = ROOT / "docs/math-symbols.svg"

BG = "#0c0d11"
SURFACE = "#161824"
BORDER = "#262a3b"
TEXT = "#e7e9f0"
MUTED = "#9aa1b4"
FAINT = "#6f7689"
ACCENT = "#a78bfa"
AXIS = "#2d3246"

COL_W = 200
LABEL_W = 270
HEAD = 150
ROW_H = 82
SANS = (
    "'Atkinson Hyperlegible Next', ui-sans-serif, system-ui, "
    "-apple-system, 'Segoe UI', sans-serif"
)


def num(value):
    text = f"{value:.2f}".rstrip("0").rstrip(".")
    return "0" if text in ("-0", "") else text


def xml_escape(text):
    return text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def axis_height(font, glyph_set, cmap):
    try:
        return font["MATH"].table.MathConstants.AxisHeight.Value
    except Exception:
        glyph = cmap.get(0x003D)
        if not glyph:
            return 250
        pen = BoundsPen(glyph_set)
        glyph_set[glyph].draw(pen)
        if not pen.bounds:
            return 250
        return (pen.bounds[1] + pen.bounds[3]) / 2


def glyph_svg(font, glyph_set, codepoint, cell_x, axis_y, axis, scale):
    cmap = font.getBestCmap() or {}
    name = cmap.get(codepoint)
    if not name:
        return (
            f'<text x="{num(cell_x)}" y="{num(axis_y + 4)}" fill="{FAINT}" '
            f'font-size="14" text-anchor="middle">-</text>'
        )
    bounds_pen = BoundsPen(glyph_set)
    glyph_set[name].draw(bounds_pen)
    if not bounds_pen.bounds:
        return ""
    x0, _y0, x1, _y1 = bounds_pen.bounds
    center_x = (x0 + x1) / 2
    path_pen = SVGPathPen(glyph_set)
    glyph_set[name].draw(path_pen)
    transform = (
        f"translate({num(cell_x)},{num(axis_y)}) scale({num(scale)},{num(-scale)}) "
        f"translate({num(-center_x)},{num(-axis)})"
    )
    return f'<path d="{path_pen.getCommands()}" transform="{transform}"/>'


def load(path):
    font = TTFont(str(path), lazy=True)
    glyph_set = font.getGlyphSet()
    cmap = font.getBestCmap() or {}
    axis = axis_height(font, glyph_set, cmap)
    scale = 1000 / font["head"].unitsPerEm
    return font, glyph_set, axis, scale


def main():
    for path in (OURS, STOCK):
        if not path.is_file():
            hint = (
                " (set HASKLIG_FONT to a stock Hasklig Regular)"
                if path == STOCK
                else ""
            )
            raise SystemExit(f"missing {path}{hint}")
    ours = load(OURS)
    stock = load(STOCK)
    columns = [("VAELII MONO", ours, True), ("STOCK HASKLIG", stock, False)]
    rows = [
        (codepoint, unicodedata.name(chr(codepoint), f"U+{codepoint:04X}"))
        for codepoint in gen_math.CATEGORIES[0][1]
    ]
    width = LABEL_W + COL_W * len(columns)
    height = HEAD + ROW_H * len(rows) + 40
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}" font-family="{SANS}">',
        f'<rect x="1" y="1" width="{width - 2}" height="{height - 2}" rx="18" '
        f'fill="{BG}" stroke="{BORDER}" stroke-width="2"/>',
        f'<text x="24" y="52" fill="{TEXT}" font-size="20" font-weight="600" '
        f'letter-spacing="2.5">MATH SYMBOLS</text>',
        f'<text x="24" y="76" fill="{FAINT}" font-size="11" letter-spacing="1.8">'
        f'VAELII MONO VS STOCK HASKLIG (SOURCE CODE PRO) · ALIGNED ON THE MATH AXIS'
        f"</text>",
    ]
    for index, (label, _font, _ours) in enumerate(columns):
        x = LABEL_W + index * COL_W
        if index == 0:
            parts.append(
                f'<rect x="{x}" y="96" width="{COL_W}" height="{height - 136}" '
                f'fill="{SURFACE}" opacity="0.55"/>'
            )
        parts.append(
            f'<text x="{num(x + COL_W / 2)}" y="122" fill="{ACCENT if index == 0 else MUTED}" '
            f'font-size="9" letter-spacing="1" text-anchor="middle">{label}</text>'
        )
    for row, (codepoint, label) in enumerate(rows):
        axis_y = HEAD + row * ROW_H + ROW_H / 2
        parts.append(
            f'<line x1="{LABEL_W}" y1="{num(axis_y)}" x2="{width - 24}" '
            f'y2="{num(axis_y)}" stroke="{AXIS}" stroke-width="1" stroke-dasharray="2 4"/>'
        )
        parts.append(
            f'<text x="24" y="{num(axis_y + 4)}" fill="{TEXT}" font-size="11">'
            f'{xml_escape(chr(codepoint))}&#160;&#160;{xml_escape(label)}</text>'
        )
        parts.append(
            f'<text x="24" y="{num(axis_y + 18)}" fill="{FAINT}" font-size="9">'
            f'U+{codepoint:04X}</text>'
        )
        for index, (_label, (font, glyph_set, axis, scale), _ours) in enumerate(columns):
            cell_x = LABEL_W + index * COL_W + COL_W / 2
            parts.append(
                f'<g fill="{TEXT}">'
                + glyph_svg(font, glyph_set, codepoint, cell_x, axis_y, axis, 0.08 * scale)
                + "</g>"
            )
    parts.append("</svg>")
    OUT.write_text("\n".join(parts), encoding="utf-8")
    png = OUT.with_suffix(".png")
    subprocess.run(
        ["rsvg-convert", "-w", str(width), "-o", str(png), str(OUT)],
        check=True,
    )
    print(f"{OUT} ({OUT.stat().st_size} bytes)")
    print(f"{png} ({png.stat().st_size} bytes)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
