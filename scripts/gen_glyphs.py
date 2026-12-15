#!/usr/bin/env python3
"""Add the wide ligature glyphs from sources/ligatures.json to the masters.

Each wide ligature becomes a composite glyph whose advance is cells * 600 and
whose components sit at the offsets given in sources/ligatures.json. The script updates
glyphs/contents.plist and the public.glyphOrder array in lib.plist by text
insertion, so the existing plist formatting and key order are preserved. Running
it twice leaves the files unchanged.
"""

import json
import plistlib
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

from fontdata import MASTER_PATHS
from ufo_plists import add_to_contents, add_to_glyph_order

BASE = Path(__file__).resolve().parent.parent
LIGATURES_PATH = BASE / "sources/ligatures.json"
CELL_WIDTH = 600

MASTERS = MASTER_PATHS

GLIF_TEMPLATE = """<?xml version="1.0" encoding="UTF-8"?>
<glyph name="{name}" format="2">
  <advance width="{width}"/>
  <outline>
{components}  </outline>
</glyph>
"""

COMPONENT_TEMPLATE = '    <component base="{base}" xOffset="{x}" yOffset="{y}"/>\n'

def load_contents(master):
    path = master / "glyphs" / "contents.plist"
    with path.open("rb") as handle:
        return path, plistlib.load(handle)


def load_glyph_order(master):
    path = master / "lib.plist"
    with path.open("rb") as handle:
        return path, plistlib.load(handle).get("public.glyphOrder", [])


def component_parts(component):
    """Return (base, xOffset, yOffset); the y offset is optional."""
    base = component[0]
    x = component[1]
    y = component[2] if len(component) > 2 else 0
    return base, x, y


def render_glif(entry):
    name = entry["ligature"]
    components = "".join(
        COMPONENT_TEMPLATE.format(base=base, x=x, y=y)
        for base, x, y in map(component_parts, entry["components"])
    )
    return GLIF_TEMPLATE.format(
        name=name, width=entry["cells"] * CELL_WIDTH, components=components
    )


def write_glyph(master, entry, contents):
    """Write the composite glif and check its advance and component bases."""
    name = entry["ligature"]
    expected_width = entry["cells"] * CELL_WIDTH

    for base, _x, _y in map(component_parts, entry["components"]):
        if base not in contents:
            raise SystemExit(f"{master.name}: component {base!r} of {name!r} is missing")

    glyphs_dir = master / "glyphs"
    glif_path = glyphs_dir / f"{name}.glif"
    glif_path.write_text(render_glif(entry), encoding="utf-8")

    root = ET.parse(glif_path).getroot()
    if root.tag != "glyph" or root.get("name") != name:
        raise SystemExit(f"{glif_path}: unexpected root element")
    advance = root.find("advance")
    width = int(advance.get("width"))
    if width != expected_width:
        raise SystemExit(f"{glif_path}: advance {width} != {expected_width}")
    parsed = root.findall("./outline/component")
    if len(parsed) != len(entry["components"]):
        raise SystemExit(f"{glif_path}: component count mismatch")
    for component, spec in zip(parsed, entry["components"]):
        base, x, y = component_parts(spec)
        if (
            component.get("base") != base
            or int(component.get("xOffset")) != x
            or int(component.get("yOffset")) != y
        ):
            raise SystemExit(f"{glif_path}: component mismatch for {base!r}")
    return glif_path


def main():
    data = json.loads(LIGATURES_PATH.read_text(encoding="utf-8"))
    wide = [entry for entry in data["ligatures"] if entry["kind"] == "wide"]
    if not wide:
        raise SystemExit("no wide ligatures in ligatures.json")

    for master in MASTERS:
        if not master.is_dir():
            raise SystemExit(f"master not found: {master}")
        contents_path, contents = load_contents(master)
        lib_path, glyph_order = load_glyph_order(master)
        written = 0
        for entry in wide:
            write_glyph(master, entry, contents)
            add_to_contents(contents_path, entry["ligature"])
            add_to_glyph_order(lib_path, entry["ligature"])
            written += 1

        # Re-read both plists and confirm every wide glyph is registered.
        with contents_path.open("rb") as handle:
            contents_after = plistlib.load(handle)
        with lib_path.open("rb") as handle:
            order_after = plistlib.load(handle)["public.glyphOrder"]
        for entry in wide:
            name = entry["ligature"]
            if contents_after.get(name) != f"{name}.glif":
                raise SystemExit(f"{contents_path}: {name} not registered")
            if name not in order_after:
                raise SystemExit(f"{lib_path}: {name} missing from public.glyphOrder")
        print(
            f"{master.parent.parent.parent.name}/{master.name}: "
            f"{len(contents_after)} glyphs, {written} wide ligatures written"
        )


if __name__ == "__main__":
    sys.exit(main())
