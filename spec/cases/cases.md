# Executable cases for the parts TRAMA-02 §3 leaves open

Reviewer J3, round 5. Each row is a law without parameters; the same cases are in `cases/cases.trama`, which parses with
`tools/check_examples.py`. "Py / Rs / JS" is what Python 3, Rust (std) and JavaScript give for the nearest spelling, from
their documentation and from memory, not re-run here (see "Not checked" in the report).

The rule behind every choice: (1) one answer on every machine and every version of the target's library; (2) where the
languages models write disagree with each other, an error or a named function beats a silent choice; (3) where they agree,
take what they agree on. Non-ASCII characters are written literally; when this was written the reference parser misread `"\u{00A0}"`, which has been
fixed since.

**Section 1 is a proposal the creator answered otherwise**: integer `/` is an error, division has named functions, and `%` stays
on `Nat` only (TRAMA-00, "Decisions").

## 1. Integer division and remainder (TRAMA-01 §12 items 17 and 24)

Proposal, answering items 17 and 24 together: `/` is defined on float types (and `Duration / Int`); on integers it is
T3015 with two fixes. `//` and `%` are defined on `Nat` and the unsigned sizes, where every language agrees. On `Int`:
`div(a, b)` and `rem(a, b)` truncate, `floor_div(a, b)` and `mod(a, b)` round down. Comments take `#`.

| Case | Proposed | Py / Rs / JS | Why |
|---|---|---|---|
| `7 / 2` on `Nat` or `Int` | T3015: "`/` on integers: write `7 // 2` or `to_float(7) / to_float(2)`" | 3.5 / 3 / 3.5 | The largest silent habit clash in the language: two of three give a float. `let mean = sum(xs) / len(xs)` is otherwise wrong and typed |
| `7 // 2` on `Nat` | `3` | 3 / comment / comment | A model that writes `//` for a comment gets a syntax error at once; one that writes `//` for division under today's lexer gets `let h = total` (probe c-01) |
| `7 % 2` on `Nat` | `1` | 1 / 1 / 1 | No disagreement on unsigned |
| `-7 % 2` on `Int` | an error: "write `rem(-7, 2)` (-1) or `mod(-7, 2)` (1)" (**decided by the creator**) | 1 / -1 / -1 | The disagreement the specification names |
| `div(-7, 2)`, `rem(-7, 2)` | `-3`, `-1` | | Truncation, named |
| `floor_div(-7, 2)`, `mod(-7, 2)` | `-4`, `1` | | Floor, named |
| `div(MIN, -1)` | panic (overflow) | | The quotient does not fit |
| `rem(MIN, -1)`, `mod(MIN, -1)` | `0` | Rs: panics | The mathematical answer fits; the translator must not use the target's `%` unguarded |
| `x // 0`, `x % 0`, `div(x, 0)` | panic | | §4.3 |
| `5.5 % 2.0` | T3015 (no `%` on floats); `rem(5.5, 2.0)` is `1.5` | 1.5 / 1.5 / 1.5 | Keeps `%` to the one case with one meaning |

Strongest alternative rejected: the text's own proposal (`/` and `%` on `Nat`, named functions on `Int`). It removes the
sign clash and keeps the larger one: `Nat / Nat` truncates where Python divides. What would change my mind: a census in
which models asked for a mean in TRAMA write `to_float` unprompted at least as often as they do in Rust.

## 2. Floats: arithmetic, equality, order

| Case | Proposed | Py / Rs / JS | Why |
|---|---|---|---|
| `1.0 / 0.0` | `inf`, no panic | raises / inf / Infinity | §4.4 says IEEE; §3's "dividing by zero is a panic" is restricted to integers |
| `0.0 / 0.0 == 0.0 / 0.0` | `false` | | IEEE |
| `[nan] == [nan]`, in a function and in a law | `false` in both | True / false / n.a. | One `==`. §3 gives lists a different equality "inside laws", which gives one function two meanings |
| `same([nan], [nan])` | `true` | | The total equality, as a named function; it is what `uniq`, map keys and sets use |
| `same(0.0, -0.0)` | `false` | | They are distinguishable (`to_str`, `1.0 / x`), so an order that equates them makes `min`, `max`, `uniq` and `sort` depend on input order, against §4.4 |
| `to_str(min(0.0, -0.0))`, `to_str(min(-0.0, 0.0))` | `"-0.0"` twice | | Total order: `-inf < … < -0.0 < 0.0 < … < inf < NaN` |
| `min(nan, 1.0)`, `max(nan, 1.0)` | `1.0`, `nan` | Py: depends on order | NaN sits above every number; no dependence on argument order |
| `sort([nan, 1.0, -0.0, 0.0])` | `[-0.0, 0.0, 1.0, nan]` | | |
| `len(uniq([0.0, -0.0]))`, `len([0.0: 1, -0.0: 2])` | `2`, `2` | Py: 1, 1 | Follows from `same` |
| any two NaNs | `same` is `true`; no operation tells them apart | | NaN sign and payload differ between processors; no `bits`, no `sign` of a NaN in the prelude, `to_str` prints `NaN` |
| `to_str(sum(drop([1.0], 1)))` | `"0.0"` | Rs: changed between versions | Defined as a left fold from `0.0` |
| `sqrt`, when added | IEEE, correctly rounded | | Safe on every target |
| `exp`, `ln`, `sin`, `pow`, when added | from a library shipped with the run-time support, never the platform's | | Platform libraries differ in the last bit; §4.4 would be false |

## 3. Rounding and conversions

| Case | Proposed | Py / Rs / JS | Why |
|---|---|---|---|
| `round(2.5)`, `round(-2.5)`, `round(0.5)` | `3`, `-3`, `1` | 2, -2, 0 / 3, -3, 1 / 3, -2, 1 | Ties away from zero: C, Rust, Go and Swift agree; Python's is the outlier and JavaScript's is a third answer. The alternative with no silent clash is to have no `round` and only `round_half_even` and `round_half_away`; the census decides whether the extra tokens are paid |
| `round(1.0e30)`, `round(0.0 / 0.0)`, `round(1.0 / 0.0)` | panic | Rs `as`: saturates, NaN gives 0 | An overflow is a panic everywhere else (§4.3); saturation is a silent wrong number |
| `floor(-0.5)`, `ceil(-0.5)`, `trunc(-0.5)` (to add) | `-1`, `0`, `0` | | Same range rule as `round` |
| `to_int(2.7)`, `to_int(-2.7)` | `2`, `-2` | 2, -2 / 2, -2 / n.a. | Truncation, then the range check |
| `to_nat(-0.5)`, `to_nat(-1.0)`, `to_nat(-1)` | `0`, panic, panic | | Truncate, then check |
| `to_int(18446744073709551615)` from `Nat` | panic | | Never wraps |
| `to_float(9007199254740993)` | `9007199254740992.0` | same | IEEE conversion, ties to even; inexact above 2^53 and not an error |
| `to_nat(b)` for `b: U8` | exact | | Widening never fails |
| narrowing between sizes, `to_u8(300)` (to add) | panic; `wrap_u8(300)` is `44` | Rs `as`: 44 | Checked by default, wrapping by name |
| `F64` to `F32` | nearest, ties to even; overflow gives `inf` | | IEEE |

## 4. The text of a float (`to_str`) and `parse_float`

| Case | Proposed | Py / Rs / JS | Why |
|---|---|---|---|
| `to_str(1.0)` | `"1.0"` | 1.0 / 1 / 1 | Reads back as a TRAMA float literal, which needs a point (TRAMA-01 §2) |
| `to_str(0.1 + 0.2)` | `"0.30000000000000004"` | same | Shortest digits that read back to the same value |
| `to_str(1.0e21)`, `to_str(1.0e-7)` | `"1.0e21"`, `"1.0e-7"` | 1e+21, 1e-07 / 1000000000000000000000, 0.0000001 / 1e+21, 1e-7 | Positional when the decimal exponent is from -5 to 15, otherwise scientific with a point; again a literal of the language |
| `to_str(-0.0)` | `"-0.0"` | | |
| `to_str(0.0 / 0.0)`, `to_str(1.0 / 0.0)` | `"NaN"`, `"inf"` | | Not literals; `parse_float` refuses both |
| `parse_float("1e5")`, `(".5")`, `("5.")`, `("+5")`, `(" 5")`, `("1_0.0")` | `100000.0`; the rest fail | | Grammar: `-?[0-9]+(\.[0-9]+)?([eE][+-]?[0-9]+)?`, correctly rounded |
| `parse_float("1e999")`, `("inf")`, `("NaN")` | fail | Rs: inf, inf, NaN | A parse never produces a non-finite value |
| `parse_float(to_str(x)) == x` for finite `x` | law | | The pair is defined by this law |

## 5. Text: what an index counts

Proposal: `len`, `slice`, `find`, `pad_left` and `take`/`drop` on text count **Unicode scalar values** (code points without
surrogates). The step cost stays in bytes (§4.5), and a translator keeps an "all ASCII" flag so the common case is constant
time. Rejected: bytes (constant time, but `slice("añb", 0, 2)` either panics or yields invalid text, on data and not on
tests); grapheme clusters (the answer changes with the Unicode version, against §4.4); UTF-16 units (a habit of one
language). What would change my mind: a performance task in the thirty where text indexing on non-ASCII input dominates.

| Case | Proposed | Py / Rs / JS | Why |
|---|---|---|---|
| `len("ñ")`, `len("😀")`, `len("é")` (e + combining acute) | `1`, `1`, `2` | 1, 1, 2 / 2, 4, 3 / 1, 2, 2 | |
| `slice("añb", 0, 2)` | `"añ"` | añ / panic / añ | |
| `find("añb", "b")` | `Some(2)` | 2 / Some(3) / 2 | |
| `slice("abc", 2, 1)` | panic | "" / panic / "b" | A reversed range is a bug |
| `slice("abc", 1, 99)` | panic | "bc" / panic / "bc" | Same rule as a list index; a clamping `take`/`drop` exists for the other intent |
| `chars("añ")` | `["a", "ñ"]` : `[Str]` | | No `Char` type in v0.1 |
| `"ab" < "aç"`, `"Z" < "a"` | `true`, `true` | | §3: by code point, which equals byte order in UTF-8 |
| `pad_left("ñ", 3, "0")` | `"00ñ"` | | Width in the same unit as `len` |
| `pad_left("x", 3, "ab")`, `pad_left("x", 3, "")` | panic | | `fill` is one scalar value |

## 6. `trim`, `lower`, `upper`, `words`

| Case | Proposed | Py / Rs / JS | Why |
|---|---|---|---|
| `trim(" x ")` (no-break spaces, U+00A0, around `x`) | `"x"` | x / x / x | The set is Unicode `White_Space` (25 code points, listed in the specification); the three agree. A C translation using `isspace` is what disagreed |
| `trim` with zero-width space (U+200B) or BOM (U+FEFF) | unchanged | unchanged / unchanged / JS strips U+FEFF | Not `White_Space` |
| `trim("\t\r\n x")` | `"x"` | | |
| `lower("ÀÉ")` | `"àé"` | same | Full Unicode default case mapping, no locale, from a table of a named Unicode version that is part of the hash prefix |
| `upper("ß")` | `"SS"` | SS / SS / SS | The three agree on the full mapping |
| `lower("İ")` (U+0130) | `"i̇"` (two scalar values) | same | Length may change; say so in the reference entry |
| `lower("ΌΣΟΣ")` | `"όσος"` (final sigma) | same in Py and Rs | The one context rule; the alternative (simple one-to-one mapping) disagrees with both |
| `lower` on a character with no mapping | unchanged | | |
| `words(" a  b\n")` | `["a", "b"]` | | Split on runs of `White_Space`; never an empty word |

## 7. `lines`, `split`

| Case | Proposed | Py / Rs / JS | Why |
|---|---|---|---|
| `lines("a\nb")` | `["a", "b"]` | | |
| `lines("a\nb\n")` | `["a", "b"]` | same / same / split gives a trailing "" | A final line break ends the last line; it does not start an empty one |
| `lines("")` | `[]` | [] / [] / [""] | |
| `lines("\n")`, `lines("a\n\nb")` | `[""]`, `["a", "", "b"]` | | |
| `lines("a\r\nb\r\n")` | `["a", "b"]` | | `\r\n` is one break |
| `lines("a\rb")` | `["a\rb"]` | Py: two lines / one / one | Only `\n` and `\r\n` |
| `lines` with U+2028 or U+0085 inside | one line | Py splits | The breaks are two byte sequences, listed |
| `split("a,,b", ",")`, `split("", ",")` | `["a", "", "b"]`, `[""]` | same | |
| `split("abc", "")` | panic | raises / ["", "a", "b", "c", ""] / ["a","b","c"] | Three answers in three languages; `chars` is the name for that intent |
| `join(lines(s), "\n") == s` when `s` has no `\r` and no final break | law | | |

## 8. `parse_nat`, `parse_int`

All three parsers fail with one prelude type, which §3 uses and never declares: `type ParseError = | ParseError`.

| Case | Proposed | Py / Rs / JS | Why |
|---|---|---|---|
| `parse_nat("42")`, `("007")`, `("0")` | `42`, `7`, `0` | | `[0-9]+`, ASCII digits |
| `parse_nat("")`, `("+5")`, `("-0")`, `(" 5")`, `("5 ")`, `("1_000")`, `("٣")`, `("5.0")`, `("0x1f")` | fail | Py accepts `+5`, ` 5`, `1_000`, `٣`; Rs accepts `+5` | The caller trims; nothing is accepted that the two languages disagree on |
| `parse_nat("18446744073709551615")` | `18446744073709551615` | | |
| `parse_nat("18446744073709551616")` | fail | | A value that does not fit is malformed input, not a bug |
| `parse_int("-5")`, `("-0")`, `("+5")`, `("--5")`, `("- 5")` | `-5`, `0`, fail, fail, fail | | `-?[0-9]+` |
| `parse_int("-9223372036854775808")`, `("9223372036854775808")` | the minimum, fail | | |
| `parse_nat(to_str(n)) == n` for every `n: Nat` | law | | |

## 9. A `let` pattern must always match (TRAMA-01 §6, decided by the creator)

A pattern that can fail to match would need a meaning for the case where it does not: a panic, or a failure. Leaving it out keeps every accepted program defined. The comfortable form for taking a value out of an `Option` is still item 22 of TRAMA-01 §12, to be chosen by measurement. The verdicts of the donors were MEASURED with rustc 1.100.1, Python 3.14.4 and Node 24.23.0.

| Case | Proposed | Py / Rs / JS | Why |
|---|---|---|---|
| `let (q, r) = divmod(17, 5)` | `q` is `3`, `r` is `2` | | A tuple always matches |
| `let Point(x: a, y: b) = p`, with `type Point(x: Int, y: Int)` | binds `a` and `b` | | A record has one constructor |
| `let Some(a) = g()`, with `g() -> Option[Nat]` | T3012: "a `let` pattern must always match: write `match g() { Some(a) => … None => … }`" | — / E0005 / — | Rust refuses it at compile time. Python and JavaScript have no `Option`; their nearest form, unpacking a sequence of the wrong length, is a `ValueError` at run time in Python and an `undefined` bound in silence in JavaScript |
| `let (a, 0) = pair` | T3012 | | A literal in the pattern can fail |

## 10. Lists: ties and repeats (T-016 part C, [round 10](../../research/claude/round-10.md))

Four entries of the prelude that the languages models write read two ways, each split between common spellings. "Py / Rs / JS" here is what round 10 ran (MEASURED there, five donors, on the inputs of its L1 to L4). The tied names in the `sort_desc` row are against alphabetical order, as the round's correction asks, so that one row catches both the reversed reading and a tie broken by key.

| Case | Proposed | Py / Rs / JS | Why |
|---|---|---|---|
| `sort_desc([("c", 1), ("b", 2), ("a", 1)], .1)` | `[("b", 2), ("c", 1), ("a", 1)]` | `reverse=True` / `Reverse` key / comparator: keep the tie; sort then reverse, in all three: reverses it | Equal keys keep their input order, as `sort` does (TRAMA-02 §3) |
| `uniq([3, 1, 3, 2, 1])` | `[3, 1, 2]` | `dict.fromkeys` / seen-set filter / `Set`: same; `dedup`: `[3, 1, 3, 2, 1]`; hash sets: hash order | The first occurrence, in input order |
| `uniq_by(["ab", "ac", "b"], s => slice(s, 0, 1))` | `["ab", "b"]` | seen-set loops: same; any spelling that builds a map: `["ac", "b"]` | The first element of each key |
| `group_by(["a1", "b1", "a2"], s => slice(s, 0, 1))` | `["a": ["a1", "a2"], "b": ["b1"]]`, keys in that order | `defaultdict` / map loop / `Map.groupBy`: same; `itertools.groupby` / `chunk_by`: three groups | Every element of a key in one group, not one group per run; its type already says so |
