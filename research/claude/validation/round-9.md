# Round 9, judged

[Round 9](../round-9.md): does TRAMA's order of evaluation hold against what Python, JavaScript, Rust, Go and Java do?

**In short: every output reproduces byte for byte, and the two quotes that carry the most weight check out at their source (the Go specification and the round-4 spike).** The most useful result: for the in-place hazards, Rust's compiler does the work, and the silent traps are in Rust's library (`take` on an iterator, `sort_by_key`). Those two are exactly the rules §4.4 states and no executable case tests. Of the five proposals, two advance and three are better folded into another item or parked until a later decision.

The round says it brings data for decided or proposed rules, not a new idea. That is accurate, and it answers the gap J3 names in its own report (`J3.md` §7: "Whether the proposed rules translate to Rust with only the reported copies: argued, not built").

## What was rerun

- `tools/r9_order.sh` on this machine, with the same versions as the round. Every file in `data/round-9/out/` is byte-identical, including the refused Rust spellings, Go's refusal of a repeated map key and the spike run.
- **TRAMA-02 §4.4 and §3.** §4.4 already contains both rules the Rust library breaks: "a stage of a pipeline consumes all of its input, `take` included" and "a function given to a combinator is applied once to each element, in order of index". §3 says the combinators "are intrinsics: the translator emits them as loops". So G5 and G6 test decided rules, not proposals.
- **The spike.** `trama_rt.rs` lines 103 to 112 implement `sort_by` and `sort_desc` as `v.sort_by(|a, b| key(a).cmp(&key(b)))`, as the round says.
- **The Go specification** in the Go 1.27.5 distribution: "the order of those events compared to the evaluation and indexing of x and the evaluation of y and z is not specified" (Order of evaluation), and a map entry created during `range` "may be produced during the iteration or may be skipped". Both are there.
- **What is in `spec/cases`.** Its eight sections cover numbers, text and parsing. None covers the order of evaluation. G5 and G6 exist only as J3's adversarial programs in the review records, and T3013 and T3014 only in that same file.

## One correction for the first proposal

J3's G5 writes the failing function as `100 / x` on `Nat`. `spec/cases` §1 proposes that `/` on integers be an error and names `div(a, b)` instead. When G5 becomes a case, it should be written with `div(100, x)`, or it will test integer `/` as well as the order.

## Ideas

### Add G5 and G6 as cases, with a failing and a panicking function each: advance

- **New?** As cases, yes. The rules are in §4.4. The programs are J3's, and no executable case or law tests them.
- **Evidence.** Reproduced in all five donors. The idiomatic Rust (`iter().map().take(1)`, `sort_by_key`) gives the other answer in silence, and so does the repository's own spike.
- **Worth.** These are the two places where a translator written the natural way breaks §4.4 without any error. A case costs a few lines, and it is also what will catch the spike's `sort_by` (the second idea below).
- **To advance.** A new section of `spec/cases` for the order of evaluation, accepted row by row by the creator, with G5 written with `div`. "A key is called once per element" needs a counter, so it may fit better in the translator's own tests than in a law.

### Add B3b's count of iterations as a case: advance

- **New?** Yes. B3's total is 3 under both readings, so it cannot tell a header read once from a header re-read.
- **Evidence.** Reproduced: 4 iterations with a range in Python, Rust and Go, 2 with a C-style `for` in JavaScript, Java and Go.
- **To advance.** In the same new section, beside B3.

### When the spike becomes the translator, compute each sort key once, in index order: refine

- **Evidence.** Reproduced: `[0]` where §4.4 requires the failure, and 18 key calls for five elements.
- **Correction.** The spike is part of a raw review record, so it should not be edited, and the first idea's G6 case already catches this the day a translator is built from it. A separate proposal adds nothing the case does not enforce. Fold it into the first idea as the reason G6 is needed.

### Record what a Go target must do for §4.4: refine, and park

- **Evidence.** Sound, and the Go specification says it in so many words.
- **To advance.** No second target has been chosen (TRAMA-00 names one only as what "will prove the claim"). Park it with the choice of the second target. If Go is chosen, it becomes one paragraph of that target's translator rules: a temporary for every index in an expression that also contains a call, and a copy of a map before `range`.

### Cite the measured donors for T3013 and T3014: refine

- **Evidence.** Sound: JavaScript `NaN`, Go 1, and Go's compile-time refusal of a repeated constant key.
- **To advance.** T3013 and T3014 exist only in J3's adversarial programs, not in `spec/`. The citation goes with them when they enter `spec/cases` or a diagnostic table, as the round says. It is not an item of its own.

## Summary

| Idea | Verdict |
|---|---|
| G5 and G6 as cases (G5 written with `div`) | advance |
| B3b's iteration count as a case | advance |
| The spike's `sort_by` | refine (fold into G6) |
| What a Go target must do | refine, parked until a second target is chosen |
| Donor citations for T3013 and T3014 | refine |
