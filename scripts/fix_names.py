#!/usr/bin/env python3
"""Set the release names and tables for the fontmake outputs.

fontmake names a non-RIBBI weight as its own family with the Regular
subfamily, and it does not set the italic or bold style bits from the
per-instance fontinfo. This script restores the release names, the WWS
names, the style bits, the vendor ID, the Unicode ranges, the OS/2
metrics and the GDEF ligature/component classes. It also copies the
copyright and notice strings into the CFF top dict, which ufo2ft strips
of slashes, sets the CFF weight name, and replaces the CFF encoding and
width defaults with the idiomatic ones. The TTF maxp instruction size is
recalculated after ttfautohint, and the ttfautohint suffix is removed
from the version string before the unique ID is built.

The `--variable Roman|Italic` mode does the same for the variable fonts,
whose default name comes from the default master, and gives the 200
instance its own ExtraLight name. The weight default moves to 400 later,
in rebase_vf.py.
"""

import argparse
import json
import os
import sys

from fontTools.misc.timeTools import epoch_diff
from fontTools.pens.basePen import NullPen
from fontTools.pens.boundsPen import BoundsPen
from fontTools.ttLib import TTFont

from fontdata import ROOT, SPLITS

FAMILY = "Vaelii Mono"
VENDOR = "VAEL"
CFF_VERSION = "1.000"
CELL_WIDTH = 600

# Hasklig's GDEF classes, kept for the glyphs that Vaelii inherits.
HASKLIG_LIGATURES = (
    "dcaron",
    "eogonek",
    "lcaron",
    "tcaron",
    "uni00470303",
    "uni004C00B7004C",
    "uni00670303",
    "uni006C00B7006C",
    "uni0123",
    "uni0123.a",
    "uni01320301",
    "uni01330301",
)
HASKLIG_COMPONENTS = ("IJ", "e", "g", "ij", "periodcentered")

LIGATURE_NAMES = tuple(
    entry["ligature"]
    for entry in json.loads(
        (ROOT / "sources/ligatures.json").read_text(encoding="utf-8")
    )["ligatures"]
)
GDEF_LIGATURES = HASKLIG_LIGATURES + LIGATURE_NAMES + ("f_i", "f_l")
GDEF_COMPONENTS = HASKLIG_COMPONENTS + tuple(
    name for pair in SPLITS.values() for name in pair
)


def style_info(ps_name):
    suffix = ps_name.split("-", 1)[1]
    if suffix == "Regular":
        return FAMILY, "Regular", FAMILY, None, None
    if suffix == "Bold":
        return FAMILY, "Bold", f"{FAMILY} Bold", None, None
    if suffix == "It":
        return FAMILY, "Italic", f"{FAMILY} Italic", None, None
    if suffix == "BoldIt":
        return FAMILY, "Bold Italic", f"{FAMILY} Bold Italic", None, None
    if suffix.endswith("It"):
        base = suffix[:-2]
        return (
            f"{FAMILY} {base}",
            "Italic",
            f"{FAMILY} {base} Italic",
            FAMILY,
            f"{base} Italic",
        )
    return f"{FAMILY} {suffix}", "Regular", f"{FAMILY} {suffix}", FAMILY, suffix


def variable_info(style):
    family = f"{FAMILY} Variable"
    if style == "Roman":
        return family, "Regular", family, "VaeliiMonoVariable-Roman", "Regular"
    return (
        family,
        "Italic",
        f"{family} Italic",
        "VaeliiMonoVariable-Italic",
        "Italic",
    )


def set_name(names, name_id, value):
    found = False
    for record in names.names:
        if record.nameID == name_id:
            record.string = value
            found = True
    if not found:
        names.setName(value, name_id, 3, 1, 0x409)


def drop_name(names, name_id):
    names.names = [record for record in names.names if record.nameID != name_id]


def clean_version(names):
    """Drop the ttfautohint suffix so the OTFs and TTFs share a version."""
    version = names.getDebugName(5) or "Version 1.000"
    if "ttfautohint" in version:
        version = version.split(";", 1)[0].strip()
        set_name(names, 5, version)
    return version


def set_unique_id(names, ps_name):
    version = names.getDebugName(5) or "Version 1.000"
    version = version.removeprefix("Version ").strip()
    set_name(names, 3, f"{version};{VENDOR};{ps_name}")


def set_style_bits(font, italic, bold):
    os2 = font["OS/2"]
    head = font["head"]
    if italic:
        os2.fsSelection = (os2.fsSelection & ~0x60) | 0x01
        head.macStyle = (head.macStyle & ~0x03) | 0x02
    elif bold:
        os2.fsSelection = (os2.fsSelection & ~0x41) | 0x20
        head.macStyle = (head.macStyle & ~0x03) | 0x01
    else:
        os2.fsSelection = (os2.fsSelection & ~0x21) | 0x40
        head.macStyle &= ~0x03
    if bold:
        os2.fsSelection |= 0x20
        head.macStyle |= 0x01


def cap_height(font):
    """Return the flat-cap height from the H outline, in font units."""
    glyph_set = font.getGlyphSet()
    if "H" not in glyph_set:
        return None
    pen = BoundsPen(glyph_set)
    glyph_set["H"].draw(pen)
    if pen.bounds is None:
        return None
    return round(pen.bounds[3])


def fix_os2(font, cap=None):
    os2 = font["OS/2"]
    os2.achVendID = VENDOR
    # The font is monospaced at a 600-unit text advance; a mean over all
    # glyphs would be pulled up by the 1200-unit badges and wide ligatures.
    os2.xAvgCharWidth = CELL_WIDTH
    os2.recalcUnicodeRanges(font)
    if cap is not None:
        os2.sCapHeight = cap


def cff_weight(style, typo_style):
    if typo_style is not None:
        return typo_style.removesuffix(" Italic")
    if style in ("Bold", "Bold Italic"):
        return "Bold"
    return "Regular"


def set_cff_widths(top):
    """Re-encode the charstring widths for nominal/defaultWidthX 600.

    The build writes the width as the first operand of every charstring,
    relative to nominalWidthX 1307. Changing the Private without rewriting
    the operands would change the advances, so each first operand is
    dropped and re-added relative to 600 when the width is not the default.
    """
    private = top.Private
    widths = {}
    for name in top.CharStrings.keys():
        char_string = top.CharStrings[name]
        char_string.decompile()
        char_string.draw(NullPen())
        widths[name] = char_string.width
    private.nominalWidthX = CELL_WIDTH
    private.defaultWidthX = CELL_WIDTH
    for name, width in widths.items():
        char_string = top.CharStrings[name]
        program = char_string.program
        first_operator = next(
            (index for index, token in enumerate(program) if isinstance(token, str)),
            None,
        )
        if first_operator is None:
            continue
        # The width is the first operand when the first operator's argument
        # count is odd.
        if first_operator % 2 == 1:
            program = program[1:]
        if width != CELL_WIDTH:
            program = [width - CELL_WIDTH] + program
        char_string.program = program
        char_string.bytecode = None


def fix_cff(font, names, weight):
    """Restore the CFF strings ufo2ft normalizes and set the CFF defaults."""
    if "CFF " not in font:
        return
    top = font["CFF "].cff.topDictIndex[0]
    for attr, name_id in (
        ("Copyright", 0),
        ("Notice", 7),
        ("FullName", 4),
        ("FamilyName", 1),
    ):
        value = names.getDebugName(name_id)
        if value:
            setattr(top, attr, value)
    top.Weight = weight
    top.version = CFF_VERSION
    top.Encoding = 0
    set_cff_widths(top)


def fix_gdef(font):
    gdef = font.get("GDEF")
    if gdef is None:
        return
    class_def = gdef.table.GlyphClassDef
    if class_def is None:
        return
    order = set(font.getGlyphOrder())
    for name in GDEF_LIGATURES:
        if name in order:
            class_def.classDefs[name] = 2
    # Class 4 marks the inherited Hasklig components and the split badge
    # halves, which are components of the composite badge glyphs.
    for name in GDEF_COMPONENTS:
        if name in order:
            class_def.classDefs[name] = 4
    # Class 1 is the mark feature's base glyphs. Deriving the set from the
    # GPOS keeps it in step with the actual mark lookups: the per-weight
    # sidecars cover different base sets, and fontmake's own class 1 only
    # names the bases the default master's sidecar lists.
    gpos = font.get("GPOS")
    if gpos is None or gpos.table.LookupList is None:
        return
    for lookup in gpos.table.LookupList.Lookup:
        subtables = lookup.SubTable
        if lookup.LookupType == 7:
            subtables = [
                subtable.ExtSubTable
                for subtable in subtables
                if getattr(subtable, "ExtSubTable", None) is not None
            ]
        for subtable in subtables:
            if subtable.LookupType != 4:
                continue
            for name in subtable.BaseCoverage.glyphs:
                if name in order:
                    class_def.classDefs.setdefault(name, 1)


def fix_maxp(font):
    if "glyf" not in font:
        return
    glyf = font["glyf"]
    sizes = []
    for glyph in glyf.glyphs.values():
        glyph.expand(glyf)
        program = getattr(glyph, "program", None)
        if program is not None:
            sizes.append(len(program.getBytecode()))
    font["maxp"].maxSizeOfInstructions = max(sizes, default=0)


def set_wws(names, family, subfamily):
    set_name(names, 21, family)
    set_name(names, 22, subfamily)


def set_head_times(font):
    """Set both head timestamps from SOURCE_DATE_EPOCH, including created.

    ttfautohint can replace head.created with the current time, so relying on
    fontTools' save alone does not make the TTF reproducible.
    """
    epoch = os.environ.get("SOURCE_DATE_EPOCH")
    if epoch is None:
        return
    value = int(epoch) - epoch_diff
    font["head"].created = value
    font["head"].modified = value


def fix_static(font, path):
    set_head_times(font)
    names = font["name"]
    ps_name = names.getDebugName(6)
    if not ps_name:
        raise SystemExit(f"{path}: no PostScript name")
    family, style, full, typo_family, typo_style = style_info(ps_name)

    clean_version(names)
    set_name(names, 1, family)
    set_name(names, 2, style)
    set_name(names, 4, full)
    if typo_family is None:
        drop_name(names, 16)
        drop_name(names, 17)
    else:
        set_name(names, 16, typo_family)
        set_name(names, 17, typo_style)
    set_wws(names, typo_family or family, typo_style or style)
    set_unique_id(names, ps_name)

    italic = style.endswith("Italic")
    bold = style in ("Bold", "Bold Italic")
    set_style_bits(font, italic, bold)
    fix_os2(font, cap_height(font))
    fix_cff(font, names, cff_weight(style, typo_style))
    fix_gdef(font)
    fix_maxp(font)


def fix_fvar_extra_light(font, style):
    """Give the 200 instance its own name; ID 17 now names the VF style."""
    label = "ExtraLight" if style == "Roman" else "ExtraLight Italic"
    name_id = font["name"].addName(label)
    for instance in font["fvar"].instances:
        if instance.coordinates.get("wght") == 200:
            instance.subfamilyNameID = name_id
            break
    else:
        raise SystemExit(f"no 200 instance in the {style} variable font")


def fix_variable(font, style):
    if style not in ("Roman", "Italic"):
        raise SystemExit(f"unknown variable style {style!r}")
    set_head_times(font)
    names = font["name"]
    family, subfamily, full, ps_name, typo = variable_info(style)

    clean_version(names)
    set_name(names, 1, family)
    set_name(names, 2, subfamily)
    set_name(names, 4, full)
    set_name(names, 6, ps_name)
    set_name(names, 16, family)
    set_name(names, 17, typo)
    set_wws(names, family, subfamily)
    set_unique_id(names, ps_name)

    set_style_bits(font, style == "Italic", False)
    fix_os2(font)
    fix_fvar_extra_light(font, style)
    fix_gdef(font)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--variable", choices=("Roman", "Italic"))
    parser.add_argument("paths", nargs="+")
    args = parser.parse_args()

    for path in args.paths:
        font = TTFont(path)
        if args.variable:
            fix_variable(font, args.variable)
        else:
            fix_static(font, path)
        font.save(path)
        print(path)
    return 0


if __name__ == "__main__":
    sys.exit(main())
