#!/usr/bin/env python3
"""Move the variable fonts' weight default from 200 to 400.

fontmake builds the VF with ExtraLight as the default because the sparse
Regular master cannot be a default source. The instancer rebases the
variation data at wght 400 and keeps the 200-900 range. The STAT table is
rebuilt with one named value per weight so style linking sees the same
seven weights as the fvar instances. The axis and value names reuse the
fvar name IDs, the weight values use weight-only names, and the Black
value takes the fvar 900 as its nominal value. The head bbox and hhea
side bearings are widened to cover the whole variation space.
"""

import copy
import sys
from pathlib import Path

from fontTools.otlLib.builder import buildStatTable
from fontTools.pens.boundsPen import BoundsPen
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

from fontdata import WEIGHTS

ROOT = Path(__file__).resolve().parent.parent
VAR = ROOT / "build/VAR"


def weight_name_id(names, weight):
    """Return a name ID for the weight-only string, adding it if needed."""
    for record in names.names:
        if (
            record.platformID == 3
            and record.nameID >= 256
            and record.toUnicode() == weight
        ):
            return record.nameID
    return names.addName(weight)


def add_stat(font):
    names = font["name"]
    values = [
        {
            "nominalValue": nominal,
            "rangeMinValue": low,
            "rangeMaxValue": high,
            "name": weight_name_id(names, weight),
            "flags": flags,
        }
        for nominal, low, high, flags, weight in WEIGHTS
    ]
    buildStatTable(
        font,
        [
            {
                "tag": "wght",
                "name": font["fvar"].axes[0].axisNameID,
                "ordering": 0,
                "values": values,
            }
        ],
        elidedFallbackName=2,
    )


def set_vf_bounds(font):
    """Widen head bbox and hhea side bearings to cover every instance."""
    x_min = y_min = None
    x_max = y_max = None
    min_lsb = min_rsb = x_max_extent = None
    for weight in (200, 400, 900):
        instance = copy.deepcopy(font)
        instantiateVariableFont(instance, {"wght": weight}, inplace=True)
        glyph_set = instance.getGlyphSet()
        for name in instance.getGlyphOrder():
            pen = BoundsPen(glyph_set)
            glyph_set[name].draw(pen)
            if pen.bounds is None:
                continue
            x0, y0, x1, y1 = pen.bounds
            x_min = x0 if x_min is None else min(x_min, x0)
            y_min = y0 if y_min is None else min(y_min, y0)
            x_max = x1 if x_max is None else max(x_max, x1)
            y_max = y1 if y_max is None else max(y_max, y1)
            lsb = x0
            rsb = instance["hmtx"][name][0] - x1
            min_lsb = lsb if min_lsb is None else min(min_lsb, lsb)
            min_rsb = rsb if min_rsb is None else min(min_rsb, rsb)
            x_max_extent = x1 if x_max_extent is None else max(x_max_extent, x1)

    font["head"].xMin = round(x_min)
    font["head"].yMin = round(y_min)
    font["head"].xMax = round(x_max)
    font["head"].yMax = round(y_max)
    font["hhea"].minLeftSideBearing = round(min_lsb)
    font["hhea"].minRightSideBearing = round(min_rsb)
    font["hhea"].xMaxExtent = round(x_max_extent)


def fix_default_metrics(font):
    """Set the OS/2 values that belong to the new 400 default."""
    os2 = font["OS/2"]
    os2.usWeightClass = 400
    os2.achVendID = "VAEL"
    os2.xAvgCharWidth = 600
    os2.panose.bWeight = 5
    os2.sCapHeight = 656


def main():
    paths = sorted(VAR.glob("*VF.ttf"))
    if not paths:
        raise SystemExit(f"no variable fonts in {VAR}")
    for path in paths:
        font = TTFont(path)
        axis = font["fvar"].axes[0]
        if axis.axisTag != "wght":
            raise SystemExit(f"{path}: unexpected axis {axis.axisTag}")
        instantiateVariableFont(
            font,
            {"wght": (axis.minValue, 400, axis.maxValue)},
            inplace=True,
        )
        fix_default_metrics(font)
        add_stat(font)
        set_vf_bounds(font)
        # fontTools recalculates head and hhea from the default instance on
        # save, which would undo the union computed above.
        font.recalcBBoxes = False
        font.save(path)
        print(f"{path.name}: wght default 400, STAT weights 200-900")
    return 0


if __name__ == "__main__":
    sys.exit(main())
