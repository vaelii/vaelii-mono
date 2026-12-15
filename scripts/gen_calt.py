#!/usr/bin/env python3
"""Generate ligatures.fea from sources/ligatures.json.

Compressed entries become the multi-lookup LIG rules ported from the
Hasklig/Fira Code calt generator; wide entries become plain ligature
substitutions.

The compressed rule templates come from gen_calt.clj (Hasklig), which carries
this notice:

  Modified 2016 under the terms of SIL for use in Hasklig. Ian Tuomi.
  Copyright (c) 2014, Nikita Prokopov http://tonsky.me
  with Reserved Font Name Fira Code.
  Copyright (c) 2014, Mozilla Foundation https://mozilla.org/
  with Reserved Font Name Fira Sans.
  Copyright (c) 2014, Mozilla Foundation https://mozilla.org/
  with Reserved Font Name Fira Mono.
  Copyright (c) 2014, Telefonica S.A.

  This Font Software is licensed under the SIL Open Font License, Version 1.1.
"""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SOURCE = ROOT / "sources/ligatures.json"
OUTPUT = ROOT / "sources/features/ligatures.fea"


def compressed_rule(entry):
    glyphs = entry["input"]
    name = entry["ligature"]
    if len(glyphs) == 2:
        a, b = glyphs
        return (
            f"  lookup {name} {{\n"
            f"    ignore sub {a} {a}' {b};\n"
            f"    ignore sub {a}' {b} {b};\n"
            f"    sub LIG {b}' by {name};\n"
            f"    sub {a}'  {b}  by LIG;\n"
            f"  }} {name};"
        )
    if len(glyphs) == 3:
        a, b, c = glyphs
        return (
            f"  lookup {name} {{\n"
            f"    ignore sub {a} {a}' {b} {c};\n"
            f"    ignore sub {a}' {b} {c} {c};\n"
            f"    sub LIG LIG {c}' by {name};\n"
            f"    sub LIG  {b}' {c}  by LIG;\n"
            f"    sub {a}'   {b}  {c}  by LIG;\n"
            f"  }} {name};"
        )
    raise ValueError(f"compressed ligature {entry['text']!r} has {len(glyphs)} glyphs")


def wide_rule(entry):
    name = entry["ligature"]
    inputs = " ".join(entry["input"])
    return (
        f"  lookup {name} {{\n"
        f"    sub {inputs} by {name};\n"
        f"  }} {name};"
    )


def build(entries):
    # Longest inputs first; sorted() is stable, so equal lengths keep JSON order.
    ordered = sorted(entries, key=lambda entry: len(entry["input"]), reverse=True)
    blocks = []
    for entry in ordered:
        kind = entry["kind"]
        if kind == "compressed":
            blocks.append(compressed_rule(entry))
        elif kind == "wide":
            blocks.append(wide_rule(entry))
        else:
            raise ValueError(f"unknown kind {kind!r} for {entry['text']!r}")
    return "feature calt {\n" + "\n\n".join(blocks) + "\n\n} calt;\n"


def main():
    data = json.loads(SOURCE.read_text(encoding="utf-8"))
    text = build(data["ligatures"])
    OUTPUT.write_text(text, encoding="utf-8")
    print(f"{OUTPUT}: {text.count('  lookup ')} lookups")


if __name__ == "__main__":
    main()
