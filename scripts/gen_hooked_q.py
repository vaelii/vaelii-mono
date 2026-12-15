#!/usr/bin/env python3
"""Turn q into a hooked q and copy the stock q to q.alt.

This was the initial generator. The q is now hand-maintained in the masters,
and the stock q is behind cv18. Do not run this after hand edits: it rebuilds
q from q.alt. It is kept for reference and is not part of the build.
"""

import re
import sys
from pathlib import Path

from fontdata import MASTER_PATHS
from ufo_plists import add_to_contents, add_to_glyph_order

BASE = Path(__file__).resolve().parent.parent
HOOK_RUN = 93
OUTER_DROP = 30
END_DROP = 26
TAIL_FRACTION = 0.7
OUTER_CTRL = 40
INNER_CTRL = 40
INNER_CTRL2 = 34
TAIL_TOP = 42
KAPPA = 0.5522847498307936

MASTERS = MASTER_PATHS

POINT_RE = re.compile(
    r'^(\s*)<point x="(-?[\d.]+)" y="(-?[\d.]+)"([^>]*)/>\s*$', re.MULTILINE
)


def fmt(value):
    return f"{value:g}"


def first_contour(text):
    start = text.index("<contour>")
    end = text.index("</contour>", start)
    return start, end, text[start:end]


def bottom_pair(contour_text):
    matches = list(POINT_RE.finditer(contour_text))
    if not matches:
        raise SystemExit("q: no points")
    min_y = min(float(match.group(3)) for match in matches)
    candidates = [match for match in matches if float(match.group(3)) == min_y]
    if len(candidates) != 2:
        raise SystemExit(f"q: expected two bottom points, found {len(candidates)}")
    first, second = candidates
    if float(first.group(2)) < float(second.group(2)):
        inner, outer = first, second
    else:
        inner, outer = second, first
    if matches.index(inner) + 1 != matches.index(outer):
        raise SystemExit("q: bottom points are not consecutive")
    return inner, outer, min_y


def hook_points(inner, outer, y_bottom):
    x_inner = float(inner.group(2))
    x_outer = float(outer.group(2))
    height = (x_outer - x_inner) * TAIL_FRACTION
    radius = height / 2
    x_end = x_outer + HOOK_RUN - radius
    end_bottom = y_bottom - END_DROP
    end_top = end_bottom + height
    center_y = end_bottom + radius
    k = KAPPA * radius
    return [
        (x_inner, y_bottom - OUTER_DROP, ""),
        (x_end - OUTER_CTRL, end_bottom, ""),
        (x_end, end_bottom, "curve"),
        (x_end + k, end_bottom, ""),
        (x_end + radius, center_y - k, ""),
        (x_end + radius, center_y, "curve"),
        (x_end + radius, center_y + k, ""),
        (x_end + k, end_top, ""),
        (x_end, end_top, "curve"),
        (x_end - INNER_CTRL, end_top, ""),
        (x_outer, y_bottom + INNER_CTRL2, ""),
        (x_outer, y_bottom + TAIL_TOP, "curve"),
    ]


def stock_q_text(alt_path):
    """Return the stock q glif text from q.alt, with the q name and unicode."""
    text = alt_path.read_text(encoding="utf-8")
    text = text.replace(
        '<glyph name="q.alt" format="2">', '<glyph name="q" format="2">', 1
    )
    marker = '<glyph name="q" format="2">\n'
    if marker not in text:
        raise SystemExit(f"{alt_path}: unexpected glyph header")
    return text.replace(marker, marker + '\t<unicode hex="0071"/>\n', 1)


def hook_master(master):
    glyphs = master / "glyphs"
    q_path = glyphs / "q.glif"
    alt_path = glyphs / "q.alt.glif"
    if not alt_path.is_file():
        text = q_path.read_text(encoding="utf-8")
        alt_text = text.replace(
            '<glyph name="q" format="2">', '<glyph name="q.alt" format="2">', 1
        )
        alt_text = re.sub(r'\t<unicode hex="0071"/>\n', "", alt_text, count=1)
        alt_path.write_text(alt_text, encoding="utf-8")
    add_to_contents(glyphs / "contents.plist", "q.alt")
    add_to_glyph_order(master / "lib.plist", "q.alt")

    text = stock_q_text(alt_path)
    start, end, contour = first_contour(text)
    inner, outer, y_bottom = bottom_pair(contour)
    points = hook_points(inner, outer, y_bottom)
    indent = inner.group(1)
    lines = "".join(
        f'{indent}<point x="{fmt(x)}" y="{fmt(y)}"'
        + ("" if kind == "" else f' type="{kind}"')
        + "/>\n"
        for x, y, kind in points
    )

    outer_line_start = start + outer.start()
    outer_line_end = text.find("\n", outer_line_start)
    if outer_line_end == -1:
        raise SystemExit(f"{q_path}: no newline after the outer bottom point")
    text = text[:outer_line_start] + text[outer_line_end + 1:]

    line_start = start + inner.start()
    line_end = text.find("\n", line_start)
    if line_end == -1:
        raise SystemExit(f"{q_path}: no newline after the inner bottom point")
    insert_at = line_end + 1
    text = text[:insert_at] + lines + text[insert_at:]

    anchor_y = y_bottom - OUTER_DROP - 8
    text = re.sub(
        r'(<anchor name="belowLC" x="[^"]+" y=")(-?[\d.]+)(")',
        lambda match: f"{match.group(1)}{fmt(anchor_y)}{match.group(3)}",
        text,
        count=1,
    )
    q_path.write_text(text, encoding="utf-8")
    return len(points)


def main():
    for master in MASTERS:
        if not (master / "glyphs" / "q.glif").is_file():
            raise SystemExit(f"missing q in {master}")
    written = 0
    for master in MASTERS:
        written += hook_master(master)
    print(f"q hooked; {written} points added across {len(MASTERS)} masters")
    return 0


if __name__ == "__main__":
    sys.exit(main())
