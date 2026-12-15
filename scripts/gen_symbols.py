#!/usr/bin/env python3
"""Draw the Vaelii math symbols into the four extreme masters.

The symbols use the same stem width as the plus, minus and equals signs and
sit on the math axis at y=330. The four missing glyphs are built from the
same geometry in every master, so the point structure interpolates. The
script also draws logicalnot and raises and widens arrowdblright onto the
axis.

It updates glyphs/contents.plist and the public.glyphOrder and
public.postscriptNames entries in lib.plist by text insertion, so the
existing plist formatting and key order are preserved. Running it twice
leaves the files unchanged.
"""

import math
import plistlib
import re
import sys
from pathlib import Path

from fontdata import MASTER_PATHS
from ufo_plists import add_to_contents, add_to_glyph_order, add_postscript_name

BASE = Path(__file__).resolve().parent.parent
AXIS = 330
ADVANCE = 600
UNDER_GAP = 92
SET_XL = 34
SET_XR = 566
SET_HEIGHT = 580
SET_YB = AXIS - SET_HEIGHT // 2
SET_YT = AXIS + SET_HEIGHT // 2
SET_CENTER = AXIS
SET_ARC_FRACTION = 0.462
ARROW_WIDTH = 624

MASTERS = [
    {
        "path": MASTER_PATHS[0],
        "w": 32.6,
        "xL": 44,
        "xR": 556,
        "v_yB": 60,
        "v_yT": 600,
        "arc_rx": 170,
        "arc_ry": 200,
        "subset_cy": 350,
        "subset_ry": 190,
        "ring_rx": 120,
        "ring_ry": 120,
    },
    {
        "path": MASTER_PATHS[1],
        "w": 139.7,
        "xL": 30,
        "xR": 570,
        "v_yB": 25,
        "v_yT": 635,
        "arc_rx": 220,
        "arc_ry": 240,
        "subset_cy": 380,
        "subset_ry": 200,
        "ring_rx": 180,
        "ring_ry": 180,
    },
    {
        "path": MASTER_PATHS[2],
        "w": 32.5,
        "xL": 44,
        "xR": 556,
        "v_yB": 60,
        "v_yT": 600,
        "arc_rx": 170,
        "arc_ry": 200,
        "subset_cy": 350,
        "subset_ry": 190,
        "ring_rx": 122,
        "ring_ry": 122,
    },
    {
        "path": MASTER_PATHS[3],
        "w": 139.9,
        "xL": 30,
        "xR": 570,
        "v_yB": 25,
        "v_yT": 635,
        "arc_rx": 220,
        "arc_ry": 238,
        "subset_cy": 380,
        "subset_ry": 200,
        "ring_rx": 180,
        "ring_ry": 180,
    },
]

GLYPHS = [
    ("logicalnot", 0x00AC, None),
    ("logicaland", 0x2227, "uni2227"),
    ("ringoperator", 0x2218, "uni2218"),
    ("subsetequal", 0x2286, "uni2286"),
    ("element", 0x2208, "uni2208"),
]

GLIF_HEADER = """<?xml version="1.0" encoding="UTF-8"?>
<glyph name="{name}" format="2">
	<unicode hex="{cp:04X}"/>
	<advance width="{advance}"/>
	<outline>
"""
GLIF_CONTOUR = "\t\t<contour>\n{points}\t\t</contour>\n"
GLIF_POINT = '\t\t\t<point x="{x}" y="{y}"{kind}/>\n'
GLIF_FOOTER = "\t</outline>\n</glyph>\n"

KAPPA = 0.5522847498307936


def fmt(value):
    text = f"{value:.3f}".rstrip("0").rstrip(".")
    return "0" if text in ("-0", "") else text


def point(x, y, kind):
    return (x, y, kind)


def line_points(points):
    return [point(x, y, "line") for x, y in points]


def v_contour(x_left, x_right, y_bottom, y_top, stem):
    """Return the six points of a V with a mitered apex and flat feet."""
    apex_x = ADVANCE / 2
    left = (x_left, y_bottom)
    apex = (apex_x, y_top)
    right = (x_right, y_bottom)

    def offset_line(start, end, sign):
        dx = end[0] - start[0]
        dy = end[1] - start[1]
        length = math.hypot(dx, dy)
        # Right normal of the direction, scaled to the stem width.
        nx = sign * dy / length * stem
        ny = sign * -dx / length * stem
        return (start[0] + nx, start[1] + ny), (end[0] + nx, end[1] + ny)

    def x_at_y(line, y):
        (x0, y0), (x1, y1) = line
        return x0 + (y - y0) * (x1 - x0) / (y1 - y0)

    # The left arm's interior is to the right of the left-to-apex direction.
    left_inner = offset_line(left, apex, 1)
    # The right arm's interior is to the left of the right-to-apex direction.
    right_inner = offset_line(right, apex, -1)

    inner_left_x = x_at_y(left_inner, y_bottom)
    inner_right_x = x_at_y(right_inner, y_bottom)
    inner_apex_y = left_inner[0][1] + (apex_x - left_inner[0][0]) * (
        left_inner[1][1] - left_inner[0][1]
    ) / (left_inner[1][0] - left_inner[0][0])

    return line_points(
        [
            left,
            apex,
            right,
            (inner_right_x, y_bottom),
            (apex_x, inner_apex_y),
            (inner_left_x, y_bottom),
        ]
    )


def circle_contours(cx, cy, rx, ry, stem):
    """Return the outer and inner contours of a ring, both with 12 points."""
    inner_rx = rx - stem
    inner_ry = ry - stem
    if inner_rx <= 0 or inner_ry <= 0:
        raise SystemExit(f"ring {cx},{cy}: stem {stem} does not fit")

    def quarter(start, c1, c2, end):
        return [point(*c1, ""), point(*c2, ""), point(*end, "curve")]

    def ring(outer):
        if outer:
            bottom = (cx, cy - ry)
            right = (cx + rx, cy)
            top = (cx, cy + ry)
            left = (cx - rx, cy)
            controls = [
                ((cx + KAPPA * rx, cy - ry), (cx + rx, cy - KAPPA * ry), right),
                ((cx + rx, cy + KAPPA * ry), (cx + KAPPA * rx, cy + ry), top),
                ((cx - KAPPA * rx, cy + ry), (cx - rx, cy + KAPPA * ry), left),
                ((cx - rx, cy - KAPPA * ry), (cx - KAPPA * rx, cy - ry), bottom),
            ]
        else:
            bottom = (cx, cy - inner_ry)
            left = (cx - inner_rx, cy)
            top = (cx, cy + inner_ry)
            right = (cx + inner_rx, cy)
            controls = [
                ((cx - KAPPA * inner_rx, cy - inner_ry), (cx - inner_rx, cy - KAPPA * inner_ry), left),
                ((cx - inner_rx, cy + KAPPA * inner_ry), (cx - KAPPA * inner_rx, cy + inner_ry), top),
                ((cx + KAPPA * inner_rx, cy + inner_ry), (cx + inner_rx, cy + KAPPA * inner_ry), right),
                ((cx + inner_rx, cy - KAPPA * inner_ry), (cx + KAPPA * inner_rx, cy - inner_ry), bottom),
            ]
        points = [point(*bottom, "curve")]
        for c1, c2, end in controls:
            points += quarter(bottom, c1, c2, end)
            bottom = end
        # The last quarter ends on the start point. Leave it off so the
        # closing segment is a curve from the last control point, not a
        # zero-length line.
        return points[:-1]

    return ring(True), ring(False)


def arc_segments(cx, cy, rx, ry, start, end, count=4):
    """Return cubic segments for an elliptical arc, each (p0, c1, c2, p3)."""
    step = (end - start) / count
    alpha = 4 / 3 * math.tan(step / 4)
    segments = []
    for index in range(count):
        t0 = start + index * step
        t1 = t0 + step
        p0 = (cx + rx * math.cos(t0), cy + ry * math.sin(t0))
        p3 = (cx + rx * math.cos(t1), cy + ry * math.sin(t1))
        c1 = (
            cx + rx * (math.cos(t0) - alpha * math.sin(t0)),
            cy + ry * (math.sin(t0) + alpha * math.cos(t0)),
        )
        c2 = (
            cx + rx * (math.cos(t1) + alpha * math.sin(t1)),
            cy + ry * (math.sin(t1) - alpha * math.cos(t1)),
        )
        segments.append((p0, c1, c2, p3))
    return segments


def c_arc_contour(cx, cy, rx, ry, theta, stem):
    """Return the C-shaped ring for element and subsetequal."""
    start = math.radians(theta)
    end = 2 * math.pi - start
    inner_rx = rx - stem
    inner_ry = ry - stem
    if inner_rx <= 0 or inner_ry <= 0:
        raise SystemExit(f"C arc {cx},{cy}: stem {stem} does not fit")

    outer = arc_segments(cx, cy, rx, ry, start, end)
    # The contour closes from the inner top terminal to this point with a
    # line, so the first point is a line point even though the next segment
    # is a curve.
    points = [point(*outer[0][0], "line")]
    for _p0, c1, c2, p3 in outer:
        points += [point(*c1, ""), point(*c2, ""), point(*p3, "curve")]

    # The bottom terminal joins the outer arc to the inner arc.
    inner = arc_segments(cx, cy, inner_rx, inner_ry, end, start)
    points.append(point(*inner[0][0], "line"))
    for _p0, c1, c2, p3 in inner:
        points += [point(*c1, ""), point(*c2, ""), point(*p3, "curve")]
    return points


def rect_contour(x0, y0, x1, y1):
    return line_points([(x0, y0), (x1, y0), (x1, y1), (x0, y1)])


def e_contour(stem, y_shift=0):
    """Return the rounded-E C used by the element and subset symbols.

    The top and bottom arms run horizontally to the right edge and the
    left side is a half-ellipse. The middle bar of the element sign is a
    separate contour. This is the usual math shape, not the letter C.
    The subset signs shift the C up by y_shift to make room for the
    underbar below it.
    """
    x_l, x_r = SET_XL, SET_XR
    y_b, y_t = SET_YB + y_shift, SET_YT + y_shift
    center_y = (y_b + y_t) / 2
    rx = (x_r - x_l) * SET_ARC_FRACTION
    ry = (y_t - y_b) / 2
    arc_x = x_l + rx
    inner = arc_segments(
        arc_x, center_y, rx - stem, ry - stem, 3 * math.pi / 2, math.pi / 2
    )
    outer = arc_segments(arc_x, center_y, rx, ry, math.pi / 2, 3 * math.pi / 2)
    points = [
        point(x_r, y_b, "line"),
        point(x_r, y_b + stem, "line"),
        point(arc_x, y_b + stem, "line"),
    ]
    for _start, control_1, control_2, end in inner:
        points += [
            point(*control_1, ""),
            point(*control_2, ""),
            point(*end, "curve"),
        ]
    points += [
        point(x_r, y_t - stem, "line"),
        point(x_r, y_t, "line"),
        point(arc_x, y_t, "line"),
    ]
    for _start, control_1, control_2, end in outer:
        points += [
            point(*control_1, ""),
            point(*control_2, ""),
            point(*end, "curve"),
        ]
    return points


def element_contours(master):
    stem = master["w"]
    return [
        e_contour(stem),
        rect_contour(
            SET_XL + stem,
            SET_CENTER - stem / 2,
            SET_XR,
            SET_CENTER + stem / 2,
        ),
    ]


def subsetequal_contours(master):
    stem = master["w"]
    shift = (UNDER_GAP + stem) / 2
    bar_top = SET_YB + shift - UNDER_GAP
    return [
        e_contour(stem, shift),
        rect_contour(SET_XL + 10, bar_top - stem, SET_XR, bar_top),
    ]


def logicalnot_contours(master):
    stem = master["w"]
    x_l, x_r = 20, 580
    y_b, y_t = 180, 480
    return [
        rect_contour(x_l, y_t - stem, x_r, y_t),
        rect_contour(x_r - stem, y_b, x_r, y_t),
    ]


def glyph_contours(master):
    return {
        "logicalnot": logicalnot_contours(master),
        "logicaland": [
            v_contour(master["xL"], master["xR"], master["v_yB"], master["v_yT"], master["w"])
        ],
        "ringoperator": list(
            circle_contours(
                ADVANCE / 2, AXIS, master["ring_rx"], master["ring_ry"], master["w"]
            )
        ),
        "subsetequal": subsetequal_contours(master),
        "element": element_contours(master),
    }


def render_glif(name, codepoint, contours):
    body = GLIF_HEADER.format(name=name, cp=codepoint, advance=ADVANCE)
    for contour in contours:
        points = "".join(
            GLIF_POINT.format(
                x=fmt(x), y=fmt(y), kind="" if kind == "" else f' type="{kind}"'
            )
            for x, y, kind in contour
        )
        body += GLIF_CONTOUR.format(points=points)
    return body + GLIF_FOOTER


def shift_glyph_y(master, name, target=AXIS):
    """Move a glif's points so their vertical extent centers on the axis."""
    path = master / "glyphs" / f"{name}.glif"
    text = path.read_text(encoding="utf-8")
    values = [float(value) for value in re.findall(r'y="(-?[\d.]+)"', text)]
    if not values:
        raise SystemExit(f"{path}: no points")
    shift = target - (min(values) + max(values)) / 2
    if abs(shift) < 0.01:
        return 0.0
    text = re.sub(
        r'y="(-?[\d.]+)"',
        lambda match: f'y="{fmt(float(match.group(1)) + shift)}"',
        text,
    )
    path.write_text(text, encoding="utf-8")
    return shift


def scale_glyph_x(master, name, target_width, center=ADVANCE / 2):
    """Scale a glif horizontally to target_width and center it on the advance."""
    path = master / "glyphs" / f"{name}.glif"
    text = path.read_text(encoding="utf-8")
    values = [float(value) for value in re.findall(r'<point x="(-?[\d.]+)"', text)]
    if not values:
        raise SystemExit(f"{path}: no points")
    x_min, x_max = min(values), max(values)
    width = x_max - x_min
    factor = target_width / width
    if abs(factor - 1) < 0.0005:
        return 1.0
    scaled_min = center + (x_min - center) * factor
    scaled_max = center + (x_max - center) * factor
    shift = center - (scaled_min + scaled_max) / 2

    def move(match):
        value = float(match.group(1))
        return f'<point x="{fmt(center + (value - center) * factor + shift)}"'

    text = re.sub(r'<point x="(-?[\d.]+)"', move, text)
    path.write_text(text, encoding="utf-8")
    return factor


def check_points(masters, names):
    counts = {}
    for master in masters:
        for name in names:
            path = master["path"] / "glyphs" / f"{name}.glif"
            text = path.read_text(encoding="utf-8")
            counts.setdefault(name, set()).add(text.count("<point "))
    for name, values in counts.items():
        if len(values) != 1:
            raise SystemExit(f"{name}: point counts differ across masters: {values}")


def main():
    masters = MASTERS
    for master in masters:
        if not master["path"].is_dir():
            raise SystemExit(f"master not found: {master['path']}")
    contours = {master["path"]: glyph_contours(master) for master in masters}
    check_names = [name for name, _cp, _ps in GLYPHS]

    for master in masters:
        path = master["path"]
        glyphs_dir = path / "glyphs"
        contents_path = glyphs_dir / "contents.plist"
        lib_path = path / "lib.plist"
        with contents_path.open("rb") as handle:
            contents = plistlib.load(handle)
        written = 0
        for name, codepoint, ps_name in GLYPHS:
            if name not in contours[path]:
                raise SystemExit(f"{path}: no contours for {name}")
            glif_path = glyphs_dir / f"{name}.glif"
            glif_path.write_text(
                render_glif(name, codepoint, contours[path][name]), encoding="utf-8"
            )
            add_to_contents(contents_path, name)
            add_to_glyph_order(lib_path, name)
            if ps_name is not None:
                add_postscript_name(lib_path, name, ps_name)
            written += 1
        shift_glyph_y(path, "arrowdblright")
        scale_glyph_x(path, "arrowdblright", ARROW_WIDTH)
        with contents_path.open("rb") as handle:
            contents_after = plistlib.load(handle)
        with lib_path.open("rb") as handle:
            order_after = plistlib.load(handle)["public.glyphOrder"]
        for name, _cp, _ps in GLYPHS:
            if contents_after.get(name) != f"{name}.glif":
                raise SystemExit(f"{contents_path}: {name} not registered")
            if name not in order_after:
                raise SystemExit(f"{lib_path}: {name} missing from public.glyphOrder")
        print(f"{path}: {written} symbols written")

    check_points(masters, check_names)
    print("ok: symbol point counts match across the four extreme masters")


if __name__ == "__main__":
    sys.exit(main())
