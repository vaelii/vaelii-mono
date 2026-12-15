"""The built fonts, with the counts the build promises."""

from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OTF = sorted((ROOT / "build/OTF").glob("*.otf"))
TTF = sorted((ROOT / "build/TTF").glob("*.ttf"))
VAR = sorted((ROOT / "build/VAR").glob("*.ttf"))


def all_fonts():
    counts = (len(OTF), len(TTF), len(VAR))
    if counts != (14, 14, 2):
        raise SystemExit(
            "expected 14 OTF, 14 TTF and 2 VF in build/; "
            f"found {counts[0]}, {counts[1]}, {counts[2]}; run make"
        )
    return OTF + TTF + VAR
