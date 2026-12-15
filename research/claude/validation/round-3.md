# Round 3, judged

[Round 3](../round-3.md): declarations of Rust crates, generated from rustdoc JSON and checked by rustc.

**In short: the most solid round of the five on reproducibility, and its findings are real, but it answers a stage-2 question.** Its rule against generated declarations that return a mutable borrow is worth keeping now; the rest is a good prototype to park until ADR-0021 is opened.

## What was rerun

`sh research/claude/tools/round3.sh` from the repository root, rustc 1.97.0, crates from crates.io: it finished in a few minutes with every count of the round (`regex` 161 functions, 119 plain shims accepted and 0 refused, 7 of 7 generic functions with a candidate; `serde_json` 108, 52 accepted and 0 refused, 18 of 20), and the final cards it wrote are byte for byte the committed [regex.cards](../data/round-3/regex.cards) and [serde_json.cards](../data/round-3/serde_json.cards). The smoke test passes.

## Method notes

- **The smoke test for the lost write proves less than it seems.** It assigns `Null` to the local that holds the copy, which would not write into the map in Rust either. The finding is still right, by construction: a shim that returns an owned copy cannot carry a write back. It is INFERRED from the design, not MEASURED by the test. A test that changes the copy's content (an `insert` into the returned object) and then reads the map would show it.
- **Finding 6 compares cards with the whole rustdoc text.** The 3,294 tokens of `regex`'s cards are set against 34,568 tokens of documentation, examples included. The fairer comparators are what an agent reads in Rust (the signatures, not measured) or the first paragraphs (2,378 tokens, which the round also reports and which cost less than the cards). "Less than a tenth of the documentation" is true and not the comparison that matters.
- **Two small, pure-ish crates.** The round says so. `tokio` or `serde` itself would map far worse.

## Ideas

### Generate outside declarations from rustdoc JSON, each checked by a shim: refine (park until ADR-0021)

- **New?** In part. ADR-0021 question 3 already names "generated from what a target publishes about a library's types" as an option. New here: the shim that makes rustc check each declaration, and the concrete failure cases.
- **Evidence.** Reproduced exactly.
- **Worth.** High for pillar 3 at stage 2; nothing for stages 0.5 and 1, which CLAUDE.md lists as the work now. Round 1's own critical review argues against adding design before measuring, and this is design.
- **To advance.** Nothing now. When ADR-0021 is opened, this round is its first evidence.

### Refuse a generated declaration whose result is a mutable borrow, except the receiver: advance

- **New?** Yes.
- **Evidence.** Sound by construction (see the method note); seven cases in `serde_json`, and round 4 found the same shape written by hand in every Rust sample.
- **Worth.** One line in a future generator that prevents a silent loss of writes. Cheap and certain.
- **To advance.** Carry it into ADR-0021 as a rule when that record is written; and fix the smoke test so it measures what it claims.

### Generic outside functions by instantiation; `serde_json::Value` as `Json` by decision: refine

- **New?** Yes.
- **Evidence.** Sound: every candidate type compiles for (de)serialization, so rustc cannot choose.
- **To advance.** It is a decision for ADR-0021 together with TRAMA-02 §5's `Json`; nothing to do before then.

### An owned record for a borrowing type whose methods are all getters: refine

- **New?** Yes.
- **Evidence.** It works for `Match`, and the round shows why the condition matters (without it, `Captures` compiled and dropped every group). Two crates are too few to know how often the condition holds.
- **To advance.** Try it on two or three more crates when ADR-0021 is opened.

The naming question (joined path at about twice the tokens) is rightly left open; it belongs to ADR-0021 questions 1 and 7.

The correction of finding 2 made in round 4 checks out: J3's proposed text for TRAMA-02 §8 answers the pair (8.4) and the second updated argument (8.1). "J3 §8.4" means item 8.4 inside section 3 of [the J3 record](../../../docs/review/_records/round-5/work/J3/adr-0019-rules.md), which has no section 8 of its own; worth saying once, since a reader looking for §8 will not find it.
