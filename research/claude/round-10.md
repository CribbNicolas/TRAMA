# Round 10: what the prelude's list entries leave to habit, run

**Question.** TRAMA-02 §3 lists the prelude and says two things about order: "`Str` orders by code point" and "`sort` is stable". T-004 will turn the block into one data file in which every entry that the specification does not determine carries an `open` line, and "the list of open entries is the work order for the table of cases". T-011 screens constructs for a second meaning and leaves prelude names out ("done when the prelude is"). So nothing yet asks, for the entries that work on lists: where a model's habit from another language, or the nearest function of the Rust standard library, gives another result for the same name, which entries must say which result is TRAMA's? And does a law catch it when a body picks the other one?

**Not a new idea.** TRAMA-00 already says that "two versions of one function that order ties differently have the same signature and pass the same laws", annex C §8.1 names "stable ties" among the obligations of a class C rewrite, and `docs/eval/README.md` asks task statements to state ties. This round runs the donors' spellings of eight entries and measures that sentence of TRAMA-00 on the specification's own example. It is data for T-004's `open` lines and for a section of `spec/cases` on lists and maps, which has none yet. Nothing in `spec/` is edited.

**Short answer.** Five entries have more than one meaning among the donors, each split between common spellings: `sort_desc` on ties, `uniq`, `uniq_by`, `group_by` and `divmod`. On `shop.top`, the example of `spec/examples/shop.trama`, the reading of `sort_desc` as "sort ascending, then reverse" changes 999 of 2000 generated results, the round-4 Rust arm's tie-break by key changes 864 (added after review), and the unstable top-k selection of that arm's `k_nearest` changes 337; all four laws of `shop.trama` pass on every one of them. So TRAMA-02 §7.1, which says a class C rewrite is "checked by the laws", cannot check this one with the laws that exist. Separately, the two string-order rows of `spec/cases` cannot tell code point order from UTF-16 order, and JavaScript and Java sort the other way.

## Method and limits

- **One program per language** (`data/round-10/donors/`, `names.*`), in Python, JavaScript, Rust, Go and Java. Each runs every common spelling of an entry that I know of, on one small input chosen so the spellings can differ: L1 `group_by`, L2 `uniq`, L3 `uniq_by`, L4 `sort_desc` with a tie, L5 whether `sort_by` is stable (1000 pairs), L6 `sum` past the largest `Int`, N1 `divmod` at three sign pairs, T1 sorting two strings by code point. Rust runs in release and, for L6, in debug. Results that change between runs (Go maps, Rust `HashMap` and `HashSet`) are reported as "varies among 50 fresh maps".
- **`shop.top` under three readings** (`shop_ties.py`, `shop_ties.rs`). 2000 cases from a fixed xorshift seed (the cases file is 488 KB and is not kept; `out/shop-cases.sha256` holds its hash): half with 4 customers, up to 8 orders and `n` below 5, half with 40 customers, up to 79 orders and `n` below 30, so a selection algorithm reaches its own path. Order totals are 1 to 4 cents, so ties are common. Everything but the tie rule of `sort_desc` is TRAMA's: `filter`, then `group_by` with keys in order of first appearance and every element, then the sums, then `take`. The readings are: stable descending (equal totals keep their order), the reverse of a stable ascending sort, `heapq.nlargest`, and two Rust spellings: `sort_by` descending, and `select_nth_unstable_by` followed by `sort_by` on the first `n`, which is the pattern of the round-4 J2 Rust arm for `k_nearest` (task 15; corrected after review, see below). A fourth reading, added after review, is that arm's own habit for `top_words`: ties broken by key, ascending. Each result is checked against the four laws of `shop.trama` and against one law it does not have, `top(o, n) == take(top(o, n + 1), n)`.
- **The round-4 arms on a tie**: the Rust and Python `top_words` of `docs/review/_records/round-4/work/J2`, unchanged, on `"b a"` with `n = 1`.
- **Versions:** Python 3.13.18, Node 22.23.5, rustc 1.97.0, Go 1.27.5, OpenJDK 21.0.13, on x86-64 Linux (`out/versions.txt`). Every result is MEASURED with those; no tokenizer is involved.
- **Limits.** The spellings are mine; a model may write another. The tables show what each habit gives, not how often a model has it, which is the census's question. One input per entry, except `shop.top`. One machine. The differing counts in `shop.top` depend on how often totals tie in the generator, so they show that the laws are blind, not how often a real program would differ.
- `tools/r10_names.sh` rebuilds `data/round-10/out/`; two runs gave byte-identical output.

## Results

A bold cell differs from the reading proposed below.

| Case | Proposed | Python | JavaScript | Rust | Go | Java |
|---|---|---|---|---|---|---|
| L1 `group_by(["a1", "b1", "a2"], first char)` | `[("a", ["a1", "a2"]), ("b", ["b1"])]` | `defaultdict` loop: same; **`itertools.groupby`: three groups, `a` twice** | `Object.groupBy`, `Map.groupBy`: same | **`chunk_by`: three groups**; `HashMap`: **key order varies** | map loop: **key order varies** | `groupingBy`: same here, but **hash order** (see the correction) |
| L2 `uniq([3, 1, 3, 2, 1])` | `[3, 1, 2]` | `dict.fromkeys`: same; **`list(set(xs))`: `[1, 2, 3]`, hash order** | `Set`, `indexOf` filter: same | seen-set filter: same; **`dedup`: `[3, 1, 3, 2, 1]`**; **sort then `dedup`: `[1, 2, 3]`**; `HashSet`: **order varies** | seen-map loop: same; **`slices.Compact`: `[3, 1, 3, 2, 1]`**; **sort then `Compact`: `[1, 2, 3]`** | `distinct()`: same; **`HashSet`: `[1, 2, 3]`, hash order** |
| L3 `uniq_by(["ab", "ac", "b"], first char)` | `["ab", "b"]` | seen-set loop: same; **dict comprehension: `["ac", "b"]`** | seen-set filter: same; **`Map` from pairs: `["ac", "b"]`** | seen-set filter: same; **`HashMap` from pairs: `["ac", "b"]`** | **map assignment: `["ac", "b"]`** | **`toMap`: `IllegalStateException`** |
| L4 `sort_desc([(a,1),(b,2),(c,1)], .1)` | `[b, a, c]` | `reverse=True`, `key=-v`: same; **`sorted(...)[::-1]`: `[b, c, a]`** | comparator `y - x`: same; **`.reverse()`, `toReversed()`: `[b, c, a]`** | `Reverse` key, `y.cmp(x)`: same; **sort then `reverse`: `[b, c, a]`** | `SortStableFunc` desc: same; **then `slices.Reverse`: `[b, c, a]`** | `reversed()`: same; **`Collections.reverse`: `[b, c, a]`** |
| L4b `sort_desc \|> take(2)` | `[b, a]` | `heapq.nlargest`: same | | | | |
| L5 `sort_by` stable, 1000 pairs | stable (§3) | yes | yes | `sort_by_key`: yes; **`sort_unstable_by_key`: no** | **`sort.Slice`, `slices.SortFunc`: no** | yes |
| L6 `sum([MAX, 1])` on 64-bit | panic (§4.4) | `9223372036854775808` (no bound) | **`9223372036854776000`** (a float) | **release: `-9223372036854775808`**; debug: panic; `checked_add`: `None` | **`-9223372036854775808`** | **`LongStream.sum`: wraps**; `addExact`: exception |
| N1 `divmod(-7, 2)`, `(7, -2)`, `(-7, -2)` | open, see finding 3 | `divmod`: `(-4, 1)`, `(-4, -1)`, `(3, -1)` (floor) | `trunc` and `%`: `(-3, -1)`, `(-3, 1)`, `(3, -1)` | `/` and `%`: truncate, as JavaScript; `div_euclid`: `(-4, 1)`, `(-3, 1)`, `(4, 1)` | truncate | truncate; `floorDiv`/`floorMod`: floor |
| T1 sort `[U+1F600, U+FF61]` by code point | `[U+FF61, U+1F600]` (§3) | same | **`sort()`, `<`: `[U+1F600, U+FF61]`**; `localeCompare`: same as TRAMA | same | same | **`Collections.sort`: `[U+1F600, U+FF61]`** |

`shop.top`, 2000 cases, 431 of them with a tie between the `n`th and the `(n+1)`th total (`out/shop-ties.tsv`):

| Reading of `sort_desc` | Results that differ from the stable reading | `top_is_bounded` | `top_is_sorted` | `top_ignores_unpaid` | Prefix law (not in `shop.trama`) |
|---|---|---|---|---|---|
| Stable descending | 0 | 2000 | 2000 | 2000 | 2000 |
| Reverse of a stable ascending sort | **999** | 2000 | 2000 | 2000 | 2000 |
| `heapq.nlargest` | 0 | 2000 | 2000 | 2000 | 2000 |
| Tie-break by key, ascending (added after review) | **864** | 2000 | 2000 | 2000 | 2000 |
| Rust `sort_by` descending | 0 | 2000 | 2000 | 2000 | 2000 |
| Rust `select_nth_unstable_by`, then `sort_by` | **337** | 2000 | 2000 | 2000 | **1978** |

`top_of_empty` holds under every reading. The round-4 arms on `top_words("b a", 1)`: Rust gives `[("a", 1)]` (it breaks ties alphabetically), Python gives `[("b", 1)]` (first seen). The J2 test for that task has no tie, so both pass it (`test_py.py` line 32, `test_rs.rs` line 19).

## Findings

**1. The laws of the flagship example cannot see the tie rule, so they cannot check the rewrite §7.1 names.** TRAMA-02 §7.1 class C says that replacing `sort_desc |> take(n)` by a top-k selection is "a rewrite rule of the toolchain, or a change to the code proposed by `trama_bench` and checked by the laws". Annex C §8.1 adds that such rewrites carry "their own obligations (stable ties, key order)". On `shop.top` the obligation is real and the laws do not carry it: an unstable selection, the one the round-4 Rust arm wrote for `k_nearest`, changes 337 of the 2000 results and passes all four laws on every case; the reverse reading changes 999, and that arm's tie-break by key for `top_words` changes 864 (added after review), and both also pass. `top_is_sorted` compares totals, which are equal at a tie, so no law that looks only at totals can tell the orders apart. The prefix law catches 22 of the unstable cases and none of the others. What catches them all is a filled example with a tie at the cut, which is exactly what TRAMA-00 lists among what a definition must show ("one filled example") and what `docs/eval/README.md` asks of task statements. So the rewrite needs a case, not a law: a top-k rewrite is valid when it gives the stable result, and `heapq.nlargest` shows that such a selection exists (its source says it is "equivalent to `sorted(iterable, key=key, reverse=True)[:n]`", VERIFIED, `heapq.py` in CPython 3.13).

**2. "`sort` is stable" does not fix `sort_desc`.** For a descending sort, "stable" is read two ways by the donors themselves, each spelled in all five: equal keys keep their input order (`[b, a, c]`), or the input order is reversed with everything else (`[b, c, a]`, the common "sort, then reverse"). Rust's nearest translation of `sort_desc` can be either, so the translator needs the rule as much as the model does. Three more entries split the same way, by spelling rather than by language:

- `uniq`: first occurrence in input order (`[3, 1, 2]`), hash order (`list(set)`, `HashSet` in Java; it looked sorted on this input, see the correction), or only adjacent duplicates removed (Rust `dedup`, Go `slices.Compact`, `[3, 1, 3, 2, 1]`).
- `uniq_by`: the first element of each key (a seen-set loop) or the last (any spelling that builds a map, in four donors); Java's `toMap` throws.
- `group_by`: every element of a key in one group (Python `defaultdict`, JavaScript, Java) or one group per run of equal keys (Python `itertools.groupby`, Rust `chunk_by`). TRAMA-02 §4.4 already fixes the key order of TRAMA's maps (insertion), so the remaining question is the run reading, which has the same name in the two languages models write most.

TRAMA-02 §4.4's sentence that "a `sort` and a `group_by` complete a stage" and `spec/cases` §2's row on `uniq` and `-0.0` both presuppose an answer that is not written. For T-004 these are four `open` lines; for `spec/cases` they are four rows.

**3. `divmod` is the one entry whose namesake disagrees with the division TRAMA proposes.** `spec/cases` §1 proposes `div` and `rem` that truncate, and `floor_div` and `mod` that round down; T-004 says that `divmod` "stays and says in its entry which pair it returns". The donors give three answers at `(-7, 2)`: Python's `divmod`, the only function of that name among them, floors (`(-4, 1)`); `/` and `%` in Rust, Go, Java and JavaScript truncate (`(-3, -1)`); Rust's `div_euclid` gives a third pair at `(-7, -2)`, `(4, 1)` against `(3, -1)`. A model that writes `divmod` brings Python's habit, so the entry that agrees with the name is the floor pair, `(floor_div(a, b), mod(a, b))`. The other choices are to keep it on `Nat` only, where all readings agree, or to drop it, since `div` and `rem` already exist. Which is the creator's; the data says only that a truncating `divmod` would be the one name in the prelude whose Python namesake gives another answer for negative numbers.

**4. The string-order rows of `spec/cases` pass under UTF-16 order too.** §5's rows `"ab" < "aç"` and `"Z" < "a"` hold under code point order and under the order of UTF-16 code units. They differ only when a character above U+FFFF meets one from U+E000 to U+FFFF: JavaScript's `sort()` and `<` and Java's `String.compareTo` put U+1F600 before U+FF61 (a high surrogate, U+D83D, is below U+FF61), Python, Rust and Go put it after. A translator to the JVM or to JavaScript that uses the native comparison would pass both rows and break §3. One row closes it: `sort(["\u{1F600}", "\u{FF61}"])` is `["\u{FF61}", "\u{1F600}"]`.

**5. A translator note, not an open entry.** `sum` past the largest `Int` is decided (§4.4: a panic). The nearest Rust, `iter().sum()`, panics in a debug build and wraps in release; Go and Java's `LongStream.sum` wrap; JavaScript returns a float. So a Rust translation of `sum` must not be `iter().sum()`. ~~It must use `checked_add`~~ (corrected after review: that stops on `[MAX, 1, -1]`, whose total fits; the spike's sum in `i128`, checked once at the end, is what §4.4 asks).

## Proposals

For the creator, each a yes or no. They are worded as rows of `spec/cases` or `open` lines of T-004; nothing here edits either.

1. **`sort_desc`: equal keys keep their input order.** With the row `sort_desc([("c", 1), ("b", 2), ("a", 1)], .1) == [("b", 2), ("c", 1), ("a", 1)]` (tied names against alphabetical order, corrected after review), and the same sentence in TRAMA-02 §3 beside "`sort` is stable" when §3 is next revised.
2. **A class C top-k rewrite is valid when it returns what `sort_desc |> take(n)` returns, ties included,** and it is checked by a case with a tie at the cut, not by the laws of the program it rewrites. For `shop.top` the case is `top([order(1, "y", 5, Paid), order(2, "x", 5, Paid)], 1) == [("y", 5)]` (corrected after review) (written with the example's own types when the example is next revised).
3. **`uniq` keeps the first occurrence, in input order; `uniq_by` keeps the first element of each key; `group_by` puts every element of a key in one group, keys in order of first appearance, elements in input order.** Three rows, the inputs of L1 to L3.
4. **`divmod`: the floor pair, or `Nat` only, or removed.** The three options with the table above; the creator chooses.
   **Decided by the creator (2026-12-15):** `Nat` only for now. The floor pair, `(floor_div(a, b), mod(a, b))`, is noted as the option to take if `divmod` is later opened to negative numbers. Nothing in `spec/` is edited here; T-004's entry would say this.
5. **A string-order row above U+FFFF**, as in finding 4.
6. ~~**For the translator's notes (not the specification): `sum` with `checked_add`.**~~ Dropped after review: it goes against §4.4, see below.

## Correction (after review)

The [first judgement of this round](validation/round-10.md) reproduced every output byte for byte and found three things to correct and one proposal to drop.

- **The unstable top-k comes from `k_nearest`, and the arm's `top_words` habit was not measured.** `select_nth_unstable_by` appears in the round-4 Rust arm only in `t15_k_nearest.rs`. For `top_words` and `group_totals` the arm breaks ties by key, ascending (`b.1.cmp(&a.1).then_with(|| a.0.cmp(&b.0))`). That reading is now the fourth row of the `shop.top` table: it changes 864 of the 2000 results and passes all four laws and the prefix law. It is the habit closest to `shop.top`, so it is the most likely silent reading in a Rust translation.
- **The tie cases must put the tied names against alphabetical order.** With `a` before `c`, or `x` before `y`, the key tie-break gives the stable answer and the case passes it. Written the other way round, one row catches both the reverse reading and the key tie-break: `sort_desc([("c", 1), ("b", 2), ("a", 1)], .1)` is `[b, c, a]` stable, `[b, a, c]` under both others. Proposals 1 and 2 now say so.
- **Hash order, not sorted order.** `list(set(xs))` and Java's `HashSet` give hash order, which looks sorted for small integers (`list(set([9, 1, 17]))` is `[9, 1, 17]`), and Java's `groupingBy` builds a `HashMap`, so its "same" in L1 is chance. §4.4 already rules hash order out, so no proposal changes, but fewer donors agree with TRAMA on L1 than the table first said. The judgement also notes that TRAMA-03 §3.1 types `group_by` as `Map[k, [a]]`, which rules out the run reading by type: `group_by` needs a row, not an `open` line.
- **`sum` with `checked_add` is dropped.** §4.4 says that `sum` panics only if the total does not fit; `try_fold(checked_add)` panics on `[MAX, 1, -1]`, whose total fits. The spike already does what §4.4 asks (adds in `i128`, checks once at the end), as ADR-0004 decision 3 says. The measurement that `iter().sum()` wraps in release stands as a reason for that approach.

The review also traces the blindness of the laws to review round 5 (`DA.md` F6), which found it by inserting a sort into `shop.top`; what this round adds is the count, the link to §7.1 and the list of entries.

## Reproducing

From the repository root: `research/claude/tools/r10_names.sh`. It needs `python3`, `node`, `rustc`, `go` and a JDK on the path, writes `data/round-10/out/`, and prints the line count of each output. The `shop.top` cases are regenerated from the fixed seed; `out/shop-cases.sha256` checks that they are the ones measured.
