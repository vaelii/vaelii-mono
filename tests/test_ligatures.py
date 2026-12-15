#!/usr/bin/env python3
"""Shape every configured ligature in every built font."""

import json
import subprocess
import sys
from pathlib import Path

import fontset
import hbshape

ROOT = Path(__file__).resolve().parent.parent
SIZES = (None, 11, 13, 16)


def expected(entry):
    if entry["kind"] == "wide":
        return [entry["ligature"]]
    return ["LIG"] * (entry["cells"] - 1) + [entry["ligature"]]


def main():
    data = json.loads((ROOT / "sources/ligatures.json").read_text(encoding="utf-8"))
    fonts = fontset.all_fonts()
    failures = []
    if len(data["ligatures"]) != 11:
        failures.append(("ligatures.json", "count", len(data["ligatures"]), 11))
    for font in fonts:
        for entry in data["ligatures"]:
            want = expected(entry)
            for size in SIZES:
                try:
                    items = hbshape.shape(
                        font, entry["text"], features="calt", size=size
                    )
                except (subprocess.CalledProcessError, ValueError) as error:
                    failures.append((font.name, entry["text"], size, str(error)))
                    continue
                names = [name for name, _advance in items]
                total = sum(advance for _name, advance in items)
                if names != want:
                    failures.append((font.name, entry["text"], size, names, want))
                if size is None and total != entry["cells"] * 600:
                    failures.append(
                        (
                            font.name,
                            entry["text"],
                            size,
                            "advance",
                            total,
                            entry["cells"] * 600,
                        )
                    )
    if failures:
        for failure in failures:
            print("FAIL", failure)
        return 1
    print(
        f"ok: {len(data['ligatures'])} ligatures x {len(fonts)} fonts x "
        f"{len(SIZES)} sizes"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
