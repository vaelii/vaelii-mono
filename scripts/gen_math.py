#!/usr/bin/env python3
"""Draw the Vaelii math symbols into the four extreme masters.

The set is the symbols the Vaelii language uses: not, exists, and, ring,
implies, minus, subset-equal, element, forall, empty set, not-equal and
subset. Five are drawn by gen_symbols.py; this script adds subset, the
empty set and not-equal. The not-equal composes the stock equal sign with
a not-slash at Fira Math's 60-degree angle.

It updates glyphs/contents.plist and the public.glyphOrder and
public.postscriptNames entries in lib.plist by text insertion.
"""

import math
import sys

import ufoLib2

import gen_symbols as gs

ADVANCE = gs.ADVANCE
AXIS = gs.AXIS
EMPTY_SLOPE = 724 / 532  # Fira Math's empty-set slash, 53.7 degrees
MASTERS = gs.MASTERS

# The card and the tests read this table.
CATEGORIES = [
    (
        "MATH",
        (
            0x00AC, 0x2203, 0x2227, 0x2218, 0x21D2, 0x2212,
            0x2286, 0x2208, 0x2200, 0x2205, 0x2260, 0x2282,
        ),
    ),
]

# (glyph name, codepoint, recipe). The draw recipes are implemented by
# drawn(); the rest name an existing glyph and a transform.
GLYPHS = [
    ("subset", 0x2282, ("draw",)),
    ("emptyset", 0x2205, ("draw",)),
    ("notequal", 0x2260, ("overlay_slash", "equal", False, 60.0, 532)),
]


def signed_area(points):
    total = 0.0
    for (x0, y0), (x1, y1) in zip(points, points[1:] + points[:1]):
        total += x0 * y1 - x1 * y0
    return total / 2


def ccw(points):
    return points if signed_area(points) >= 0 else list(reversed(points))


def stroke(points, width):
    """Return a closed contour outlining a polyline with miter joins."""
    pts = [(float(x), float(y)) for x, y in points]
    if len(pts) < 2:
        raise ValueError("a stroke needs at least two points")
    half = width / 2
    normals = []
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        dx, dy = x1 - x0, y1 - y0
        length = math.hypot(dx, dy)
        normals.append((-dy / length, dx / length))
    left, right = [], []
    last = len(pts) - 1
    for index, (x, y) in enumerate(pts):
        if index in (0, last):
            normal = normals[0 if index == 0 else -1]
            left.append((x + normal[0] * half, y + normal[1] * half))
            right.append((x - normal[0] * half, y - normal[1] * half))
            continue
        n0, n1 = normals[index - 1], normals[index]
        mx, my = n0[0] + n1[0], n0[1] + n1[1]
        length = math.hypot(mx, my)
        if length < 1e-9:
            mx, my = n0
        else:
            mx, my = mx / length, my / length
        denom = mx * n0[0] + my * n0[1]
        scale = half / denom if denom > 1e-9 else half
        left.append((x + mx * scale, y + my * scale))
        right.append((x - mx * scale, y - my * scale))
    return gs.line_points(ccw(left + list(reversed(right))))


def not_slash(cx, cy, ink_height, angle_degrees, width, backslash=False):
    """Draw a not-sign slash centered on (cx, cy) at a given angle.

    ink_height is the slash's total height including its flat end caps;
    angle_degrees is measured from horizontal. The cap correction keeps
    the ink height equal to ink_height instead of overshooting it.
    """
    angle = math.radians(angle_degrees)
    height = ink_height - width * math.cos(angle)
    run = height / math.tan(angle)
    if backslash:
        points = [
            (cx - run / 2, cy + height / 2),
            (cx + run / 2, cy - height / 2),
        ]
    else:
        points = [
            (cx - run / 2, cy - height / 2),
            (cx + run / 2, cy + height / 2),
        ]
    return stroke(points, width)


def ring(cx, cy, rx, ry, width):
    return list(gs.circle_contours(cx, cy, rx, ry, width))


def drawn(master):
    width = master["w"]
    cx = ADVANCE / 2
    out = {"subset": [gs.e_contour(width)]}

    radius = 340
    slash_width = width * 1.3
    slash_cos = 1 / math.sqrt(1 + EMPTY_SLOPE ** 2)
    slash_sin = EMPTY_SLOPE / math.sqrt(1 + EMPTY_SLOPE ** 2)
    run = radius * slash_cos / slash_sin
    half = slash_width / 2 / slash_sin
    out["emptyset"] = ring(cx, AXIS, radius, radius, width) + [
        gs.line_points(
            ccw(
                [
                    (cx - run - half, AXIS - radius),
                    (cx - run + half, AXIS - radius),
                    (cx + run + half, AXIS + radius),
                    (cx + run - half, AXIS + radius),
                ]
            )
        )
    ]
    return out


def bounds(font, name):
    box = font[name].getBounds(font)
    if box is None:
        raise SystemExit(f"{name}: no bounds")
    return box


def make_components(master, font, recipe):
    kind = recipe[0]
    if kind == "overlay_slash":
        base, reverse, angle, ink_height = recipe[1:5]
        box = bounds(font, base)
        cx = (box.xMin + box.xMax) / 2
        height = max(ink_height, box.yMax - box.yMin)
        slash = not_slash(cx, AXIS, height, angle, master["w"], reverse)
        return [(base, 1, 1, 0, 0)], [slash]
    raise SystemExit(f"unknown recipe {kind}")


def component_xml(base, x_scale=1, y_scale=1, x_offset=0, y_offset=0, yx_scale=0):
    attrs = [f'base="{base}"']
    if x_scale != 1:
        attrs.append(f'xScale="{gs.fmt(x_scale)}"')
    if y_scale != 1:
        attrs.append(f'yScale="{gs.fmt(y_scale)}"')
    if yx_scale:
        attrs.append(f'yxScale="{gs.fmt(yx_scale)}"')
    if x_offset:
        attrs.append(f'xOffset="{gs.fmt(x_offset)}"')
    if y_offset:
        attrs.append(f'yOffset="{gs.fmt(y_offset)}"')
    return "\t\t<component " + " ".join(attrs) + "/>\n"


def render_glif(name, codepoint, contours, components):
    body = '<?xml version="1.0" encoding="UTF-8"?>\n'
    body += f'<glyph name="{name}" format="2">\n'
    if codepoint is not None:
        body += f'\t<unicode hex="{codepoint:04X}"/>\n'
    body += f'\t<advance width="{ADVANCE}"/>\n\t<outline>\n'
    for contour in contours:
        body += "\t\t<contour>\n"
        for x, y, kind in contour:
            suffix = f' type="{kind}"' if kind else ""
            body += (
                f'\t\t\t<point x="{gs.fmt(x)}" y="{gs.fmt(y)}"{suffix}/>\n'
            )
        body += "\t\t</contour>\n"
    for component in components:
        body += component_xml(*component)
    return body + "\t</outline>\n</glyph>\n"


def check_points(masters, names):
    counts = {}
    for master in masters:
        contours = drawn(master)
        for name in names:
            counts.setdefault(name, set()).add(
                sum(len(contour) for contour in contours[name])
            )
    for name, values in counts.items():
        if len(values) != 1:
            raise SystemExit(f"{name}: point counts differ across masters: {values}")


def main():
    for master in MASTERS:
        if not master["path"].is_dir():
            raise SystemExit(f"master not found: {master['path']}")
    drawn_names = [name for name, _cp, recipe in GLYPHS if recipe[0] == "draw"]
    written = 0
    for master in MASTERS:
        path = master["path"]
        glyphs_dir = path / "glyphs"
        contents_path = glyphs_dir / "contents.plist"
        lib_path = path / "lib.plist"
        contours = drawn(master)
        for name, codepoint, recipe in GLYPHS:
            if recipe[0] != "draw":
                continue
            (glyphs_dir / f"{name}.glif").write_text(
                render_glif(name, codepoint, contours[name], []), encoding="utf-8"
            )
            # The composite recipe reads bounds from the reloaded font, so
            # the drawn glyphs must be in contents.plist before the reload.
            gs.add_to_contents(contents_path, name)
        font = ufoLib2.Font.open(path)
        for name, codepoint, recipe in GLYPHS:
            if recipe[0] == "draw":
                continue
            components, extra = make_components(master, font, recipe)
            (glyphs_dir / f"{name}.glif").write_text(
                render_glif(name, codepoint, extra, components), encoding="utf-8"
            )
        for name, codepoint, _recipe in GLYPHS:
            gs.add_to_contents(contents_path, name)
            gs.add_to_glyph_order(lib_path, name)
            if codepoint is not None:
                gs.add_postscript_name(lib_path, name, f"uni{codepoint:04X}")
            written += 1
        print(f"{path}: {len(GLYPHS)} glyphs written")
    check_points(MASTERS, drawn_names)
    print(f"ok: {len(GLYPHS)} glyphs x {len(MASTERS)} masters; point counts match")
    return 0


if __name__ == "__main__":
    sys.exit(main())
