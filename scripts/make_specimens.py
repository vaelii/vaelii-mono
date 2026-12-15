#!/usr/bin/env python3
"""Generate the README specimen cards from the built fonts.

The cards use the Vaelii site's dark palette, its logo mark and its
parentheses coloured by nesting depth. Text is converted to paths with
hb-view, so the SVGs render without the font installed.
"""

import json
import re
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path

from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parent.parent
ROMAN = ROOT / "build/OTF/VaeliiMono-Regular.otf"
ITALIC = ROOT / "build/OTF/VaeliiMono-It.otf"
OUT = ROOT / "docs"

NS = "{http://www.w3.org/2000/svg}"
XLINK = "{http://www.w3.org/1999/xlink}href"

BG = "#0c0d11"
BORDER = "#262a3b"
TEXT = "#e7e9f0"
INK = "#c7cad3"
MUTED = "#9aa1b4"
COMMENT = "#656b7b"
FAINT = "#848ba3"
ACCENT = "#a78bfa"
TYPE = "#f5d992"
PRED = "#fd9952"
PRED_N = "#f5775c"
CONN = "#a0d468"
VAR = "#6b7183"
IND = "#ac92ec"
CONTEXT = "#5d9cec"
CLJ_DEF = "#86cefa"
CLJ_FN = "#7fffd3"
CLJ_LOCAL = "#eddd82"
CLJ_STR = "#ffa079"
CLJ_KW = "#01ffff"
PARENS = [
    "#ed5565", "#fc6e51", "#ffce54", "#a0d468", "#48cfad",
    "#4fc1e9", "#5d9cec", "#ac92ec", "#ec87c0",
]
ROLES = {
    "type": TYPE,
    "pred": PRED,
    "pred-n": PRED_N,
    "conn": CONN,
    "ind": IND,
    "var": VAR,
    "name": CLJ_DEF,
    "ns": CLJ_FN,
    "local": CLJ_LOCAL,
    "plain": TEXT,
    "context": CONTEXT,
}
SYMBOLIC = {
    "parentOf": "pred",
    "grandparentOf": "pred",
    "likes": "pred",
    "=": "pred",
    "person": "type",
    "forall": "type",
    "exists": "type",
    "implies": "conn",
    "and": "conn",
    "or": "conn",
    "not": "conn",
    "AdaEx": "ind",
    "BenEx": "ind",
    "CalEx": "ind",
    "RexEx": "ind",
    "comment": "pred",
    "exceptWhen": "pred",
    "dead": "type",
    "organism": "type",
    "mortal": "type",
    "alive": "type",
    "typeLargerThan": "pred",
    "mammal": "type",
    "insect": "type",
    "∈": "context",
    "CxSize": "context",
    "CxKinship": "context",
    "CxBiology": "context",
    "CxUniverse": "context",
}
CLOJURE = {
    "defn-": "name",
    "records-of": "name",
    "map": "name",
    "filter": "name",
    "some?": "name",
    "get-sentex": "name",
    "->>": "plain",
    "#": "plain",
    "p": "ns",
    "kb": "local",
    "handles": "local",
    "%": "local",
}
TOKEN = re.compile(
    r'"(?:\\.|[^"\\])*"'  # string
    r"|;[^\n]*"  # comment
    r"|[()\[\]{}]"  # delimiter
    r"|\s+"  # whitespace
    r"|[-+]?\d+(?:/\d+|\.\d+)?"  # number
    r'|[^\s()\[\]{}";]+'  # symbol, keyword or variable
)
SANS = (
    "'Atkinson Hyperlegible Next', ui-sans-serif, system-ui, "
    "-apple-system, 'Segoe UI', sans-serif"
)

LOGO = """<g transform="translate(48 32) scale(1.25)">
  <line x1="4" y1="26.39" x2="28" y2="26.39" stroke="url(#logo-rb)" stroke-width="2.3"/>
  <path fill="#ac92ec" d="M 6.25 24.8 L 13.35 12.5 L 14.47 13.15 L 14.4 8.38 L 10.23 10.7 L 11.35 11.35 L 4.25 23.65 z"/>
  <path fill="#ac92ec" d="M 27.75 23.65 L 20.65 11.35 L 21.77 10.7 L 17.6 8.38 L 17.53 13.15 L 18.65 12.5 L 25.75 24.8 z"/>
  <circle cx="16" cy="5.61" r="3.2" fill="#967adc"/>
  <circle cx="4" cy="26.39" r="3.2" fill="#967adc"/>
  <circle cx="28" cy="26.39" r="3.2" fill="#967adc"/>
</g>"""

DEFS = """<defs>
  <linearGradient id="logo-rb" gradientUnits="userSpaceOnUse" x1="7.2" y1="26.39" x2="24.8" y2="26.39">
    <stop offset="0" stop-color="#ef4444"/>
    <stop offset="0.17" stop-color="#f97316"/>
    <stop offset="0.33" stop-color="#eab308"/>
    <stop offset="0.5" stop-color="#22c55e"/>
    <stop offset="0.67" stop-color="#14b8a6"/>
    <stop offset="0.83" stop-color="#3b82f6"/>
    <stop offset="1" stop-color="#8b5cf6"/>
  </linearGradient>
  <linearGradient id="rule-rb" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0" stop-color="#ed5565"/>
    <stop offset="0.125" stop-color="#fc6e51"/>
    <stop offset="0.25" stop-color="#ffce54"/>
    <stop offset="0.375" stop-color="#a0d468"/>
    <stop offset="0.5" stop-color="#48cfad"/>
    <stop offset="0.625" stop-color="#4fc1e9"/>
    <stop offset="0.75" stop-color="#5d9cec"/>
    <stop offset="0.875" stop-color="#ac92ec"/>
    <stop offset="1" stop-color="#ec87c0"/>
  </linearGradient>
</defs>"""


def num(value):
    text = f"{value:.2f}".rstrip("0").rstrip(".")
    return "0" if text in ("-0", "") else text


def shape(font, text, features):
    command = [
        "hb-shape",
        "--output-format=json",
        f"--features={features}",
        "--",
        str(font),
        text,
    ]
    return json.loads(subprocess.check_output(command, text=True))


def view(font, text, size, features):
    command = [
        "hb-view",
        "--output-format=svg",
        f"--font-size={size}",
        f"--features={features}",
        "--foreground=000000",
        "--background=00000000",
        "--margin=0",
        "--",
        str(font),
        text,
    ]
    return subprocess.check_output(command, text=True)


def extract(svg):
    root = ET.fromstring(svg)
    definitions = {}
    for group in root.iter(NS + "g"):
        name = group.get("id")
        if name and name.startswith("glyph-"):
            definitions[name] = [
                path.get("d") for path in group.iter(NS + "path") if path.get("d")
            ]
    uses = []
    for use in root.iter(NS + "use"):
        href = use.get(XLINK) or use.get("href")
        if href:
            uses.append((href.lstrip("#"), float(use.get("x", "0"))))
    return definitions, uses


def run(font, text, size, color, features, x, baseline):
    definitions, uses = extract(view(font, text, size, features))
    paths = []
    for glyph, offset in uses:
        for path in definitions.get(glyph, []):
            paths.append(
                f'<path d="{path}" transform="translate({num(offset)},0)"/>'
            )
    advance = sum(glyph["ax"] for glyph in shape(font, text, features)) * size / 1000
    group = (
        f'<g fill="{color}" transform="translate({num(x)},{num(baseline)})">'
        + "".join(paths)
        + "</g>"
    )
    return group, advance


def rich(font, text, size, x, baseline, roles=None, string_color=TEXT,
         keyword_color=PRED, depth=0):
    roles = roles or {}
    parts = []
    for token in TOKEN.findall(text):
        if token in "([{":
            color = PARENS[depth % len(PARENS)]
            depth += 1
        elif token in ")]}":
            depth = max(0, depth - 1)
            color = PARENS[depth % len(PARENS)]
        elif token.isspace():
            color = TEXT
        elif token.startswith('"'):
            color = string_color
        elif token.startswith(";"):
            color = COMMENT
        elif token.startswith("?"):
            color = VAR
        elif token.startswith(":"):
            color = keyword_color
        elif token == ",":
            color = TEXT
        elif re.fullmatch(r"[-+]?\d+(?:/\d+|\.\d+)?", token):
            color = TEXT
        elif "/" in token and not token.startswith(":"):
            namespace, _, name = token.partition("/")
            for piece in (namespace, "/", name):
                if piece == "/":
                    color = ROLES["local"]
                elif piece in roles:
                    color = ROLES[roles[piece]]
                else:
                    color = INK
                group, advance = run(font, piece, size, color, "calt", x, baseline)
                parts.append(group)
                x += advance
            continue
        elif token in roles:
            color = ROLES[roles[token]]
        else:
            color = INK
        group, advance = run(font, token, size, color, "calt", x, baseline)
        if not token.isspace():
            parts.append(group)
        x += advance
    return "".join(parts)


def label(text, x, y, color=FAINT, size=10, spacing=1.5, anchor="start"):
    return (
        f'<text x="{x}" y="{y}" fill="{color}" font-size="{size}" '
        f'letter-spacing="{spacing}" text-anchor="{anchor}">{text}</text>'
    )


def header(title, subtitle, meta):
    return (
        LOGO
        + f'<text x="104" y="58" fill="{TEXT}" font-size="20" '
        f'font-weight="600" letter-spacing="2.5">{title}</text>'
        + f'<text x="104" y="78" fill="{FAINT}" font-size="11" '
        f'letter-spacing="2">{subtitle}</text>'
        + label(meta, 952, 58, size=11, spacing=1.5, anchor="end")
        + '<rect x="48" y="96" width="120" height="2" fill="url(#rule-rb)"/>'
    )


def card_open(width, height):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" '
        f'height="{height}" viewBox="0 0 {width} {height}" '
        f'font-family="{SANS}">'
        + DEFS
        + f'<rect x="1" y="1" width="{width - 2}" height="{height - 2}" '
        f'rx="18" fill="{BG}" stroke="{BORDER}" stroke-width="2"/>'
    )


def glyphs_card():
    punctuation = "!\"#$%&'()*+,-./:;<=>?@[\\]^_`{|}~"
    code = [
        "(defn- records-of",
        "  [kb handles]",
        "  (->> handles (map #(p/get-sentex (:records kb) %)) (filter some?)))",
        '{:family "Vaelii Mono", :weights 14, :ligatures 11, :units 600}',
    ]
    symbolic = [
        (chr(0xE100), "#ffce54", "(typeLargerThan mammal insect) ∈ CxSize"),
        (chr(0xE102), "#5d9cec", "(implies (organism ?x) (mortal ?x)) ∈ CxBiology"),
        (chr(0xE100), "#ffce54", "(mortal RexEx) ∈ CxUniverse"),
    ]
    parts = [card_open(1000, 880)]
    parts.append(
        header(
            "VAELII MONO",
            "BASIC CHARACTERS · CLOJURE · SYMBOLIC LANGUAGE · ROMAN + ITALIC",
            "600 UNITS · 14 STYLES",
        )
    )
    parts.append(run(ROMAN, "Vaelii Mono", 56, TEXT, "calt", 48, 190)[0])
    parts.append(run(ITALIC, "Vaelii Mono", 56, ACCENT, "calt", 520, 190)[0])
    parts.append(label("ROMAN", 48, 214, size=11))
    parts.append(label("ITALIC", 520, 214, size=11))
    parts.append(run(ROMAN, "ABCDEFGHIJKLMNOPQRSTUVWXYZ", 40, TEXT, "calt", 48, 300)[0])
    parts.append(run(ROMAN, "abcdefghijklmnopqrstuvwxyz", 40, TEXT, "calt", 48, 356)[0])
    parts.append(run(ROMAN, "0123456789", 32, TEXT, "calt", 48, 412)[0])
    parts.append(run(ROMAN, punctuation, 32, TEXT, "calt", 48, 458)[0])
    parts.append(label("CLOJURE", 48, 520, size=11, spacing=2))
    depth = 0
    for index, line in enumerate(code):
        parts.append(
            rich(
                ROMAN, line, 16, 48, 556 + index * 30,
                roles=CLOJURE,
                string_color=CLJ_STR,
                keyword_color=CLJ_KW,
                depth=depth,
            )
        )
        depth += sum(line.count(bracket) for bracket in "([{")
        depth -= sum(line.count(bracket) for bracket in ")]}")
    parts.append(label("SYMBOLIC LANGUAGE", 48, 700, size=11, spacing=2))
    for index, (badge, badge_color, line) in enumerate(symbolic):
        baseline = 736 + index * 34
        parts.append(run(ROMAN, badge, 20, badge_color, "calt", 48, baseline)[0])
        parts.append(rich(ROMAN, line, 20, 72, baseline, roles=SYMBOLIC))
    parts.append("</svg>")
    return "".join(parts)


def ligatures_card():
    left = [";;=>", ";=>"]
    middle = ["->", "->>", "==", "..", "..."]
    right = ["=>", "&&", "||", "++"]
    code = "(some->> #_:a 1/2 ::db/id ~@x #?(:clj l1I O0))"
    parts = [card_open(1000, 480)]
    parts.append(
        header("VAELII MONO", "LIGATURES · ROMAN + ITALIC", "11 SEQUENCES · CALT")
    )
    parts.append(label("CLOJURE", 48, 120, size=12))
    parts.append(label("OPERATORS", 368, 120, size=12))
    parts.append(label("C-FAMILY", 688, 120, size=12))
    for column, sequences in ((48, left), (368, middle), (688, right)):
        for index, sequence in enumerate(sequences):
            baseline = 158 + index * 38
            parts.append(run(ROMAN, sequence, 22, MUTED, "-calt", column, baseline)[0])
            parts.append(
                run(ROMAN, sequence, 30, ACCENT, "calt", column + 150, baseline)[0]
            )
    parts.append(label("IN CONTEXT", 48, 370, size=12))
    parts.append(rich(ROMAN, code, 30, 48, 414))
    parts.append("</svg>")
    return "".join(parts)


def font_file(style, temps):
    # Every static carries COLR/CPAL, so hb-view needs a monochrome copy.
    if style == "Regular":
        return ROMAN
    if style == "It":
        return ITALIC
    path = ROOT / "build/OTF" / f"VaeliiMono-{style}.otf"
    path, tmp = monochrome(path)
    if tmp is not None:
        temps.append(tmp)
    return path


def letters_card():
    pangram = "The quick brown fox jumps over the lazy dog"
    weights = [
        ("EXTRA LIGHT", "ExtraLight", "ExtraLightIt"),
        ("LIGHT", "Light", "LightIt"),
        ("REGULAR", "Regular", "It"),
        ("MEDIUM", "Medium", "MediumIt"),
        ("SEMIBOLD", "Semibold", "SemiboldIt"),
        ("BOLD", "Bold", "BoldIt"),
        ("BLACK", "Black", "BlackIt"),
    ]
    parts = [card_open(1000, 760)]
    parts.append(
        header(
            "VAELII MONO",
            "LETTERS · THE Q AND A PANGRAM · ROMAN + ITALIC",
            "14 STYLES",
        )
    )
    temps = []
    for x, text in ((110, "ROMAN"), (180, "ITALIC"), (260, "PANGRAM")):
        parts.append(label(text, x, 122, size=11))
    for index, (name, roman, italic) in enumerate(weights):
        baseline = 170 + index * 82
        parts.append(label(name, 24, baseline, size=11))
        parts.append(
            run(font_file(roman, temps), "q", 64, TEXT, "calt", 110, baseline)[0]
        )
        parts.append(
            run(font_file(italic, temps), "q", 64, TEXT, "calt", 180, baseline)[0]
        )
        parts.append(
            run(font_file(roman, temps), pangram, 20, MUTED, "calt", 260, baseline)[0]
        )
    for tmp in temps:
        tmp.unlink()
    parts.append("</svg>")
    return "".join(parts)


def monochrome(path):
    """Return a COLR-free copy; hb-view rasterises a font with colour tables."""
    font = TTFont(path)
    if "COLR" not in font and "CPAL" not in font:
        return path, None
    for tag in ("COLR", "CPAL"):
        if tag in font:
            del font[tag]
    handle = tempfile.NamedTemporaryFile(suffix=".otf", delete=False)
    handle.close()
    font.save(handle.name)
    return Path(handle.name), Path(handle.name)


def main():
    global ROMAN, ITALIC
    for font in (ROMAN, ITALIC):
        if not font.is_file():
            raise SystemExit(f"missing {font}; run make first")
    ROMAN, roman_tmp = monochrome(ROMAN)
    ITALIC, italic_tmp = monochrome(ITALIC)
    try:
        OUT.mkdir(exist_ok=True)
        for name, content in (
            ("glyphs.svg", glyphs_card()),
            ("ligatures.svg", ligatures_card()),
            ("letters.svg", letters_card()),
        ):
            path = OUT / name
            path.write_text(content, encoding="utf-8")
            print(f"{path} ({path.stat().st_size} bytes)")
    finally:
        for tmp in (roman_tmp, italic_tmp):
            if tmp is not None:
                tmp.unlink()
    return 0


if __name__ == "__main__":
    sys.exit(main())
