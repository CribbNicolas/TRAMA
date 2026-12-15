# Round 11: does the behaviour comparison see what the laws do not?

**Question.** Round 10 found five list entries whose readings differ only when two values are equal: tied totals in `sort_desc`, repeated elements in `uniq`, repeated keys in `uniq_by` and in a map. On `shop.top` the laws of the example cannot see any of these differences. ADR-0012 decision 5 offers a second check that needs no law: every change of a pure definition runs both versions "on generated inputs, with a seed derived from the two hashes and a fixed budget", and the answer says `behaviour same on 200 inputs` or `behaviour differs`. Those inputs come from TRAMA-02 §6, which says how inputs are decoded but not how large the values are, and that "two implementations need not agree". So does the comparison see these changes, and what must generation do for it to?

**New, as far as the repository goes.** Nothing in `spec/`, `docs/eval`, the census or the annexes speaks of how often generated values are equal (searched for duplicate, collision, equal keys, small domain). Annex F covers coverage, targeting and discards; §6 has one open item about integer limits.

**Short answer.** It depends on one choice that §6 leaves to the implementation. With values drawn uniformly over the type, the comparison never sees a tie in `shop.top` or a repeat in `uniq` over 200 inputs, in any of 200 seeds. With values that start small and grow, it sees every change in every seed, within 68 inputs at most. The two libraries an implementer in Rust or Haskell would reach for sit on opposite sides: proptest's `any::<i64>()` is uniform over the whole range, and QuickCheck's `Int` is bounded by the size. One sentence in §6 fixes it, and it is compatible with §6's open proposal on limits.

## Method and limits

- **Pairs of versions with one signature** (`data/round-11/collide.py`), written in Python with TRAMA's meaning as proposed in round 10:
  - `shop.top`, stable descending, against three other readings: the reverse of an ascending sort, a tie-break by key, and ties in a hash order (a stand-in for an unstable selection; FNV-1a, so runs repeat).
  - `uniq` on `[Int]`, first occurrence against adjacent duplicates only.
  - `uniq_by(ws, len)` on `[Str]`, first against last. (A function parameter is not generated in v0.1, T5005, so the key is fixed.)
  - A count of words in a map, where a key put again either keeps its place or moves to the end (census meaning item M5, still undetermined).
  - `divmod`, floor against truncate, as a control: it needs no equal values.
- **Four generators**, each type-derived:
  - *wide*: uniform over the type. `Int` over 64 bits, `Str` of 0 to 10 printable ASCII characters, lists of 0 to 10 elements.
  - *sized*: the size is the input's index modulo 100. `Int` in [-size, size], `Nat` in [0, size], `Str` and lists of at most `size` elements.
  - *sized with limits*: as sized, but one `Int` or `Nat` in 8 is a limit or a wide value instead (§6's open proposal).
  - *pool*: as sized, but within one input a value repeats an earlier one of its type with probability 1/4.
- **The comparison as ADR-0012 states it**: 200 inputs per change, and one seed per change. 200 seeds stand for 200 different changes. A change counts as seen when any of its 200 inputs gives different results. "Largest first index" is the latest input at which a seen change was first seen.
- **Limits.** The generators are mine. *sized* follows QuickCheck's rule for `Int`, and its lists and strings are an approximation. Hypothesis, whose design §6 follows (choices decoded into values), was not run here. Python's `random`, one machine. Counts are of seeds, not a measure of any real program. Every number is MEASURED with Python 3.13.18; no tokenizer is involved.
- `tools/r11_collide.sh` writes `data/round-11/out/collide.tsv`; two runs gave byte-identical output.

## Results

Changes seen, of 200 (largest first index in brackets):

| Pair | wide | sized | sized with limits | pool |
|---|---|---|---|---|
| `shop.top`: stable vs reverse of ascending | **0** | 200 (40) | 200 (42) | 200 (42) |
| `shop.top`: stable vs tie-break by key | **0** | 200 (51) | 200 (51) | 200 (48) |
| `shop.top`: stable vs ties in hash order | **0** | 200 (66) | 200 (68) | 200 (42) |
| `uniq`: first occurrence vs adjacent only | **0** | 200 (17) | 200 (19) | 200 (15) |
| `uniq_by(ws, len)`: first vs last | 200 (6) | 200 (13) | 200 (13) | 200 (15) |
| A map count: a key put again keeps its place vs moves to the end | 200 (63) | 200 (52) | 200 (52) | 200 (16) |
| `divmod`: floor vs truncate (control) | 200 (7) | 200 (17) | 200 (16) | 200 (22) |

## Findings

**1. Under uniform generation, a change that needs two equal numbers is invisible.** In `shop.top` and `uniq` the readings differ only when two totals or two elements are equal. Two independent 64-bit values are equal with probability 2^-64, so the comparison reported `behaviour same` for all 600 `shop.top` changes and all 200 `uniq` changes, 40,000 inputs per pair. Text and small keys still collide under the same generator: the empty string and one-character strings are common, and `len` has eleven values. So the blindness is specific to numbers and other wide types. In practice that means sums, counts used as sort keys, ids and prices, which is where ties happen.

**2. Whether TRAMA has this blindness is left to the implementer, and the obvious Rust choice has it.** §6 fixes the decoding and leaves the distribution free ("two implementations need not agree"). ADR-0008 makes Rust the language of the tools. proptest's `i64::ANY` "Generates integers with completely arbitrary values, uniformly distributed over the whole range" (VERIFIED, proptest 1.5.0 `src/num.rs` doc comment; the repository's references cite 1.12.0, which I did not check). QuickCheck's `Int` is `sized $ \n -> ... chooseInt (-n, n)`, whose maximum absolute value "depends on the size parameter" (VERIFIED, QuickCheck 2.14 `Test.QuickCheck.Arbitrary`). A first executor built on proptest's defaults would give the *wide* column.

**3. With size-scaled values, ADR-0012's budget is enough.** Every change was seen within 68 inputs, against a budget of 200. Adding limit values at 1 in 8, as §6 proposes, changed no count and moved the latest first index by two inputs at most. So the two goals do not conflict: the limits catch overflow, and the small values catch ties. Reusing earlier values (*pool*) made some changes appear sooner, but it caught nothing that *sized* missed, so it is not proposed.

**4. This gives round 10's §7.1 finding a better remedy.** A class C change proposed by `trama_bench` is a change of a pure definition, so ADR-0012 decision 5 already compares it with the version it replaces. With size-scaled generation that comparison sees all three tie readings of `shop.top` (`sort_desc` reversed, a key tie-break, an unstable order). The laws see none of them. So §7.1 can say what actually checks the change: "checked by the behaviour comparison (ADR-0012)". A rewrite rule of the toolchain is tested the same way by decision 2 (`from == to` on generated inputs). The tie case of round 10 stays useful as an input of the conformance corpus (ADR-0016), which is where §6 puts the inputs an implementation must try. It no longer has to carry the check alone.

## Proposals

For the creator, each a yes or no. Nothing in `spec/` is edited.

1. **TRAMA-02 §6: equal generated values are common.** ~~In words: numbers, texts and lists are drawn from a size that grows with the input's index.~~ Worded after review as the property, not the mechanism: two generated values of the same type are equal often enough that a change visible only on equal values is found within the budget; limit values come at a stated rate as well. §6 leaves the size schedule free on purpose, and the second proposal is what checks the sentence.
2. **A self-test of the generator in the conformance corpus.** Two pairs of versions known to differ only on equal values must each give `behaviour differs` within the budget: `uniq` first occurrence against adjacent only, and a `shop.top` tie pair (added after review: the `uniq` pair alone passes Hypothesis, which misses `shop.top` ties). It tests the generator, not a program, and it fails at once for an executor that took a uniform default.
3. **§7.1 class C: "checked by the behaviour comparison (ADR-0012)" in place of "checked by the laws", and a `trama_bench` proposal whose comparison gives `behaviour differs` is withdrawn, not saved** (the clause added after review: decision 5 otherwise never blocks saving). This replaces round 10's second proposal: the tie case with tied names against alphabetical order becomes a corpus input.

## Correction (after review)

The [first judgement of this round](validation/round-11.md) reproduced the output byte for byte, checked the proptest quote in 1.5.0 and in 1.12.0, and ran the generator the round left out.

- **Hypothesis, the design §6 follows, sits in between.** Run with Hypothesis 6.174.1 on this round's pairs (`Int` over the full type, 200 examples, 100 seeds), it sees every `uniq` change but only 89, 71 and 69 of 100 `shop.top` tie changes. So finding 2's split between a uniform library and a sized one is incomplete: §6's own model, left free, also misses about a quarter of the ties within the budget.
- **Proposal 1 is worded as a property.** "Values start small and grow" names one mechanism, and §6 leaves the schedule free; the sentence now states what generation must achieve, and proposal 2 checks it with a `shop.top` tie pair beside the `uniq` pair.
- **§7.1 needs a withdrawal clause.** ADR-0012 decision 5 never blocks saving, so a `trama_bench` proposal that the comparison finds different must be withdrawn; proposal 3 now says so.
- **Two small notes.** The `Pool` generator's docstring called it "the proposal of this round"; it now says measured, not proposed. Under *wide*, two paid orders of one customer often overflow `sum`, so both versions panic alike and count as the same; customers rarely repeat under *wide*, so no count moves, but a real executor would report these as stops (§6's open item).

## Reproducing

From the repository root: `research/claude/tools/r11_collide.sh`. It needs Python 3 only and writes `data/round-11/out/`.
