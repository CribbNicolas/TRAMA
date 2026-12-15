# Round 10, judged

[Round 10](../round-10.md): which list entries of the prelude does a habit from another language read another way, and do the laws of `shop.trama` notice?

**In short: every output reproduces byte for byte, and the main result holds. On `shop.top`, readings of `sort_desc` that differ on ties pass all four laws, so TRAMA-02 §7.1's top-k rewrite cannot be "checked by the laws".** Three claims need correcting. The unstable top-k pattern comes from a different task of the round-4 arm than the round says. That arm's own habit for `top_words`, a tie-break by key, was not measured, and both proposed tie cases miss it. And `list(set(xs))`, Java's `HashSet` and Java's `groupingBy` give hash order, which only looks sorted on the round's small inputs. One proposal, `sum` with `checked_add`, goes against §4.4 and is already done right in the spike. Of the six proposals, four advance (two with a corrected row), one is the creator's choice and one is dropped.

The round says it brings data, not a new idea. That is accurate. The sentence it measures is in TRAMA-00 ("two versions of one function that order ties differently have the same signature and pass the same laws"), and it comes from review round 5 (`DA.md` F6), which found the same blindness by inserting `|> sort(.0)` into `shop.top`. What is new is the count, the link to §7.1 and the list of entries.

## What was rerun

- `tools/r10_names.sh` on this machine, with the same versions as the round. Every file in `data/round-10/out/` is byte-identical: the five donors, Rust in release and in debug, the 2000 `shop.top` cases with their hash, and the two round-4 arms on a tie.
- **The quotes.** TRAMA-02 §3 has "`Str` orders by code point" and "`sort` is stable". §7.1 class C has "checked by the laws". Annex C §8.1 has "their own obligations (stable ties, key order)". T-004 has `divmod` "stays and says in its entry which pair it returns". `docs/eval/README.md` asks that ties be stated in neutral words. The `heapq.nlargest` docstring in CPython 3.13 has "Equivalent to: sorted(iterable, key=key, reverse=True)[:n]". All are there, as quoted.
- **The round-4 arms.** `J2/rs/t01_top_words.rs` sorts with `b.1.cmp(&a.1).then_with(|| a.0.cmp(&b.0))`, and so does `t05_group_totals.rs`. `select_nth_unstable_by` appears only in `t15_k_nearest.rs`. The round's donor file `shop_ties.rs` cites `t15` correctly.
- **The spike** (`J1/rust/trama_rt.rs`). Its `sort_desc` is `v.sort_by(|a, b| key(b).cmp(&key(a)))`, a stable sort in which equal keys keep their input order. Its `group_by` fills a map that keeps insertion order, with every element of a key in one group. Its `sum_i` adds in `i128` and checks once at the end.
- **What the spec already settles.** TRAMA-03 §3.1 shows `group_by : ([a], (a) -> k) -> Map[k, [a]]`, and TRAMA-02 §4.4 says that maps and sets iterate in insertion order and that hash order cannot be observed. §4.4 also says that "`sum` over integers panics only if the total does not fit".

## Three corrections

**1. The unstable top-k pattern is from `k_nearest`, not `top_words`.** The method section says that `select_nth_unstable_by` followed by `sort_by` is "the pattern of the round-4 J2 Rust arm for `top_words`". It is that arm's pattern for `k_nearest` (task 15). For `top_words`, and again for `group_totals`, the arm broke ties by key: equal counts in alphabetical order. That reading was not among the five measured. Rerun on the round's 2000 cases with the round's own script (sort by total descending, then by customer ascending), it changes **864** results, and it passes all four laws and also the prefix law (2000 of 2000 each). So the arm's habit for the task closest to `shop.top` is the third silent reading. It is the most likely one in a Rust translation, and the round's numbers leave it out.

**2. Both proposed tie cases miss that reading.** The `sort_desc` row puts its tied names in alphabetical order, and so does the `shop.top` case:

| Input | Stable (proposed) | Reverse of ascending | Tie-break by key |
|---|---|---|---|
| L4 `[(a,1), (b,2), (c,1)]` | `[b, a, c]` | `[b, c, a]` | `[b, a, c]`, passes |
| `[(c,1), (b,2), (a,1)]` | `[b, c, a]` | `[b, a, c]` | `[b, a, c]`, fails |
| `top`, `x` then `y`, both 5, `n = 1` | `x` | `y` | `x`, passes |
| `top`, `y` then `x`, both 5, `n = 1` | `y` | `x` | `x`, fails |

Writing the tied names against alphabetical order makes one row catch both other readings. It costs nothing.

**3. "Sorted" and "same" are hash order.** For `uniq`, the round lists `list(set(xs))` and Java's `HashSet` as giving a sorted result. Both give hash order, which looks sorted for small integers: `list(set([9, 1, 17]))` is `[9, 1, 17]`, and Java's `HashSet` of `100, 3, 40, 17` iterates as `[17, 3, 100, 40]`. Likewise, Java's `Collectors.groupingBy` builds a `HashMap`, so the "same" in row L1 is chance. With keys `q, b, a, mm` it iterates `mm, a, q, b`. So Java belongs with Go and Rust's `HashMap` on L1, "key order varies". None of this changes a proposal: §4.4 already excludes hash order. But the table overstates how many donors agree with TRAMA on L1.

## Ideas

### `sort_desc`: equal keys keep their input order: advance

- **New?** As a written rule, yes. §3 says only "`sort` is stable", and the round shows that "stable" is read two ways for a descending sort, in every donor.
- **Evidence.** Reproduced. Every donor has both spellings, and the reverse reading changes 999 of 2000 `shop.top` results without breaking a law.
- **Worth.** It costs one sentence and one row, and it agrees with the spike, which already does this. It is also what makes the next idea checkable.
- **To advance.** A row in a lists-and-maps section of `spec/cases`, with the tied names against alphabetical order (correction 2): `sort_desc([("c", 1), ("b", 2), ("a", 1)], .1) == [("b", 2), ("c", 1), ("a", 1)]`. The sentence goes beside "`sort` is stable" when §3 is next revised. The creator accepts it.

### A §7.1 class C top-k rewrite is checked by a case with a tie at the cut, not by the laws: advance

- **New?** Partly. That the laws cannot see ties is in TRAMA-00, from review round 5. That this voids §7.1's own check for the one example rewrite it names is new. Annex C lists stable ties among the obligations, but says nothing about how they are checked.
- **Evidence.** Reproduced: 337 (unstable selection), 999 (reverse) and, by this review, 864 (key tie-break) differing results, and all four laws pass under all of them. The prefix law catches only 22 of the unstable cases. `heapq.nlargest` shows that a selection with the stable result exists.
- **Worth.** It matters at stage 4 (plans), not stage 1. But it corrects a sentence of §7.1, which is cheap to do now while the text is open.
- **To advance.** Amend §7.1 class C from "checked by the laws" to "checked against `sort_desc |> take(n)`, ties included, by a case with a tie at the cut". For the case, put the tied names against alphabetical order: `top([order(1, "y", 5, Paid), order(2, "x", 5, Paid)], 1) == [("y", 5)]`. The `x`-first case of the round passes the key tie-break. Rewording §7.1 is the creator's call.

### `uniq` and `uniq_by` keep the first occurrence; `group_by` groups every element of a key: advance

- **New?** `uniq_by` first or last is open in the spec, and so is `uniq`'s position rule against an adjacent-only `dedup`. `group_by` is mostly settled already. TRAMA-03 §3.1 gives it the type `Map[k, [a]]`, and a map cannot hold a key twice, so the run reading of `itertools.groupby` and `chunk_by` is ruled out by type. §4.4 fixes the key order, and the spike groups exactly as proposed.
- **Evidence.** Reproduced, with correction 3: the third reading of `uniq` is hash order, which §4.4 already excludes. The readings that remain open are adjacent-only and first or last.
- **Worth.** These are three rows with small inputs, and they catch a translator that reaches for `dedup`, `chunk_by` or a map built from pairs. That last one is the four-donor habit for `uniq_by`, and it keeps the last element of each key.
- **To advance.** Three rows in the same section. For T-004, `uniq` and `uniq_by` get `open` lines. `group_by` needs a row but no `open` line: its own entry can cite TRAMA-03's type and §4.4.

### `divmod`: the floor pair, `Nat` only, or removed: refine (the creator's choice)

- **New?** No. T-004 already has `divmod` saying "which pair it returns". The round adds the deciding datum: Python's `divmod`, the only function of that name among the donors, rounds down.
- **Evidence.** Reproduced at all three sign pairs. Rust's `div_euclid` gives a third answer at `(-7, -2)`.
- **Note.** `spec/cases` rule (2) says "an error or a named function beats a silent choice", and §1 already makes `-7 % 2` an error for this very disagreement. By that rule, a truncating `divmod` on `Int` is the one choice that conflicts with the case table's own principle. Each of the other two options fits it.
- **To advance.** The creator picks one of the three options. It is a single `open` line in T-004.

### A string-order row above U+FFFF: advance

- **New?** Yes. `spec/cases` §5 rejects UTF-16 units for indexes, but its order rows cannot tell code point order from UTF-16 order.
- **Evidence.** Reproduced: JavaScript's `sort()` and `<` and Java's `compareTo` put U+1F600 first, while Python, Rust and Go put U+FF61 first. It follows from surrogates (U+D83D is below U+FF61).
- **Worth.** One row, and it guards §3 against a JVM or JavaScript target. Even with Rust as the only target it costs nothing.
- **To advance.** Add `sort(["\u{1F600}", "\u{FF61}"]) == ["\u{FF61}", "\u{1F600}"]` beside the two rows of §5. The creator accepts it.

### A translator note: `sum` with `checked_add`: drop

- **Already decided, and the note as written breaks it.** §4.4 says that "`sum` over integers panics only if the total does not fit". A `try_fold(checked_add)` panics on `[MAX, 1, -1]`, whose total `MAX` fits. That is a stop the reference does not make, and an order-dependent one, which is what §4.4's sentence exists to rule out. The spike already does what §4.4 asks: it adds in `i128` and checks once at the end (`trama_rt.rs`, `sum_i`). The round's measurement still stands: `iter().sum()` wraps in a release build. But it is a reason for the spike's approach, not a new note. ADR-0004 decision 3 also names "integer sums checked once at the end".

## Summary

| Idea | Verdict |
|---|---|
| `sort_desc` keeps the input order of equal keys (row with the tied names against alphabetical order) | advance |
| §7.1 class C top-k is checked by a tie case, not the laws (case with `y` before `x`) | advance |
| `uniq`, `uniq_by` keep the first; `group_by` every element of a key (already settled by type and §4.4) | advance |
| `divmod`: floor pair, `Nat` only, or removed | refine, the creator's choice |
| A string-order row above U+FFFF | advance |
| `sum` with `checked_add` | drop: against §4.4; the spike already checks once at the end |
