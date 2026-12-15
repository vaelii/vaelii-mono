# Ligature decisions

Vaelii Mono is a Clojure-first monospaced font. A sequence ships if it
serves Clojure code or a common operator from Java, JavaScript, TypeScript
or the C family. The font does not try to serve every language. Haskell,
Rust, C++ and Kotlin need `::`, which is Clojure keyword auto-resolution.
C, JavaScript and Python need `//`, which is Clojure's division var; `/` is
the namespace separator. Haskell, R and Scala need `<-`, which Clojure does
not use. `/=` is Haskell's not-equal; Clojure writes `not=`.

`sources/ligatures.json` is the source of truth. `scripts/gen_calt.py`
writes `sources/features/ligatures.fea`. `tests/test_ligatures.py` shapes
every entry in the static and variable fonts at 11, 13 and 16 ppem;
`tests/test_alignment.py` checks the 600-unit grid and that the hash forms
stay two glyphs.

## Rules

### The four structural characters

- `#` starts every dispatch form: `#{}`, `#()`, `#"`, `#'`, `#_`, `#?`,
  `#?@`, `#:`, `#::`. No lookup spans a `#` and the form after it. The
  dispatch forms stay as separate characters.
- `::` is keyword auto-resolution. A ligature would hide the difference
  between `:foo` and `::foo`. It is not shipped; `vaelii/src` has 11.21
  hits per thousand lines.
- `/` is the namespace separator and the division var, which Clojure writes
  `clojure.core//`. `//` is not shipped.
- `,` is whitespace in Clojure. It gets no glyph and no ligature.

### Visual ligatures only

A visual ligature replaces two or more characters with a drawn form: `->`,
`==`, `;=>`. An identity substitution replaces the characters with a
composite that places the original glyphs at their cells. The shape does not
change, so the reader sees the same characters; the only effect is that the
token becomes one cluster, and two cursor stops collapse into one. Vaelii
Mono ships no identity substitutions. The set has 11 visual ligatures.

### Context rules

- `scripts/gen_calt.py` sorts the lookups by input length, longest first.
  `->>` runs before `->`, and `;;=>` before `;=>`.
- The compressed rule template comes from Hasklig and Fira Code. Its ignore
  rules suppress runs: `-->` does not ligate the second hyphen, `->>` never
  renders as `->` plus `>`, and `->>>` does not ligate at all.
- A lookup never spans a `#` and an operator. `#(-> % inc)` ligates `->`,
  not `#(` with `->`.
- `'`, `@`, `^`, `~` and `%` stay single characters; `&` stays single
  outside the `&&` ligature.

## Shipped visual ligatures (11)

| Sequence | Cells | Why |
| --- | --- | --- |
| `->` | 2 | Clojure's most common macro shape (`some->`, `cond->`, `as->`, `map->`); 14.29 hits per 1k lines in `vaelii/src`; Java uses it for lambdas; JS uses `=>`. |
| `->>` | 3 | Clojure's data-pipeline threading macro; 2.35 hits per 1k. The three-character lookup runs before `->`, so the first two characters never render as `->` plus `>`. |
| `=>` | 2 | JS and TS arrow functions. Clojure has no `=>`; `condp` uses `:>>`. Hasklig ships it. |
| `==` | 2 | Clojure numeric equality; Java and JS equality; 3.07 hits per 1k. Hasklig ships it. |
| `..` | 2 | Clojure's interop threading macro; 1.31 hits per 1k; Hasklig ships it. |
| `...` | 3 | Clojure's variadic marker in arglists; 1.03 hits per 1k; Hasklig ships it. The three-character lookup runs before `..`. |
| `&&` | 2 | Java and JS logical and. Clojure uses `and`; its `&` is the rest-arg marker and never doubles in Clojure code, so the ligature serves the host languages. Hasklig has the glyph but no lookup; Vaelii Mono adds the lookup. |
| <code>&#124;&#124;</code> | 2 | Java and JS logical or; shell pipelines. Hasklig ships it. |
| `++` | 2 | C-family increment. Hasklig ships it. |
| `;=>` | 3 | Clojure REPL and documentation convention for a result; 20 hits in `vaelii/docs`. The `=>` part is the drawn arrow, lowered 80 units to sit on the semicolon whitespace. |
| `;;=>` | 4 | The same convention with a doubled semicolon; drawn for completeness even though the sampled docs use `;=>` only. The four-character lookup runs before `;=>`. |

## Not shipped: identity substitutions

Hasklig draws identity composites for the Clojure reader tokens `#?@`, `#?`,
`#_`, `#'`, `~@` and `^:`, for the core.async tokens `>!`, `<!`, `>!!` and
`<!!`, and for the comparisons `<=` and `>=`. An identity composite places
the original glyphs at their cells without changing a shape, so the only
effect is that the token becomes one cluster and the cursor loses a stop.
Vaelii Mono removes those glyphs, so the characters stay separate and the
cursor keeps a stop between them.

`=>` still fires inside `<=>` and `>=>`; `hb-shape '<=>'` returns
`less|LIG|equal_greater`. Those sequences are outside the Clojure, Java and
JS scope. A drawn angle-over-bar form is not shipped.

## Hasklig sequences not shipped (33)

Hasklig's README lists 33 sequences; its `gen_calt.clj` defines 41. Vaelii
Mono ships 8 of the 41: `->`, `->>`, `==`, `..`, `...`, `=>`, `||` and
`++`. Its other three ligatures are additions: `&&` uses Hasklig's glyph
with a new lookup, and `;=>` and `;;=>` are drawn for Vaelii. The other 33
are below.

- `!!` — Haskell's array index. Clojure has no `!!`; core.async uses `>!!`
  and `<!!`.
- `***` — Haskell arrow combinator; also a comment divider. A ligature on a
  comment divider is unwanted.
- `*>` — Applicative `*>`. Haskell only.
- `+++` — Haskell arrow combinator. Haskell only.
- `-<` — Arrow notation. Haskell only.
- `-<<` — Arrow notation. Haskell only.
- `::` — Haskell type annotation; in Clojure it is keyword auto-resolution.
  11.21 hits per 1k in `vaelii/src`; the ligature hides the difference
  between `:foo` and `::foo`. Not shipped.
- `:::` — The same collision; no corpus hits.
- `<$>` — Functor map. Haskell only.
- `<*` — Applicative. Haskell only.
- `<*>` — Applicative. Haskell only.
- `<+>` — Haskell operator. Haskell only.
- `<-` — Haskell monadic bind; R and Scala generators. Clojure's threading
  is `->`; core.async take is `<!`.
- `<->` — Bidirectional arrow. Haskell and Idris; no Clojure use.
- `<<` — Haskell composition; C, Java and JS left shift. Rare in Clojure;
  no corpus support.
- `<<<` — Haskell arrow and composition operator. Haskell only.
- `<=<` — Kleisli composition. Haskell only.
- `<=>` — Haskell comparison and PHP spaceship. No Clojure, Java or JS use.
- `<>` — Haskell monoid append; Java's diamond operator (`List<>`).
  Ligating it would be wrong in Java generics.
- `<|` — Haskell and Elm operator. No Clojure use.
- `<|>` — Alternative operator. Haskell and Elm only.
- `=<<` — Monad bind, flipped. Haskell only.
- `==>` — Haskell operator. Haskell only.
- `>-` — Arrow notation. Haskell only.
- `>=>` — Kleisli composition. Haskell only.
- `>>` — Haskell composition; C, Java and JS right shift; Java's nested
  generic close (`List<List<T>>`). The generic case makes the ligature
  wrong in Java.
- `>>-` — Arrow notation. Haskell only.
- `>>=` — Monad bind. Haskell only.
- `>>>` — Haskell composition; JS unsigned right shift. Rare in Clojure;
  no corpus support.
- `\\` — Haskell list difference. In Clojure strings, `\\` is an escaped
  backslash; a ligature would corrupt string literals.
- `|>` — Elm, F# and Elixir pipe. Not Clojure.
- `===` — JS strict equality; Hasklig ships it. Not shipped: it exists only
  in JavaScript, Clojure has no `===`, and the font does not ship `!==`;
  shipping one half of the pair is inconsistent. The glyph is removed with
  the other dead Hasklig ligatures.
- `/=` — Haskell's not-equal. Clojure writes `not=`; the font has no `/=
  ligature.

## Common sequences in other fonts not shipped

Fira Code, JetBrains Mono, Cascadia Code and Hasklig share a large set that
Vaelii Mono does not ship. The reasons fall into five groups.

**Clojure structure.** `//`, `///`, `:=`, `#!`, `#=`, `#(`, `#{`, `#;`,
`@:`, `<@`, `@>`, `</>` and `<//>` touch `#`, `:`, `/` or `@`, which Clojure
uses as reader or namespace structure. `[|`, `|]`, `[*` and `*]` touch the
bracket structure, and `(\\)` contains the string escape. Fusing them hides
a boundary that the reader uses.

**Comparisons.** `<=` and `>=` are common in Fira Code, JetBrains Mono, Java
and JS. The font ships no form for them; a drawn angle-over-bar form is not
shipped. The plain `<`, `=` and `>` characters are clear.

**Other languages.** `<-`, `>>=`, `=<<`, `>=>`, `<=<`, `<$>`, `<*>`, `<*`,
`*>`, `<+>`, `<|>`, `<|`, `|>`, `<>`, `<=>`, `<->`, `-<`, `>-`, `-<<`,
`>>-`, `***`, `+++`, `|||`, `!!` and `\\` are Haskell, Elm, PureScript,
R, Scala or PHP operators. Clojure has no equivalent; the few that overlap
with Java or JS (`>>`, `<<`, `>>>`, `<<<`) are rare in Clojure, and `>>`
closes nested Java generics.

**JS and TS only.** `!=`, `!==`, `?.`, `??`, `?:` and `===` are common in
JavaScript, TypeScript or Kotlin. Clojure uses `not=`, and `?` is its
predicate suffix and reader-conditional marker. `===` is not shipped for the
reason above. `!=` is the one host-language operator still under
consideration: the `!` and `=` glyphs read clearly, and a drawn form would
need a full-height slash and a decision on `!==`.

**Words and comments.** `--`, `---`, `-->`, `<--` are SQL, Lua or Haskell
comment markers, and Clojure comments start with `;`. `....` is a Fira Code
ellipsis variant; Clojure uses `...`. `www` is a word, not an operator; the
font does not ligate letters. The standard `fi` and `fl` typographic
ligatures are separate from this set.

## `fn` and lambda

Hasklig has no `fn` → λ ligature; neither of its sequence lists contains a
letter-to-letter substitution. Vaelii Mono has no letter ligature.

A `(fn` ligature that renders `(` plus a two-cell lambda is possible and
keeps the three-cell grid. It is not shipped for three reasons. It hides a
core special form. It would also match `(fn? ...)` and `(fnil ...)` unless
the rule ignores every symbol character after `n`. The italic masters have
no `lambda` glyph, so the two-cell lambda would need drawing in all four
masters. If it ships, it belongs in an off-by-default stylistic set.

The `lambda` glyph in the Roman masters is the Greek letter U+03BB. It is
not a ligature target.

## Open items

- `<=` and `>=` have no drawn fusion. The plain characters are clear.
- `!=` is under consideration; see above.
- `#?` and `#?@` stay separate characters; the corpus includes
  `environ/core.cljc` and `babashka/fs.cljc`, and neither ligates.
- `#_ 4` and `#_4` both render as the two characters.
