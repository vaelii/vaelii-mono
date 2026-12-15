#!/usr/bin/env python3
"""Check the release names, tables, hinting and GDEF of every built face."""

import json
import os
import sys
from pathlib import Path

from fontTools.misc.timeTools import epoch_diff
from fontTools.pens.basePen import NullPen
from fontTools.pens.boundsPen import BoundsPen
from fontTools.ttLib import TTFont

import fontset

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

from fontdata import PANOSE, SPLITS, WEIGHTS as WEIGHT_ROWS

VENDOR = "VAEL"
WEIGHTS = {name: nominal for nominal, _, _, _, name in WEIGHT_ROWS}
RIBBI = {"Regular", "Bold", "It", "BoldIt"}
LIGATURES = [
    entry["ligature"]
    for entry in json.loads(
        (ROOT / "sources/ligatures.json").read_text(encoding="utf-8")
    )["ligatures"]
]
SPLIT_NAMES = [name for pair in SPLITS.values() for name in pair]
HASKLIG_LIGATURES = [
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
]
HASKLIG_COMPONENTS = ["IJ", "e", "g", "ij", "periodcentered"]
# Glyphs with an explicit GDEF class 2 or 4 that also appear in the mark
# feature's base coverage; the class assignment is exclusive, so the mark
# lookups do not make them class 1.
SPECIAL = set(
    LIGATURES + ["f_i", "f_l"] + HASKLIG_LIGATURES + SPLIT_NAMES + HASKLIG_COMPONENTS
)
NON_BMP = {
    0x1F3B5: "u1F3B5",
    0x1F3B6: "u1F3B6",
    0x1F4A9: "u1F4A9",
    0x1F512: "u1F512",
    0x1F916: "u1F916",
}
DEAD = [
    "asciicircum_colon",
    "asciitilde_at",
    "asterisk_asterisk_asterisk",
    "asterisk_greater",
    "backslash_backslash",
    "bar_greater",
    "colon_colon",
    "colon_colon_colon",
    "equal_equal_equal",
    "equal_equal_greater",
    "equal_less_less",
    "exclam_exclam",
    "greater_equal",
    "greater_equal_greater",
    "greater_exclam",
    "greater_exclam_exclam",
    "greater_greater",
    "greater_greater_equal",
    "greater_greater_greater",
    "greater_greater_hyphen",
    "greater_hyphen",
    "hyphen_less",
    "hyphen_less_less",
    "less_asterisk",
    "less_asterisk_greater",
    "less_bar",
    "less_bar_greater",
    "less_dollar_greater",
    "less_equal",
    "less_equal_greater",
    "less_equal_less",
    "less_exclam",
    "less_exclam_exclam",
    "less_exclam_greater",
    "less_greater",
    "less_hyphen",
    "less_hyphen_greater",
    "less_less",
    "less_less_less",
    "less_plus_greater",
    "mathnotslash",
    "mathnotslash.rev",
    "numbersign_question",
    "numbersign_question_at",
    "numbersign_quotesingle",
    "numbersign_underscore",
    "plus_plus_plus",
    "slash_equal",
]


def expect(failures, label, got, want):
    if got != want:
        failures.append((label, got, want))


def face_info(stem):
    italic = stem.endswith("It")
    weight = stem[:-2] if italic else stem
    if not weight:
        weight = "Regular"
    if weight not in WEIGHTS:
        raise SystemExit(f"unknown face {stem}")
    ribbi = stem in RIBBI
    family = "Vaelii Mono" if ribbi else f"Vaelii Mono {weight}"
    if ribbi:
        full = "Vaelii Mono"
        full += " Bold" if weight == "Bold" else ""
        full += " Italic" if italic else ""
        parts = []
        if weight == "Bold":
            parts.append("Bold")
        if italic:
            parts.append("Italic")
        subfamily = " ".join(parts) or "Regular"
        typo_family = typo_style = None
        if weight == "Bold" and italic:
            wws_style = "Bold Italic"
        elif italic:
            wws_style = "Italic"
        else:
            wws_style = weight
    else:
        full = family + (" Italic" if italic else "")
        subfamily = "Italic" if italic else "Regular"
        typo_family = "Vaelii Mono"
        typo_style = weight + (" Italic" if italic else "")
        wws_style = typo_style
    return {
        "family": family,
        "subfamily": subfamily,
        "full": full,
        "typo_family": typo_family,
        "typo_style": typo_style,
        "wws_style": wws_style,
        "weight": weight,
        "italic": italic,
        "bold": weight == "Bold",
        "ps": f"VaeliiMono-{stem}",
    }


def unicode_bit(os2, number):
    return bool(
        getattr(os2, f"ulUnicodeRange{number // 32 + 1}") & (1 << (number % 32))
    )


def check_names(font, path, info, failures):
    names = font["name"]
    label = path.name
    expect(failures, f"{label} name 1", names.getDebugName(1), info["family"])
    expect(failures, f"{label} name 2", names.getDebugName(2), info["subfamily"])
    expect(failures, f"{label} name 4", names.getDebugName(4), info["full"])
    expect(failures, f"{label} name 6", names.getDebugName(6), info["ps"])
    expect(failures, f"{label} name 16", names.getDebugName(16), info["typo_family"])
    expect(failures, f"{label} name 17", names.getDebugName(17), info["typo_style"])
    expect(failures, f"{label} name 21", names.getDebugName(21), "Vaelii Mono")
    expect(failures, f"{label} name 22", names.getDebugName(22), info["wws_style"])
    expect(
        failures,
        f"{label} name 3",
        names.getDebugName(3),
        f"1.000;{VENDOR};{info['ps']}",
    )


def check_os2(font, path, info, failures):
    os2 = font["OS/2"]
    label = path.name
    expect(failures, f"{label} vendor", os2.achVendID, VENDOR)
    expect(failures, f"{label} xAvg", os2.xAvgCharWidth, 600)
    expect(failures, f"{label} weight class", os2.usWeightClass, WEIGHTS[info["weight"]])
    expect(failures, f"{label} panose", os2.panose.bWeight, PANOSE[info["weight"]])
    expect(failures, f"{label} Greek range", unicode_bit(os2, 7), True)
    expect(failures, f"{label} punctuation range", unicode_bit(os2, 31), True)
    expect(failures, f"{label} PUA range", unicode_bit(os2, 60), True)
    expect(failures, f"{label} italic bit", bool(os2.fsSelection & 0x01), info["italic"])
    expect(failures, f"{label} bold bit", bool(os2.fsSelection & 0x20), info["bold"])
    expect(
        failures,
        f"{label} regular bit",
        bool(os2.fsSelection & 0x40),
        not info["italic"] and not info["bold"],
    )
    expect(failures, f"{label} Latin 1 codepage", bool(os2.ulCodePageRange1 & 0x1), True)
    expect(
        failures,
        f"{label} Greek codepage",
        bool(os2.ulCodePageRange1 & 0x8),
        not info["italic"],
    )
    expect(
        failures,
        f"{label} Cyrillic codepage",
        bool(os2.ulCodePageRange1 & 0x4),
        not info["italic"],
    )
    expect(failures, f"{label} usMaxContext", os2.usMaxContext, 4)
    glyph_set = font.getGlyphSet()
    pen = BoundsPen(glyph_set)
    glyph_set["H"].draw(pen)
    expect(failures, f"{label} cap height", os2.sCapHeight, round(pen.bounds[3]))
    pen = BoundsPen(glyph_set)
    glyph_set["x"].draw(pen)
    expect(failures, f"{label} x height", os2.sxHeight, round(pen.bounds[3]))


def check_cff(font, path, info, failures):
    label = path.name
    top = font["CFF "].cff.topDictIndex[0]
    expect(failures, f"{label} CFF FullName", top.FullName, info["full"])
    expect(failures, f"{label} CFF FamilyName", top.FamilyName, info["family"])
    expect(failures, f"{label} CFF Weight", top.Weight, info["weight"])
    expect(failures, f"{label} CFF version", top.version, "1.000")
    expect(failures, f"{label} CFF Encoding", top.Encoding, "StandardEncoding")
    expect(failures, f"{label} nominalWidthX", top.Private.nominalWidthX, 600)
    expect(failures, f"{label} defaultWidthX", top.Private.defaultWidthX, 600)
    char_string = top.CharStrings["l"]
    char_string.decompile()
    char_string.draw(NullPen())
    first_operator = next(
        (index for index, token in enumerate(char_string.program) if isinstance(token, str)),
        None,
    )
    expect(failures, f"{label} l width", char_string.width, 600)
    expect(
        failures,
        f"{label} l width operand",
        first_operator % 2 if first_operator is not None else None,
        0,
    )
    expect(failures, f"{label} CFF and/or", "and/or" in top.Notice, True)
    expect(failures, f"{label} CFF vaelii.com", "vaelii.com" in top.Copyright, True)
    expect(failures, f"{label} CFF no Atkinson", "Atkinson" in top.Copyright, False)
    char_string = top.CharStrings["l"]
    char_string.decompile()
    hints = sum(
        1
        for op in char_string.program
        if isinstance(op, str)
        and op in ("hstem", "vstem", "hstemhm", "vstemhm")
    )
    expect(failures, f"{label} CFF hints", hints > 0, True)
    head = font["head"]
    expect(
        failures,
        f"{label} CFF FontBBox",
        tuple(top.FontBBox),
        (head.xMin, head.yMin, head.xMax, head.yMax),
    )
    expect(failures, f"{label} CFF isFixedPitch", top.isFixedPitch, 1)
    expect(
        failures,
        f"{label} CFF ItalicAngle",
        top.ItalicAngle,
        round(font["post"].italicAngle),
    )
    hmtx = font["hmtx"]
    for name in top.CharStrings.keys():
        char_string = top.CharStrings[name]
        char_string.decompile()
        char_string.draw(NullPen())
        expect(failures, f"{label} CFF width {name}", char_string.width, hmtx[name][0])


def check_ttf(font, path, info, failures):
    label = path.name
    expect(failures, f"{label} version", font["name"].getDebugName(5), "Version 1.000")
    for tag in ("fpgm", "prep", "cvt ", "gasp"):
        expect(failures, f"{label} {tag}", tag in font, True)
    glyf = font["glyf"]
    sizes = []
    for glyph in glyf.glyphs.values():
        glyph.expand(glyf)
        program = getattr(glyph, "program", None)
        if program is not None:
            sizes.append(len(program.getBytecode()))
    expect(
        failures,
        f"{label} maxSizeOfInstructions",
        font["maxp"].maxSizeOfInstructions,
        max(sizes, default=0),
    )
    composites = sum(1 for glyph in glyf.glyphs.values() if glyph.isComposite())
    expect(failures, f"{label} composites", composites, 0)
    max_points = max_contours = 0
    for glyph in glyf.glyphs.values():
        glyph.expand(glyf)
        if glyph.isComposite() or glyph.numberOfContours <= 0:
            continue
        max_points = max(max_points, len(glyph.coordinates))
        max_contours = max(max_contours, glyph.numberOfContours)
    maxp = font["maxp"]
    expect(failures, f"{label} maxPoints", maxp.maxPoints, max_points)
    expect(failures, f"{label} maxContours", maxp.maxContours, max_contours)
    expect(failures, f"{label} maxComponentElements", maxp.maxComponentElements, 0)
    expect(failures, f"{label} maxComponentDepth", maxp.maxComponentDepth, 0)


def check_gdef(font, path, failures):
    gdef = font.get("GDEF")
    if gdef is None or gdef.table.GlyphClassDef is None:
        failures.append((path.name, "GDEF missing"))
        return
    classes = gdef.table.GlyphClassDef.classDefs
    order = set(font.getGlyphOrder())
    for name in LIGATURES + ["f_i", "f_l"] + HASKLIG_LIGATURES:
        if name in order:
            expect(failures, f"{path.name} GDEF ligature {name}", classes.get(name), 2)
    for name in SPLIT_NAMES + HASKLIG_COMPONENTS:
        if name in order:
            expect(failures, f"{path.name} GDEF component {name}", classes.get(name), 4)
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
                if name in order and name not in SPECIAL:
                    expect(
                        failures,
                        f"{path.name} GDEF base {name}",
                        classes.get(name),
                        1,
                    )


def check_features(font, path, failures):
    features = {
        record.FeatureTag
        for record in font["GSUB"].table.FeatureList.FeatureRecord
    }
    expect(failures, f"{path.name} aalt", "aalt" in features, True)
    expect(failures, f"{path.name} calt", "calt" in features, True)
    expect(failures, f"{path.name} size", "size" in features, False)


def check_license(font, path, failures):
    label = path.name
    copyright_text = font["name"].getDebugName(0) or ""
    expect(failures, f"{label} Adobe notice", "Adobe" in copyright_text, True)
    expect(failures, f"{label} Vaelii notice", "Vaelii" in copyright_text, True)
    expect(failures, f"{label} no Atkinson notice", "Atkinson" in copyright_text, False)
    designer = font["name"].getDebugName(9) or ""
    expect(failures, f"{label} Ian Tuomi", "Ian Tuomi" in designer, True)
    expect(failures, f"{label} no q claim", "Atkinson" in designer, False)
    license_text = font["name"].getDebugName(13) or ""
    expect(failures, f"{label} OFL name", "SIL Open Font License" in license_text, True)


def check_timestamps(font, path, failures):
    epoch = os.environ.get("SOURCE_DATE_EPOCH")
    if epoch is None:
        return
    expected = int(epoch) - epoch_diff
    expect(failures, f"{path.name} head created", font["head"].created, expected)
    expect(failures, f"{path.name} head modified", font["head"].modified, expected)


def check_cmap(font, path, failures):
    cmap = font.getBestCmap()
    for codepoint, name in NON_BMP.items():
        expect(failures, f"{path.name} U+{codepoint:04X}", cmap.get(codepoint), name)


def check_static(font, path, failures):
    stem = path.stem.split("-", 1)[1]
    info = face_info(stem)
    check_names(font, path, info, failures)
    check_os2(font, path, info, failures)
    check_gdef(font, path, failures)
    check_features(font, path, failures)
    check_license(font, path, failures)
    check_timestamps(font, path, failures)
    check_cmap(font, path, failures)
    order = set(font.getGlyphOrder())
    for name in DEAD:
        expect(failures, f"{path.name} dead {name}", name in order, False)
    expected_glyphs = 1314 if info["italic"] else 1611
    expect(failures, f"{path.name} glyph count", len(order), expected_glyphs)
    if "CFF " in font:
        check_cff(font, path, info, failures)
    else:
        check_ttf(font, path, info, failures)


def composite_depth(font, name):
    glyph = font["glyf"][name]
    if not glyph.isComposite():
        return 0
    return 1 + max(composite_depth(font, part.glyphName) for part in glyph.components)


def check_variable(font, path, failures):
    label = path.name
    style = "Roman" if "Roman" in label else "Italic"
    suffix = "" if style == "Roman" else " Italic"
    ps = f"VaeliiMonoVariable-{style}"
    names = font["name"]
    expect(failures, f"{label} name 1", names.getDebugName(1), "Vaelii Mono Variable")
    expect(failures, f"{label} name 2", names.getDebugName(2), style if style == "Italic" else "Regular")
    expect(failures, f"{label} name 4", names.getDebugName(4), f"Vaelii Mono Variable{suffix}")
    expect(failures, f"{label} name 6", names.getDebugName(6), ps)
    expect(failures, f"{label} name 16", names.getDebugName(16), "Vaelii Mono Variable")
    expect(failures, f"{label} name 17", names.getDebugName(17), style if style == "Italic" else "Regular")
    expect(failures, f"{label} name 21", names.getDebugName(21), "Vaelii Mono Variable")
    expect(failures, f"{label} name 22", names.getDebugName(22), style if style == "Italic" else "Regular")
    expect(failures, f"{label} name 3", names.getDebugName(3), f"1.000;{VENDOR};{ps}")

    axes = font["fvar"].axes
    expect(failures, f"{label} axis count", len(axes), 1)
    expect(failures, f"{label} axis tag", axes[0].axisTag, "wght")
    expect(
        failures,
        f"{label} axis range",
        (axes[0].minValue, axes[0].defaultValue, axes[0].maxValue),
        (200, 400, 900),
    )
    instances = {
        round(instance.coordinates["wght"]): instance.subfamilyNameID
        for instance in font["fvar"].instances
    }
    expect(failures, f"{label} instances", sorted(instances), sorted(WEIGHTS.values()))
    expect(
        failures,
        f"{label} ExtraLight instance",
        names.getDebugName(instances[200]),
        f"ExtraLight{suffix}",
    )

    stat = font["STAT"].table
    expect(
        failures,
        f"{label} STAT axis",
        names.getDebugName(stat.DesignAxisRecord.Axis[0].AxisNameID),
        "Weight",
    )
    values = {
        round(value.NominalValue): value
        for value in stat.AxisValueArray.AxisValue
    }
    for weight, nominal in WEIGHTS.items():
        value = values.get(nominal)
        if value is None:
            failures.append((label, "STAT missing", weight))
            continue
        expect(failures, f"{label} STAT {weight}", names.getDebugName(value.ValueNameID), weight)
    regular = values.get(400)
    black = values.get(900)
    expect(failures, f"{label} STAT Regular flags", getattr(regular, "Flags", None), 0x2)
    expect(
        failures,
        f"{label} STAT Black nominal",
        getattr(black, "NominalValue", None),
        900,
    )
    expect(
        failures,
        f"{label} STAT Black range",
        getattr(black, "RangeMinValue", None),
        800,
    )

    expect(failures, f"{label} HVAR", "HVAR" in font, True)
    avar = font["avar"].segments.get("wght")
    expect(failures, f"{label} avar axis", avar is not None, True)
    if avar is not None:
        expect(
            failures,
            f"{label} avar endpoints",
            (avar.get(-1.0), avar.get(0.0), avar.get(1.0)),
            (-1.0, 0.0, 1.0),
        )
        points = sorted(avar.items())
        expect(
            failures,
            f"{label} avar monotonic",
            all(low[1] <= high[1] for low, high in zip(points, points[1:])),
            True,
        )
    mvar = {record.ValueTag: record.VarIdx for record in font["MVAR"].table.ValueRecord}
    for tag in ("cpht", "xhgt", "stro"):
        expect(failures, f"{label} MVAR {tag}", tag in mvar, True)
    expect(failures, f"{label} MVAR VarIdx", len(set(mvar.values())), len(mvar))
    expect(failures, f"{label} name 25", names.getDebugName(25), "VaeliiMonoVariable")
    for instance in font["fvar"].instances:
        weight = round(instance.coordinates["wght"])
        weight_name = next(
            name for nominal, _, _, _, name in WEIGHT_ROWS if nominal == weight
        )
        stem = weight_name
        if style == "Italic":
            stem = "It" if weight_name == "Regular" else f"{weight_name}It"
        expect(
            failures,
            f"{label} instance PS {weight}",
            names.getDebugName(instance.postscriptNameID),
            f"VaeliiMonoVariable-{stem}",
        )

    os2 = font["OS/2"]
    expect(failures, f"{label} OS/2 weight", os2.usWeightClass, 400)
    expect(failures, f"{label} OS/2 vendor", os2.achVendID, VENDOR)
    expect(failures, f"{label} OS/2 xAvg", os2.xAvgCharWidth, 600)
    expect(failures, f"{label} OS/2 panose", os2.panose.bWeight, 5)
    expect(failures, f"{label} OS/2 cap", os2.sCapHeight, 656)

    extreme = "ExtraLight" if style == "Roman" else "ExtraLightIt"
    black = "Black" if style == "Roman" else "BlackIt"
    regular = "Regular" if style == "Roman" else "It"
    head = font["head"]
    hhea = font["hhea"]
    for face in (extreme, black, regular):
        static = TTFont(ROOT / "build/OTF" / f"VaeliiMono-{face}.otf")
        expect(
            failures,
            f"{label} head xMin vs {face}",
            head.xMin <= static["head"].xMin,
            True,
        )
        expect(
            failures,
            f"{label} head yMin vs {face}",
            head.yMin <= static["head"].yMin,
            True,
        )
        expect(
            failures,
            f"{label} head xMax vs {face}",
            head.xMax >= static["head"].xMax,
            True,
        )
        expect(
            failures,
            f"{label} head yMax vs {face}",
            head.yMax >= static["head"].yMax,
            True,
        )
        expect(
            failures,
            f"{label} hhea minLSB vs {face}",
            hhea.minLeftSideBearing <= static["hhea"].minLeftSideBearing,
            True,
        )
        expect(
            failures,
            f"{label} hhea minRSB vs {face}",
            hhea.minRightSideBearing <= static["hhea"].minRightSideBearing,
            True,
        )
        expect(
            failures,
            f"{label} hhea xMaxExtent vs {face}",
            hhea.xMaxExtent >= static["hhea"].xMaxExtent,
            True,
        )

    depth = max(composite_depth(font, name) for name in font.getGlyphOrder())
    expect(failures, f"{label} composite depth", depth, 1)
    static = TTFont(ROOT / "build/OTF" / f"VaeliiMono-{regular}.otf")
    expect(
        failures,
        f"{label} glyph set",
        set(font.getGlyphOrder()),
        set(static.getGlyphOrder()),
    )
    check_gdef(font, path, failures)
    check_features(font, path, failures)
    check_license(font, path, failures)
    check_timestamps(font, path, failures)
    check_cmap(font, path, failures)


def check_woff2(failures):
    paths = sorted((ROOT / "build/OTF").glob("*.woff2"))
    expect(failures, "woff2 count", len(paths), 14)
    for path in paths:
        font = TTFont(path)
        otf = TTFont(path.with_suffix(".otf"))
        expect(failures, f"{path.name} flavor", font.flavor, "woff2")
        expect(
            failures,
            f"{path.name} PostScript name",
            font["name"].getDebugName(6),
            otf["name"].getDebugName(6),
        )
        expect(
            failures,
            f"{path.name} glyph count",
            len(font.getGlyphOrder()),
            len(otf.getGlyphOrder()),
        )
        expect(failures, f"{path.name} COLR", "COLR" in font, True)
        for tag in otf.keys():
            if tag in ("GlyphOrder", "head"):
                continue
            expect(
                failures,
                f"{path.name} table {tag}",
                font.reader[tag],
                otf.reader[tag],
            )
        for attribute in (
            "fontRevision",
            "unitsPerEm",
            "created",
            "modified",
            "xMin",
            "yMin",
            "xMax",
            "yMax",
            "macStyle",
            "lowestRecPPEM",
            "fontDirectionHint",
            "indexToLocFormat",
            "glyphDataFormat",
        ):
            expect(
                failures,
                f"{path.name} head {attribute}",
                getattr(font["head"], attribute),
                getattr(otf["head"], attribute),
            )
        expect(
            failures,
            f"{path.name} head flags",
            font["head"].flags & ~0x800,
            otf["head"].flags,
        )
        check_timestamps(font, path, failures)


def main():
    fonts = fontset.all_fonts()
    failures = []
    for path in fontset.OTF + fontset.TTF:
        check_static(TTFont(path), path, failures)
    for path in fontset.VAR:
        check_variable(TTFont(path), path, failures)
    check_woff2(failures)
    if failures:
        for failure in failures:
            print("FAIL", failure)
        return 1
    print(
        f"ok: {len(fontset.OTF)} OTF, {len(fontset.TTF)} TTF, "
        f"{len(fontset.VAR)} VF, 14 WOFF2; names, CFF widths, GDEF, STAT, "
        f"MVAR, hinting, WOFF2 tables and head timestamps"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
