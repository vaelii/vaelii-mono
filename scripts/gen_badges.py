#!/usr/bin/env python3
"""Draw the Vaelii browser badge glyphs into the four extreme masters.

The badge glyphs are 1200 units wide, with 600 units of ink centred in
the advance at y=278, the midpoint of the parentheses. The split squares
are built as two half glyphs and a composite base; scripts/add_badge_colr.py
turns the halves into COLR/CPAL layers after the font is built.
"""

import math
import sys
from pathlib import Path

import gen_symbols as gs
from fontdata import BADGES, MASTER_PATHS, SPLITS

BASE = Path(__file__).resolve().parent.parent
ADVANCE = 1200
CX = 600
CY = 278
HALF = 300
RADIUS = 48
RING = 100
BAR = (360, 241, 840, 315)
DOT_RADIUS = 77.5
KAPPA = 0.5522847498307936

MASTERS = MASTER_PATHS


def fmt(value):
    text = f"{value:.3f}".rstrip("0").rstrip(".")
    return "0" if text in ("-0", "") else text


def point(x, y, kind="line"):
    return (x, y, kind)


def circle(cx, cy, radius, clockwise=False):
    k = KAPPA * radius
    if not clockwise:
        points = [
            point(cx, cy - radius, "curve"),
            (cx + k, cy - radius, ""),
            (cx + radius, cy - k, ""),
            point(cx + radius, cy, "curve"),
            (cx + radius, cy + k, ""),
            (cx + k, cy + radius, ""),
            point(cx, cy + radius, "curve"),
            (cx - k, cy + radius, ""),
            (cx - radius, cy + k, ""),
            point(cx - radius, cy, "curve"),
            (cx - radius, cy - k, ""),
            (cx - k, cy - radius, ""),
        ]
    else:
        points = [
            point(cx, cy - radius, "curve"),
            (cx - k, cy - radius, ""),
            (cx - radius, cy - k, ""),
            point(cx - radius, cy, "curve"),
            (cx - radius, cy + k, ""),
            (cx - k, cy + radius, ""),
            point(cx, cy + radius, "curve"),
            (cx + k, cy + radius, ""),
            (cx + radius, cy + k, ""),
            point(cx + radius, cy, "curve"),
            (cx + radius, cy - k, ""),
            (cx + k, cy - radius, ""),
        ]
    return points


def ring(cx, cy, radius, stroke):
    return [circle(cx, cy, radius), circle(cx, cy, radius - stroke, True)]


def arc_controls(cx, cy, radius, start, end):
    step = end - start
    alpha = 4 / 3 * math.tan(step / 4)
    c1 = (
        cx + radius * (math.cos(start) - alpha * math.sin(start)),
        cy + radius * (math.sin(start) + alpha * math.cos(start)),
    )
    c2 = (
        cx + radius * (math.cos(end) + alpha * math.sin(end)),
        cy + radius * (math.sin(end) - alpha * math.cos(end)),
    )
    p3 = (
        cx + radius * math.cos(end),
        cy + radius * math.sin(end),
    )
    return c1, c2, p3


def rounded_rect(x0, y0, x1, y1, radius, clockwise=False):
    if not clockwise:
        points = [point(x0 + radius, y0, "curve"), point(x1 - radius, y0)]
        c1, c2, p3 = arc_controls(x1 - radius, y0 + radius, radius, -math.pi / 2, 0)
        points += [(c1[0], c1[1], ""), (c2[0], c2[1], ""), point(p3[0], p3[1], "curve")]
        points.append(point(x1, y1 - radius))
        c1, c2, p3 = arc_controls(x1 - radius, y1 - radius, radius, 0, math.pi / 2)
        points += [(c1[0], c1[1], ""), (c2[0], c2[1], ""), point(p3[0], p3[1], "curve")]
        points.append(point(x0 + radius, y1))
        c1, c2, p3 = arc_controls(x0 + radius, y1 - radius, radius, math.pi / 2, math.pi)
        points += [(c1[0], c1[1], ""), (c2[0], c2[1], ""), point(p3[0], p3[1], "curve")]
        points.append(point(x0, y0 + radius))
        c1, c2, _p3 = arc_controls(x0 + radius, y0 + radius, radius, math.pi, 3 * math.pi / 2)
        points += [(c1[0], c1[1], ""), (c2[0], c2[1], "")]
        return points
    points = [point(x0 + radius, y0)]
    c1, c2, p3 = arc_controls(x0 + radius, y0 + radius, radius, 3 * math.pi / 2, math.pi)
    points += [(c1[0], c1[1], ""), (c2[0], c2[1], ""), point(p3[0], p3[1], "curve")]
    points.append(point(x0, y1 - radius))
    c1, c2, p3 = arc_controls(x0 + radius, y1 - radius, radius, math.pi, math.pi / 2)
    points += [(c1[0], c1[1], ""), (c2[0], c2[1], ""), point(p3[0], p3[1], "curve")]
    points.append(point(x1 - radius, y1))
    c1, c2, p3 = arc_controls(x1 - radius, y1 - radius, radius, math.pi / 2, 0)
    points += [(c1[0], c1[1], ""), (c2[0], c2[1], ""), point(p3[0], p3[1], "curve")]
    points.append(point(x1, y0 + radius))
    c1, c2, p3 = arc_controls(x1 - radius, y0 + radius, radius, 0, -math.pi / 2)
    points += [(c1[0], c1[1], ""), (c2[0], c2[1], ""), point(p3[0], p3[1], "curve")]
    return points


def diamond(cx, cy, half, clockwise=False):
    if not clockwise:
        return [point(cx, cy + half), point(cx - half, cy), point(cx, cy - half), point(cx + half, cy)]
    return [point(cx, cy + half), point(cx + half, cy), point(cx, cy - half), point(cx - half, cy)]


def rect(x0, y0, x1, y1, clockwise=False):
    points = [point(x0, y0), point(x1, y0), point(x1, y1), point(x0, y1)]
    return list(reversed(points)) if clockwise else points


def square_outline():
    return rounded_rect(CX - HALF, CY - HALF, CX + HALF, CY + HALF, RADIUS)


def square_ring():
    return [
        rounded_rect(CX - HALF, CY - HALF, CX + HALF, CY + HALF, RADIUS),
        rounded_rect(CX - 200, CY - 200, CX + 200, CY + 200, RADIUS, True),
    ]


def split_left(inner=None, dot=False):
    x0, x1 = CX - HALF, CX
    y0, y1 = CY - HALF, CY + HALF
    points = [
        point(x1, y0),
        point(x1, y1),
        point(x0 + RADIUS, y1),
    ]
    c1, c2, p3 = arc_controls(x0 + RADIUS, y1 - RADIUS, RADIUS, math.pi / 2, math.pi)
    points += [(c1[0], c1[1], ""), (c2[0], c2[1], ""), point(p3[0], p3[1], "curve")]
    points.append(point(x0, y0 + RADIUS))
    c1, c2, p3 = arc_controls(x0 + RADIUS, y0 + RADIUS, RADIUS, math.pi, 3 * math.pi / 2)
    points += [(c1[0], c1[1], ""), (c2[0], c2[1], ""), point(p3[0], p3[1], "curve")]
    return [points, inner] if inner else [points]


def split_right(inner=None, dot=False):
    x0, x1 = CX, CX + HALF
    y0, y1 = CY - HALF, CY + HALF
    points = [
        point(x0, y0),
        point(x1 - RADIUS, y0),
    ]
    c1, c2, p3 = arc_controls(x1 - RADIUS, y0 + RADIUS, RADIUS, -math.pi / 2, 0)
    points += [(c1[0], c1[1], ""), (c2[0], c2[1], ""), point(p3[0], p3[1], "curve")]
    points.append(point(x1, y1 - RADIUS))
    c1, c2, p3 = arc_controls(x1 - RADIUS, y1 - RADIUS, RADIUS, 0, math.pi / 2)
    points += [(c1[0], c1[1], ""), (c2[0], c2[1], ""), point(p3[0], p3[1], "curve")]
    points.append(point(x0, y1))
    return [points, inner] if inner else [points]


def inner_left_half():
    """The left half of the inner square, clockwise so it cuts a hole."""
    x0, x1 = CX - 200, CX
    y0, y1 = CY - 200, CY + 200
    points = [point(x1, y0), point(x0 + RADIUS, y0)]
    c1, c2, p3 = arc_controls(x0 + RADIUS, y0 + RADIUS, RADIUS, -math.pi / 2, -math.pi)
    points += [(c1[0], c1[1], ""), (c2[0], c2[1], ""), point(p3[0], p3[1], "curve")]
    points.append(point(x0, y1 - RADIUS))
    c1, c2, p3 = arc_controls(x0 + RADIUS, y1 - RADIUS, RADIUS, math.pi, math.pi / 2)
    points += [(c1[0], c1[1], ""), (c2[0], c2[1], ""), point(p3[0], p3[1], "curve")]
    points.append(point(x1, y1))
    return points


def inner_right_half():
    """The right half of the inner square, clockwise so it cuts a hole."""
    x0, x1 = CX, CX + 200
    y0, y1 = CY - 200, CY + 200
    points = [point(x0, y0), point(x0, y1), point(x1 - RADIUS, y1)]
    c1, c2, p3 = arc_controls(x1 - RADIUS, y1 - RADIUS, RADIUS, math.pi / 2, 0)
    points += [(c1[0], c1[1], ""), (c2[0], c2[1], ""), point(p3[0], p3[1], "curve")]
    points.append(point(x1, y0 + RADIUS))
    c1, c2, p3 = arc_controls(x1 - RADIUS, y0 + RADIUS, RADIUS, 0, -math.pi / 2)
    points += [(c1[0], c1[1], ""), (c2[0], c2[1], ""), point(p3[0], p3[1], "curve")]
    return points


def half_dot_left():
    """The left half of the dot, clockwise so it cuts a hole."""
    points = [point(CX, CY + DOT_RADIUS, "curve"), point(CX, CY - DOT_RADIUS)]
    c1, c2, _p3 = arc_controls(CX, CY, DOT_RADIUS, 3 * math.pi / 2, math.pi / 2)
    points += [(c1[0], c1[1], ""), (c2[0], c2[1], "")]
    return points


def half_dot_right():
    """The right half of the dot, clockwise so it cuts a hole."""
    points = [point(CX, CY - DOT_RADIUS, "curve"), point(CX, CY + DOT_RADIUS)]
    c1, c2, _p3 = arc_controls(CX, CY, DOT_RADIUS, math.pi / 2, -math.pi / 2)
    points += [(c1[0], c1[1], ""), (c2[0], c2[1], "")]
    return points


def half_dot_left_fill():
    """The left half of the dot, counter-clockwise so it fills the ring's hole."""
    c1, c2, _p3 = arc_controls(CX, CY, DOT_RADIUS, math.pi / 2, 3 * math.pi / 2)
    return [
        point(CX, CY + DOT_RADIUS, "line"),
        (c1[0], c1[1], ""),
        (c2[0], c2[1], ""),
        point(CX, CY - DOT_RADIUS, "curve"),
    ]


def half_dot_right_fill():
    """The right half of the dot, counter-clockwise so it fills the ring's hole."""
    c1, c2, _p3 = arc_controls(CX, CY, DOT_RADIUS, math.pi / 2, -math.pi / 2)
    return [
        point(CX, CY + DOT_RADIUS, "line"),
        (c1[0], c1[1], ""),
        (c2[0], c2[1], ""),
        point(CX, CY - DOT_RADIUS, "curve"),
    ]


def glyphs():
    bar = rect(*BAR, clockwise=True)
    bar_fill = rect(*BAR)
    dot = circle(CX, CY, DOT_RADIUS, True)
    dot_fill = circle(CX, CY, DOT_RADIUS)
    out = {
        "badge_circle": [circle(CX, CY, HALF)],
        "badge_circle_open": ring(CX, CY, HALF, RING),
        "badge_square": [square_outline()],
        "badge_square_open": square_ring(),
        "badge_diamond": [diamond(CX, CY, HALF)],
        "badge_diamond_open": [diamond(CX, CY, HALF), diamond(CX, CY, HALF - 100, True)],
        "badge_circle_bar": [circle(CX, CY, HALF), bar],
        "badge_circle_bar_open": ring(CX, CY, HALF, RING) + [bar_fill],
        "badge_diamond_bar": [diamond(CX, CY, HALF), bar],
        "badge_diamond_bar_open": [
            diamond(CX, CY, HALF),
            diamond(CX, CY, HALF - 100, True),
            bar_fill,
        ],
        "badge_square_dot": [square_outline(), dot],
        "badge_square_dot_open": square_ring() + [dot_fill],
        "badge_square_split_left": split_left(),
        "badge_square_split_right": split_right(),
        "badge_square_split_open_left": split_left(inner_left_half()),
        "badge_square_split_open_right": split_right(inner_right_half()),
        "badge_square_split_dot_left": split_left(half_dot_left()),
        "badge_square_split_dot_right": split_right(half_dot_right()),
        "badge_square_split_dot_open_left": split_left(inner_left_half())
        + [half_dot_left_fill()],
        "badge_square_split_dot_open_right": split_right(inner_right_half())
        + [half_dot_right_fill()],
    }
    return out


HALVES = list(SPLITS.values())


def render(name, codepoint, contours, components=()):
    body = '<?xml version="1.0" encoding="UTF-8"?>\n'
    body += f'<glyph name="{name}" format="2">\n'
    if codepoint is not None:
        body += f'\t<unicode hex="{codepoint:04X}"/>\n'
    body += f'\t<advance width="{ADVANCE}"/>\n\t<outline>\n'
    for contour in contours:
        body += "\t\t<contour>\n"
        for x, y, kind in contour:
            suffix = f' type="{kind}"' if kind else ""
            body += f'\t\t\t<point x="{fmt(x)}" y="{fmt(y)}"{suffix}/>\n'
        body += "\t\t</contour>\n"
    for base in components:
        body += f'\t\t<component base="{base}"/>\n'
    return body + "\t</outline>\n</glyph>\n"


def main():
    contours = glyphs()
    split_bases = {left.rsplit("_", 1)[0] for left, _right in HALVES}
    for master in MASTERS:
        if not master.is_dir():
            raise SystemExit(f"master not found: {master}")
        glyphs_dir = master / "glyphs"
        contents = glyphs_dir / "contents.plist"
        lib = master / "lib.plist"
        for name, codepoint in BADGES:
            if name in split_bases:
                continue
            (glyphs_dir / f"{name}.glif").write_text(
                render(name, codepoint, contours[name]), encoding="utf-8"
            )
            gs.add_to_contents(contents, name)
            gs.add_to_glyph_order(lib, name)
            gs.add_postscript_name(lib, name, name)
        for left, right in HALVES:
            for name in (left, right):
                (glyphs_dir / f"{name}.glif").write_text(
                    render(name, None, contours[name]), encoding="utf-8"
                )
                gs.add_to_contents(contents, name)
                gs.add_to_glyph_order(lib, name)
                gs.add_postscript_name(lib, name, name)
            base = left.rsplit("_", 1)[0]
            codepoint = next(cp for n, cp in BADGES if n == base)
            (glyphs_dir / f"{base}.glif").write_text(
                render(base, codepoint, [], (left, right)), encoding="utf-8"
            )
            gs.add_to_contents(contents, base)
            gs.add_to_glyph_order(lib, base)
            gs.add_postscript_name(lib, base, base)
        print(f"{master}: badges written")
    print("ok: 16 badge glyphs and 8 split halves")
    return 0


if __name__ == "__main__":
    sys.exit(main())
