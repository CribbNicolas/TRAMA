# Round 8: the donor columns of `spec/cases`, run

**Question.** `spec/cases/cases.md` proposes an answer for each meaning TRAMA-02 §3 leaves open, and beside each answer it gives what Python, Rust and JavaScript do. Its header says those columns are "from their documentation and from memory, not re-run here", and the review that wrote them lists them under "Not checked" (`docs/review/_records/round-5/J3.md` §7). The table's own rule leans on them: "where the languages models write disagree with each other, an error or a named function beats a silent choice; where they agree, take what they agree on". Do the columns hold when the programs are run, and what do Go, Java and C add?

**Not a new idea.** This is the check J3 §7 names as missing, done. It is data for `spec/cases`, which is the creator's to accept row by row (TRAMA-00 decision 8). No row of `cases.md` or `cases.trama` is edited here.

**Short answer.** Mostly yes: 31 of the 37 cells that hold a value are right as written. One value is wrong (JavaScript's `slice`), one claim is wrong (that the three agree on `trim`'s set), and four are incomplete in a way that matters. Running the other donors found three things the table does not say: the natural total order in Rust puts the NaN that `0.0 / 0.0` gives on x86-64 below every number, against TRAMA-02 §3; the stated rule (3) would accept `"+5"`, `".5"` and `"5."`, which the rows refuse; and Java's `split` drops trailing empty strings, a case with no row.

## Method and limits

- **One program per language** (`data/round-8/donors/`), each running the nearest spelling of every row a programmer of that language would write: `int()`, `str.strip()`, `round()` in Python; `parse::<u64>()`, `trim()`, `f64::round` in Rust; `Number`, `trim`, `Math.round`, `slice` in JavaScript; `strconv`, `strings`, `math.Round` in Go; `Long.parseLong`, `String.strip`, `Math.round` in Java; C only for the rows whose "Why" names it. Where a language has two common spellings, both are run (`slice` and `substring`, `Number` and `parseInt`, Rust's `{}` and `{:?}`).
- **Versions:** Python 3.13.18, Node 22.23.5, rustc 1.97.0, Go 1.27.5, OpenJDK 21.0.13, GCC 13.3.0, on x86-64 Linux (`data/round-8/out/versions.txt`). Every output in this document is MEASURED with that toolchain; no tokenizer is involved in this round.
- **The `trim` set** is measured over every code point except surrogates (`trimset.*`): a code point is in the set when `trim(c + "x" + c)` gives `"x"`. It is compared with Unicode `White_Space`, the 25 code points of PropList: U+0009 to U+000D, U+0020, U+0085, U+00A0, U+1680, U+2000 to U+200A, U+2028, U+2029, U+202F, U+205F, U+3000.
- **Limits.** One machine, one version of each toolchain. Where a result depends on the processor (the sign of a NaN, Go's conversion of a NaN to an integer), it is the x86-64 result; I did not run another processor. A row the column leaves empty is not counted as a miss.
- `tools/r8_donors.sh` rebuilds everything in `data/round-8/out/`; two runs gave byte-identical output.

## Results: the 37 cells

| `cases.md` row | Column as written | Run | Verdict |
|---|---|---|---|
| §1 `7 / 2`, `7 % 2`, `-7 % 2`, `5.5 % 2.0`, `rem(MIN, -1)` (Rs) | 5 cells | as written | hold |
| §2 `1.0 / 0.0` | raises / inf / Infinity | as written | holds |
| §2 `[nan] == [nan]` | True / false / n.a. | Python: `True` only when both are the same object (`n = float("nan"); [n] == [n]`, or `math.nan`); `[float("nan")] == [float("nan")]` is `False` | **incomplete** |
| §2 `min(nan, 1.0)`, `max(nan, 1.0)` | Py: depends on order | as written (`nan`, then `1.0` with the arguments swapped) | holds |
| §2 `len(uniq([0.0, -0.0]))`, map | Py: 1, 1 | as written | holds |
| §2 `to_str(sum(drop([1.0], 1)))` | Rs: changed between versions | rustc 1.97: `iter().sum::<f64>()` of nothing is `-0.0`, printed `-0` | **incomplete** (the value is now known) |
| §3 `round(2.5)`, `round(-2.5)`, `round(0.5)` | 2, -2, 0 / 3, -3, 1 / 3, -2, 1 | as written | hold |
| §3 `round` out of range | Rs `as`: saturates, NaN gives 0 | as written | holds |
| §3 `to_int(2.7)`, `to_float(2^53 + 1)`, `to_u8(300)` (Rs) | 3 rows | as written | hold |
| §4 `to_str(1.0)`, `to_str(0.1 + 0.2)`, `to_str(1.0e21)` and `(1.0e-7)` | 3 rows | as written, for Rust's `{}` | hold |
| §4 `parse_float("1e999")`, `("inf")`, `("NaN")` | Rs: inf, inf, NaN | as written | holds |
| §5 `len`, `slice("añb", 0, 2)`, `find`, `slice("abc", 1, 99)` | 4 rows | as written | hold |
| §5 `slice("abc", 2, 1)` | "" / panic / "b" | JavaScript `"abc".slice(2, 1)` is `""`; `"b"` is `substring(2, 1)`, which swaps its arguments | **wrong value** |
| §6 `trim` with U+00A0 | x / x / x, "the three agree" on the set | the three strip U+00A0, but not the same set (below) | **wrong claim** |
| §6 U+200B, U+FEFF | unchanged / unchanged / JS strips U+FEFF | as written | holds |
| §6 `lower("ÀÉ")`, `upper("ß")`, `lower("İ")` | 3 rows | as written | hold |
| §6 `lower("ΌΣΟΣ")` | same in Py and Rs | JavaScript also gives `"όσος"` | **incomplete** |
| §7 `lines` (4 rows), `split` (2 rows) | 6 rows | as written | hold |
| §8 `parse_nat` | Py accepts `+5`, ` 5`, `1_000`, `٣`; Rs accepts `+5` | Python's `int()` also accepts `"-0"` and `"5 "` | **incomplete** |

## Findings

**1. `trim`: the three agree on U+00A0 and on nothing wider.** The row says the set is `White_Space` "(25 code points, listed in the specification); the three agree". Over every code point:

| Spelling | Code points stripped | Beyond `White_Space` | Missing from it |
|---|---:|---|---|
| Rust `str::trim` | 25 | none | none |
| Go `strings.TrimSpace` | 25 | none | none |
| Python `str.strip()` | 29 | U+001C to U+001F | none |
| JavaScript `trim` | 25 | U+FEFF | U+0085 |
| Java `String.strip` | 25 | U+001C to U+001F | U+0085, U+00A0, U+2007, U+202F |
| Java `String.trim` | 33 | U+0000 to U+0008, U+000E to U+001F | every non-ASCII member |
| C `isspace`, "C" locale | 6 | none | every member above U+0020 |

So a Python translation strips four control characters the proposal keeps, a JavaScript translation keeps U+0085 and strips U+FEFF, and a Java translation keeps the very no-break space that started this table (TRAMA-02 §3: "two translations of one example disagreed on one of these (a no-break space)"). And no file lists the 25 code points: TRAMA-02 §3 names `trim` and says the prelude is defined by a table of cases; `cases.md` points to "the specification", and the specification does not have the list (VERIFIED, `grep` over `spec/`).

**2. The NaN that division makes sorts first in Rust's total order.** TRAMA-02 §3: "every NaN is one class above all numbers"; `cases.md` §2: `max(nan, 1.0)` is `nan` and `sort([nan, 1.0, -0.0, 0.0])` is `[-0.0, 0.0, 1.0, nan]`. On x86-64, `0.0 / 0.0` gives the bit pattern `fff8000000000000`: a NaN with its sign bit set (MEASURED in Rust, Go and Java; Python's `inf - inf` gives the same sign). Rust's `f64::total_cmp`, the order a Rust translation reaches for, orders NaNs by their sign:

| Spelling, with `nan = 0.0 / 0.0` | Result |
|---|---|
| Rust `sort_by(total_cmp)` | `[NaN, -0.0, 0.0, 1.0]` |
| Rust `max_by(total_cmp)` of `[nan, 1.0]` | `1.0` (with `f64::NAN`, whose sign bit is clear: `NaN`) |
| Go `sort.Float64s` | `[NaN -0 0 1]`: NaN first by design (VERIFIED, Go 1.27.5 `src/sort/sort.go` line 133) |
| Java `Arrays.sort` | `[-0.0, 0.0, 1.0, NaN]`, as proposed |
| Python `sorted` | depends on where the NaN starts: `[-0.0, 0.0, nan, 1.0]` and `[1.0, nan, -0.0, 0.0]` |
| JavaScript `sort((x, y) => x - y)` | leaves the NaN where it was |

So the proposed order is not the IEEE 754 total order that Rust implements, and a translation through `total_cmp` gives the right answer for `f64::NAN` and the wrong one for the NaN that arithmetic produces, on one processor and not necessarily on another. `cases.md` already says that NaN sign and payload differ between processors and that no operation may tell two NaNs apart; this is the place where the most natural translation does tell them apart. Of the five, only Java (`Arrays.sort`, `Collections.max`) gives the proposed order as written.

**3. Java's boxed equality is `same`.** `cases.md` §2 defines `same`: every NaN equals every NaN, `0.0` and `-0.0` differ. Java's `Double.equals` behaves that way: `List.of(nan).equals(List.of(nan))` is `true`, `Double.valueOf(0.0).equals(-0.0)` is `false`, and a `HashSet<Double>` of `0.0` and `-0.0` has two members (MEASURED). Python, JavaScript and Go give one member. It is a precedent the `same` row can cite, and the one donor whose habit already matches it.

**4. Rule (3) and the parsers.** The table's rule: "where they agree, take what they agree on". The parsing rows refuse forms every donor accepts:

| Input | Python | Rust | JavaScript `Number` | Go | Java | Proposed |
|---|---|---|---|---|---|---|
| `parse_float(".5")`, `("5.")`, `("+5")` | accepted | accepted | accepted | accepted | accepted | fail |
| `parse_nat("+5")` | accepted | accepted (`u64`) | accepted | `Atoi` accepts, `ParseUint` refuses | accepted (both) | fail |

The `parse_nat` row's reason ("nothing is accepted that the two languages disagree on") does not decide `"+5"`, since Python and Rust both take it. Refusing it may well be right (a parser that accepts only the grammar of the literal is simpler to state and to check), but then the rule needs that exception in words, or the rows change. Which one is the creator's choice; as written, the rule and the rows disagree.

**5. Smaller differences, as data for the rows.**

- `split("a,", ",")`: `["a", ""]` in Python, Rust, JavaScript and Go; `["a"]` in Java, whose `split` drops trailing empty strings. `cases.md` has no row with a trailing separator, so the proposed answer is not stated.
- `round`: Java's `Math.round` gives JavaScript's answers (3, -2, 1), so the "third answer" has two speakers. C's `round` gives Rust's, but C's `printf("%.0f")` and `rint` give Python's (2, -2, 0). Out of range, Java saturates as Rust's `as` does; Go's `int64()` and C's `llround` give the minimum integer for `1e30`, NaN and infinity.
- `rem(MIN, -1)`: 0 in Python, Go, Java and JavaScript (`BigInt`); Rust panics (also `rem_euclid`); C stops with SIGFPE. The row's warning that a translator must not use the target's `%` unguarded holds for C too.
- `slice("añb", 0, 2)` by bytes: Rust panics, Go returns the invalid string `"a\xc3"` without a word.
- Case mapping in Go: `strings.ToUpper("ß")` is `"ß"`, `ToLower("İ")` is `"i"`, `ToLower("ΌΣΟΣ")` is `"όσοσ"`. Go is the one donor that disagrees with all three rows; Java agrees with them.
- `lines`: Java's `String.lines()` splits a lone `\r`, as Python does; Go's `bufio.Scanner` gives the proposed answer on every row run.
- `to_str`: the proposed range for positional text (decimal exponent from -5 to 15) is no donor's. Python and Rust's `{:?}` switch below -4 (`1e-05`, `1e-5`), JavaScript stays positional at `1e-6` and `1e16` and switches at `1e-7` and `1e21`, Java is positional from -3 to 6. The proposed `"1.0e21"` is Java's form (`1.0E21`) in lower case. No row sits at a boundary.

## Proposals

| Proposal | Where | Status |
|---|---|---|
| Correct the six cells above and mark the columns as run, with the versions and `tools/r8_donors.sh` as the source; in the same edit, cite Java's `Double.equals` as the precedent for `same` | `spec/cases/cases.md` §2, §5, §6, §8 | candidate |
| Write the 25 `White_Space` code points into the specification, and add two rows where a target's own `trim` disagrees with them: U+0085 (JavaScript and Java keep it) and U+001C (Python and Java strip it) | TRAMA-02 §3 or `cases.md` §6 | candidate |
| Say that the total order is not IEEE 754 `totalOrder` (every NaN above every number, whatever its sign), add a row with the NaN of `0.0 / 0.0` next to `sort` and `max`, and name the translation: every NaN made one value before the comparison | TRAMA-02 §3 "Floats", `cases.md` §2 | candidate |
| Either add to rule (3) that a parser accepts only the grammar of the literal, or accept `"+5"`, `".5"`, `"5."`; either keeps the round-trip law | `cases.md` header, §4, §8 | open question for the creator |
| Add rows: `split("a,", ",")`, and `to_str` at each end of the positional range (`1.0e-5`, `1.0e15`, `1.0e16`) | `cases.md` §4, §7 | candidate |

## Correction (after review)

The [first judgement of this round](validation/round-8.md) reproduced every output and added three points, taken here:

- **The NaN order differs between processors, so it breaks rule (1) too.** By the Arm architecture's documentation (read by the judgement, not run here or there: no Arm machine was available), the default NaN on Arm has its sign bit clear. So a Rust translation that sorts with `total_cmp` puts the NaN of `0.0 / 0.0` first on x86-64 and last on Arm, against "one answer on every machine". Finding 2 said "on one processor and not necessarily on another"; this is the reason to expect a difference, still INFERRED until it is run on Arm. The recipe for the row: a translation makes every NaN one value before it compares (a key of "is NaN", then the number), and never calls `total_cmp` on the value as it comes. The third proposal now names it.
- **Rule (3) against the parsers is narrow.** Only `"+5"`, `".5"` and `"5."` are refused although every donor accepts them; the other refused inputs (`" 5"`, `"1_000"`, `"٣"`, `"-0"` for `parse_nat`) are ones the donors disagree on, which rule (2) already decides. Either answer leaves the law `parse_float(to_str(x)) == x` intact, since that law only constrains what `to_str` writes. So the choice is about how simple the stated grammar is, not about correctness; it stays the creator's.
- **`Double.equals` belongs in the first edit.** The citation for `same` is folded into the proposal that corrects the cells, rather than kept as a separate record.

## Reproducing

From the repository root: `research/claude/tools/r8_donors.sh`. It needs `python3`, `node`, `rustc`, `go`, `javac` and `gcc` on the path, writes `data/round-8/out/`, and prints the line count of each output.
