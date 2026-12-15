# Round 8, judged

[Round 8](../round-8.md): do the donor columns of `spec/cases`, written from memory, hold when the programs are run?

**In short: everything reproduces byte for byte, every text the round quotes says what it says, and the round does the check the review that wrote the table said was missing.** Its two strongest results are specific: no file lists the 25 code points that `trim` is said to use, and the total order TRAMA-02 §3 asks for is not the one a Rust translation reaches for. One proposal is a question only the creator can answer, and one is better folded into another.

The round says it brings data, not a new idea. That is accurate: J3 lists these columns under "Not checked" (`docs/review/_records/round-5/J3.md` §7: "nothing was executed"), and the header of `cases.md` says the same.

## What was rerun

- `tools/r8_donors.sh` on this machine, with the same versions the round lists (Python 3.13.18, Node 22.23.5, rustc 1.97.0, Go 1.27.5, OpenJDK 21.0.13, GCC 13.3.0). Every file in `data/round-8/out/`, including the `trim` scan over every code point, comes out byte-identical to the committed one. Note that this is the same kind of machine (x86-64 Linux), so it does not test the dependence on the processor the round names.
- **The quoted texts.** The header of `cases.md` ("from their documentation and from memory, not re-run here"; rule (3), "where they agree, take what they agree on"), the `trim` row ("25 code points, listed in the specification; the three agree"), the `slice`, `ΌΣΟΣ`, `parse_float` and `parse_nat` rows, and TRAMA-02 §3 on floats ("every NaN is one class above all numbers") read as the round quotes them.
- **The list of 25.** A search of `spec/` for any of the code points beyond ASCII and U+00A0 (U+1680, U+205F, U+3000 and the rest) finds only U+0085 and U+2028, in the `lines` row. The list "in the specification" does not exist.

## Two points to add

- **The NaN order depends on the processor, and that breaks rule (1), not only rule (3).** On x86-64, `0.0 / 0.0` gives a NaN with its sign bit set, as the round measured. By the Arm architecture's documentation, its default NaN has the sign bit clear (not run here: there is no Arm machine in this session). So the same Rust program that sorts with `total_cmp` would put that NaN first on one processor and last on the other. That goes against rule (1) of `cases.md`, "one answer on every machine". It makes the round's proposal more pressing, and it suggests what the row should say a translation does: make every NaN the same value before comparing (for example a sort key of "is NaN" and then the number), rather than call `total_cmp` on the value as it comes.
- **Rule (3) and the parsers: the conflict is real but narrow.** The disagreement is only with `"+5"`, `".5"` and `"5."`, which every donor accepts. The other refused forms (`" 5"`, `"1_000"`, `"٣"`, `"-0"` for `parse_nat`) are ones the donors disagree on, so rule (2) already decides them. Accepting the three would not break the law `parse_float(to_str(x)) == x`, which only constrains what `to_str` writes. So both answers are consistent with the rest of the table, and the choice is the creator's.

## Ideas

### Correct the six cells and mark the columns as run, with versions and the script: advance

- **New?** It is J3 §7's missing check, done.
- **Evidence.** Reproduced; each of the six cells was read against its output line.
- **Worth.** The table is what stage 1's prelude is checked against (TRAMA-02 §3: "closed by executable cases before stage 1"), and its rule (2) and (3) choices rest on these columns. Six wrong or partial cells in 37 change at least two choices (`trim` and the NaN order).
- **To advance.** One change to `cases.md` that the creator accepts row by row (TRAMA-00 decision 8). The round's last proposal, citing Java's `Double.equals` as a precedent for `same`, belongs in this same edit rather than as a separate item.

### Write the 25 `White_Space` code points into the specification, and add `trim` rows for U+0085 and U+001C: advance

- **New?** Yes. The row says the list is "in the specification", and it is not.
- **Evidence.** Reproduced over every code point in six spellings. Only Rust and Go match `White_Space` exactly. A Java translation with `String.strip` keeps the very no-break space that started this table.
- **Worth.** It closes the case that started `spec/cases` (TRAMA-02 §3's no-break space), at the cost of a list and two rows.
- **To advance.** The list in TRAMA-02 §3 or `cases.md` §6, and the two rows, by the creator's acceptance.

### Say the order is not IEEE 754 `totalOrder`, and add a row with the NaN of `0.0 / 0.0`: advance

- **New?** Yes. `cases.md` says no operation may tell two NaNs apart, but it does not mention that the natural Rust order does exactly that.
- **Evidence.** Reproduced for Rust, Go, Java, Python and JavaScript. With the processor point above, it is also a rule (1) problem.
- **To advance.** The sentence in TRAMA-02 §3 and the row in `cases.md` §2, with the translation recipe named (every NaN made one value before the comparison).

### Rule (3) against the parsers: an exception in words, or accept `"+5"`, `".5"`, `"5."`: refine

- **Evidence.** Sound, and narrower than it reads (above): three inputs, all on the "every donor accepts" side.
- **To advance.** It is the creator's question. The round states it fairly; it would help to add that either answer leaves the round-trip law intact, so the choice is about how simple the stated grammar is, not about correctness.

### Rows for `split("a,", ",")` and for each end of `to_str`'s positional range: advance

- **New?** Yes. Neither case has a row, and the donors disagree on both (Java's `split` drops the trailing empty string; no donor uses the proposed range of -5 to 15).
- **Worth.** Two to four rows, each a case where a translation would silently differ.
- **To advance.** Added to `cases.md` §4 and §7 with the proposed answers, by the creator.

## Summary

| Idea | Verdict |
|---|---|
| Correct six cells, mark the columns as run (with the `Double.equals` citation) | advance |
| List the 25 code points; rows for U+0085 and U+001C | advance |
| The NaN of `0.0 / 0.0` and the total order | advance |
| Rule (3) against the parsers | refine |
| Rows for `split("a,", ",")` and `to_str`'s range | advance |
