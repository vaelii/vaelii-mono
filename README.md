# Vaelii Mono

Vaelii Mono is a monospaced typeface for code, with ligatures for common
programming operators. It is a modified version of [Hasklig], which extends
[Source Code Pro] with ligatures. Vaelii LLC maintains the family.

![Vaelii Mono basic characters, Clojure and symbolic-language examples](docs/glyphs.svg)

The family has 14 styles from ExtraLight to Black, with italics, and 11
ligature sequences for Clojure and common operators. The drawn symbols
carry Fira Math's 72-unit stroke at the Regular, and the set-theory symbols
follow Fira's proportions. The source builds; binary fonts are not
tracked. The font software is under the SIL Open Font License 1.1; see
[License](#license) for the reserved names.

## Weights

| `wght` | Roman | Italic |
| --- | --- | --- |
| 200 | ExtraLight | ExtraLight Italic |
| 300 | Light | Light Italic |
| 400 | Regular | Italic |
| 500 | Medium | Medium Italic |
| 600 | Semibold | Semibold Italic |
| 700 | Bold | Bold Italic |
| 900 | Black | Black Italic |

The two variable fonts carry one `wght` axis from 200 to 900, and the
Regular (400) is the default; their STAT table names the seven weights.
Every style uses 1000 units per em; text glyphs use a 600-unit advance and
the badges 1200. The italic files use the PostScript suffix `It`; the
Regular Italic is `VaeliiMono-It.otf`. The Roman styles carry Greek and
Cyrillic; the Italic styles omit them (249 codepoints), and those runs fall
back to the next family. `scripts/build.sh` writes CFF OTFs and glyf TTFs
to `build/OTF` and `build/TTF`; `scripts/buildVFs.sh` writes the glyf
variable fonts to `build/VAR`. The family carries 11 `calt` ligatures, the
seven `ss` stylistic sets in the table below, and 16 PUA badge glyphs at
U+E100-E10F.

## Stylistic sets

The family carries Source Code Pro's seven stylistic sets. The Roman and
Italic fonts differ where Source Code Pro has no italic alternate.

| Set | Roman | Italic |
| --- | --- | --- |
| `ss01` | hyphen, soft hyphen and hyphen-two alternates; asterisk alternate | same |
| `ss02` | simple a; cursive β | simple a |
| `ss03` | simple g; cursive θ; Serbian б | simple g |
| `ss04` | serifed i and l | not present |
| `ss05` | Sami Ŋ; cursive φ | Sami Ŋ |
| `ss06` | slashed dollar sign | same |
| `ss07` | alternate numeral one | same |

`salt` applies the available alternates together.

![Stylistic sets: base characters and alternates](docs/stylistic-sets.svg)

## Character variants

The family carries Source Code Pro's character variants and `cv18`, the
stock q. `cv03`, `cv05` and `cv13` are not present.

| Variant | Roman | Italic | What it does |
| --- | --- | --- | --- |
| `cv01` | yes | yes | simple a |
| `cv02` | yes | yes | simple g |
| `cv04` | yes | — | serifed i and l |
| `cv06` | yes | yes | Sami Ŋ |
| `cv07` | yes | — | cursive β |
| `cv08` | yes | — | cursive θ |
| `cv09` | yes | — | cursive φ |
| `cv10` | yes | — | Serbian б |
| `cv11` | yes | — | Cyrillic breve |
| `cv12` | yes | yes | slashed zero |
| `cv14` | yes | yes | typographic hyphen |
| `cv15` | yes | yes | typographic asterisk |
| `cv16` | yes | yes | slashed dollar sign |
| `cv17` | yes | yes | alternate numeral one |
| `cv18` | yes | yes | stock q |

![Character variants: base characters and alternates](docs/character-variants.svg)

## Ligatures

`sources/ligatures.json` is the source of truth. `scripts/gen_calt.py`
writes `sources/features/ligatures.fea` from it, and `scripts/gen_glyphs.py`
adds the wide composite glyphs to the four extreme masters.
`tests/test_ligatures.py` shapes every sequence in the built static and
variable fonts with `hb-shape`. `tests/test_alignment.py` checks the
expression and glossary stay on the 600-unit grid and that `#?`, `#'` and
`#_` stay two glyphs.

The sequences cover Clojure (`;;=>`, `;=>`), common operators (`->`, `->>`,
`==`, `..`, `...`), JavaScript and TypeScript arrows (`=>`), and the C
family (`&&`, `||`, `++`). The two- and three-cell sequences are compressed
ligatures; the wide glyphs keep the 600-unit grid. The sources drop the 46
unreachable Hasklig ligature glyphs and the two `mathnotslash` helpers,
leaving 1611 glyphs in the Roman faces and 1314 in the Italic.
[LIGATURES.md](LIGATURES.md) records why each sequence ships, why the rest of
Hasklig's set does not, and why the common sequences in other fonts are
absent.

![Ligature sequences in Roman and italic](docs/ligatures.svg)

## Letters

The q is hand-drawn in the four extreme masters. Its shape is inspired by
[Atkinson Hyperlegible]'s q. The top edge runs flat from the terminal's top
corner, then turns up into the stem. `scripts/gen_hooked_q.py` generated
the initial hook and is kept for reference; do not run it after hand edits,
because it rebuilds q from `q.alt`. The stock q stays as `q.alt` behind
`cv18`. The q's tail copies the foot of the lowercase l: a rounded outer
curve and a diagonal cut, at the descender depth.

![The q and a pangram in all 14 styles](docs/letters.svg)

## Symbols

The font carries the twelve math symbols the Vaelii language uses:
`¬ ∃ ∧ ∘ ⇒ − ⊆ ∈ ∀ ∅ ≠ ⊂`. `scripts/gen_symbols.py` draws `¬`, `∧`,
`∘`, `⊆` and `∈` in the four extreme masters and raises and widens the
stock `⇒` onto the math axis. `scripts/gen_math.py` adds `⊂`, `∅` and
`≠`; `≠` composes the stock equal sign with a not-slash at Fira Math's
60-degree angle. The drawn symbols follow Fira Math's proportions and
72-unit stroke at the Regular; Vaelii draws its own outlines. `∃`, `∀`
and `−` keep their stock outlines. The other math codepoints keep the
stock Hasklig/Source Code Pro glyphs where they exist and are absent
where the stock font has none.

`CATEGORIES` in `scripts/gen_math.py` is the list the card and
`tests/test_symbols.py` read; the test checks every codepoint at 600
units and the optical centre of the twelve. `scripts/make_math_compare.py`
compares them with the stock Hasklig Regular, aligned on the math axis.
The stock font has no glyph for `∧`, `∘`, `⊆`, `∈`, `∅` or `⊂`, so those
cells are empty.

![The twelve math symbols against the stock Hasklig glyphs](docs/math-symbols.svg)

## Badges

`scripts/gen_badges.py` draws the 16 browser badge glyphs U+E100-U+E10F at
1200 units (two cells) with 600 units of ink centred at y=278, the midpoint
of the parentheses. The browser sets them before a sentence as sentex icons,
where a sentex is the engine's sentence record: a circle for a fact, a square
for a rule and a diamond for a meta-sentex. The split squares are two half
glyphs under a composite base. `scripts/add_badge_colr.py` adds COLR v0
layers and a CPAL with the dark pair `#5d9cec`/`#ac92ec` and the light pair
`#1661c0`/`#4b20b6` to every built face; a renderer without COLR falls back
to the composite outline in the text colour. `tests/test_badges.py` checks
the PUA cmap, advance 1200, ink box (300, -22, 900, 578), centre 278 and the
COLR/CPAL layers in every static and variable font.

![Sentex badge glyphs](docs/badge-specimen.svg)

## Building

Requirements: [AFDKO] for `makeinstancesufo` and `otfautohint`, [fontmake]
for the statics and the variable fonts, [ttfautohint] for the static TTFs,
[HarfBuzz] for `hb-shape`, `hb-view` and the specimen cards,
`rsvg-convert` for the math comparison card, and brotli for woff2.
`make specimens` reads the stock Hasklig Regular from `HASKLIG_FONT`
(default `~/Library/Fonts/Hasklig-Regular.otf`).

```sh
python3 -m venv .venv
.venv/bin/pip install -r requirements.lock
make            # sources, instances, statics, VFs, GPOS patch, COLR and 14 woff2
make webfonts   # woff2 for all 14 styles
make test       # the eight tests
make specimens  # the README cards
```

CI runs `make test`; the workflow is `.github/workflows/test.yml`. The eight
tests are `test_ligatures.py`, `test_symbols.py`, `test_q_hook.py`,
`test_alignment.py`, `test_badges.py`, `test_marks.py`, `test_metadata.py` and
`test_vf_statics.py`. `requirements.lock` lists every Python package version;
`requirements.txt` keeps the direct dependencies for regenerating it. The
Makefile sets `SOURCE_DATE_EPOCH` to 2026-12-14 00:00 ET, so two builds of the
same sources produce the same `head` timestamps.

The `Makefile` runs the build scripts and puts the build in `build/`: OTFs
and TTFs in `build/OTF` and `build/TTF`, the variable fonts in `build/VAR`,
and the woff2 for all 14 styles in `build/OTF`. `make clean` removes
`build/`. `scripts/buildVFs.sh` runs `scripts/rebase_vf.py` to set the
`wght` default to 400, name the STAT weights and widen the `head`/`hhea`
bounds to the 200/400/900 instances. The script passes
`--no-check-compatibility` to fontmake because the sparse Regular master has
no anchors, and flattens nested components in the variable build.
`scripts/patch_static_gpos.py` copies the variable font's GPOS and GDEF at
each static's weight into that static: the per-weight mark sidecars are stale
at some weights, so the Regular's mark feature covers 394 base records
against 502 in the variable font. The static build runs `otfautohint` on each
OTF and fontmake's `-a` (`ttfautohint`) on each TTF; the variable fonts are
unhinted.

The source tree is `sources/`: `Roman/` and `Italic/` hold the UFO masters,
instances and family features; `features/` holds the shared feature files;
`sources/ligatures.json` is the ligature config; `emoji/` holds the upstream
`.ai` art for the emoji glyphs, which the build does not consume. The tests
are in `tests/`.

## License

Vaelii Mono is Font Software under the SIL Open Font License, Version 1.1.
The full license and copyright notices are in [LICENSE](LICENSE). Vaelii
Mono is a modified version of Hasklig, which is a modified version of
Source Code Pro; the license retains Adobe's Source Code Pro copyright and
Reserved Font Name. Hasklig carries no separate copyright or Reserved Font
Name.

The family carries two Reserved Font Names:

- `Source`, reserved by Adobe; Vaelii Mono does not use it as a font name.
- `Vaelii`, reserved by Vaelii LLC for the modifications. A modified version
  must not use `Vaelii` as its primary font name without written permission.

The OFL requires the font software, modified or not, to be distributed
entirely under the OFL. The font software in this repository is under the
OFL. The Vaelii engine is a separate project under the SSPL, and no engine
code is in this repository.

Adobe and Source are trademarks of Adobe. Vaelii Mono is a modified version
and is not affiliated with or endorsed by Adobe.

## Provenance

The source is Hasklig at commit `5344dc892cf93d5dedd7be1efd72a62adda90436`
(2021-02-12), the last upstream commit at the time of import. Hasklig's
last Source Code Pro sync is commit `c3bf2c75` (2020-11-17), which carries
Source Code Pro Roman 2.032, Italic 1.052 and VAR 1.012. Source Code Pro
2.038 (2021-01-15) fixes faulty style linking in the variable fonts and
carries the diacritics GSUB fix this family imports. Source Code Pro 2.042
(2023-04-12) recompiles the statics to match the variable fonts. That
recompile is not part of this family. Hasklig is by Ian Tuomi and Teo
Tuominen, and extends Source Code Pro by Paul D. Hunt (Adobe). The math
symbols follow [Fira Math] by Xiangdong Zeng; Vaelii draws its own
outlines. The q's hook is inspired by [Atkinson Hyperlegible] by the
Braille Institute of America. Vaelii LLC renamed the family and maintains
it. The release history is in [FONTLOG.txt](FONTLOG.txt).

## Credits

- Source Code Pro: Paul D. Hunt, Adobe.
- Hasklig: Ian Tuomi, Teo Tuominen.
- Fira Math: Xiangdong Zeng. The math symbol proportions, not-sign angles
  and the `⊂` and `⊆` curves follow it.
- Atkinson Hyperlegible: Braille Institute of America. The q's hook is
  inspired by it.
- Vaelii Mono: Vaelii LLC.

[Hasklig]: https://github.com/i-tu/Hasklig
[Source Code Pro]: https://github.com/adobe-fonts/source-code-pro
[Fira Math]: https://github.com/firamath/firamath
[Atkinson Hyperlegible]: https://www.brailleinstitute.org/freefont/
[AFDKO]: https://github.com/adobe-type-tools/afdko
[fontmake]: https://github.com/googlefonts/fontmake
[ttfautohint]: https://www.freetype.org/ttfautohint/
[HarfBuzz]: https://github.com/harfbuzz/harfbuzz
