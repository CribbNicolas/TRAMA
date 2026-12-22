# What the review of the whole project found

Four reviewers read the project at commit `83ca21b`, one area each, without editing: the specification against the code, the decisions and records, the tasks and the evaluation, the research and the ideas. This is their result as one list. It replaces the order of work in [the plan after reading Rattle](PLAN-after-rattle.md) where they differ, and is itself a proposal.

**[c]** marks what was checked again, by running it or at its source, after the reviewer reported it. The rest is the reviewer's reading and is confirmed when it is taken up.

## Where this stands

- **Decided by the creator**: 1 (a gate failure is a correction that happened; hidden failures apart), 2 (`fail EmptyInput` with no declared type; the row lists the cases), 3, 15, 16 and 17, as proposed.
- **Fixed with this page**: the runner's four faults; `xs.lenght()`, `x |> Some`, the unsafe `let` and the colliding copy in the pass over names; `check_names.py`; the texts out of date; T-017's gate and T-010's text; the specifications of the held-back tasks, moved to a file of their own.
- **Since then**: T-017 ran its gate and stopped, 12 of 12 at the first attempt; the loop is to be measured on changes inside a repository (T-026).
- **Left**: decisions 4 to 14, 18 and 19; in the pass, repeated names in one pattern or type, and constructors of two namespaces in a pattern; `(xs[0], xs[1]) = …`; cases from each alternative of the EBNF; the recount of the size prior; T-016's parts C to E; the cuts of §3.

What follows is the list as it was found.

## 1. To decide, by the creator

### Before anything is measured

1. **What a failure is in T-017's gate.** [c] The loop ends when the visible examples pass; a program that then fails the hidden vectors is one attempt, unsolved, with no correction. Proposed: a failure is "at least one correction happened", and hidden failures are reported apart.

### Before the checker

2. **What "failures are inferred tags" means.** [c] TRAMA-00 decides it; TRAMA-02 §4.2, the skill and the examples still use declared failure types. Rows, `catch` and signatures rest on it.
3. **The checker before the card.** The card shows effects and failures, and only the checker infers them. Proposed order: checker, card, translator.
4. **Updating a receiver.** [c] TRAMA-00 says `x.f(a)` does not update `x`; ADR-0019, a working assumption, says `place.f(a)` updates the place. One of them needs another form.
5. **Integers and constraints.** [c] `div` takes `Int` and `len` gives `Nat`, so `div(len(xs), 2)` does not check; `Num` includes `Float`, so no constraint says "any integer".
6. **Which types satisfy `Eq`, `Ord`, `Hash` and `Num`**, and which types text interpolation accepts. Proposed: one table.
7. **Maps given to list functions**: which functions take one as pairs, and what `filter` returns on a map.
8. **Smaller rules with no text**: `return`, `break` and `continue` inside a lambda or outside a loop [c: `break` outside a loop is accepted]; the value of a block that ends in a statement; a field or a call on a value whose type is not known yet; the rows of nested function types.
9. **A parameter named like an effect.** [c] `clock: () -> Nat` with `! {clock}` has two readings and is accepted.
10. **The `//` comment.** [c] TRAMA-01 §12 says it closes before stage 1, and it is open.

### Before the translator and the tool surface

11. **Failures at run time in TRAMA's terms**, and how translated code keeps the limits of depth and steps. TRAMA-00 leaves the first to stage 2; stage 1 already runs programs.
12. **How a change is written** in stage 1, when the store and the formatter come in stage 2.
13. **What an answer looks like**: its size limit, which fixes are applied unasked, the card's laws by name or in full. [c] In full, cards cost 12% more than the definitions of the five example functions; by name they save 48% (round 12).
14. **What is left of the four tools** of ADR-0007 and TRAMA-03 after ADR-0020 says "one tool" [c].

### About the project

15. **The place beside Rattle.** Proposed now: leave it out of DIRECTION.md. The sentence says TRAMA "makes it cheap", which nothing shows, and the comparison that matters is with Python and Rust.
16. **Laws pure and total: not as a rule today.** A law may `fail` [c], and a panic inside one is a third outcome [c]. The question is what would be lost by restricting them.
17. **T-018 out of the list**, kept as an idea: translated safe Rust already has memory safety from its own compiler.
18. **The rule to stop**: three months from when, and what counts as favourable.
19. **DIRECTION's first concept**, "short input answers better and faster": the reviewer found support for "better", mixed, and none for "faster".

## 2. To fix, with no decision needed

**The runner** (`tools/eval`), before any call:

- [c] A U+2028, U+2029 or U+0085 in an answer makes the results unreadable: `splitlines()` on JSON written unescaped.
- [c] The pilot is always the first task by name, one of the dearest; the projection can stop a run falsely.
- [c] The summary does not read `passed_examples`: a loop that never passed looks like one that passed at the fourth attempt.
- [c] An unsteady floor is recorded and does not fail the calibration.
- T-010's own ceiling is not enforced by the code.

**T-017 and T-010**:

- [c] The gate is coarse: at a true rate of 75% it stops 65% of the time.
- The gate's sample must not be reused as Python's baseline: the set survives only when that sample did badly.
- [c] Round 4 already saw Opus 5.5 solve five state exercises of this source at the first attempt. Cite it in the expectation.
- T-010 is not ready: the held-back mutants are pending; it asks for Claude Code 2.1.349 and the machine has 2.1.355 [c].
- The size prior, 1.26 times Python and 0.80 times Rust, was reported to predate `let` and the return types. Recount it by script.

**The pass over names and the parser**:

- [c] `xs.lenght()` gives nothing, not even under `--unknown`, which T-010 uses to count the names models reach for.
- [c] `x |> Some` is an unknown name.
- [c] A fix marked `safe` writes `let x =` inside both branches of an `if` and leaves `x` unknown after it.
- [c] `type A(x: Int, x: Str)` gives nothing.
- [c] `(xs[0], xs[1]) = …` is refused with a message that lists an index as valid. The EBNF of TRAMA-01 allows it.
- Reported: a constructor in two namespaces cannot be written in a pattern; `x: shop.order` parses as a type variable; the T2004 fix can collide with a parameter.
- `check_names.py` should fail on every code it does not expect, and cases should be derived from each alternative of the EBNF.

**Texts out of date**:

- [c] README: "nothing is built" if first attempts are not cheaper, against TRAMA-00; the census as the next step; "annexes A to I".
- [c] TRAMA-02 §7.1 and TRAMA-03: a change of algorithm "checked by the laws". Three readings of `shop.top` pass its four laws.
- [c] TRAMA-02: a panic makes a law fail; text indexing open. Both are decided.
- DIRECTION: "a signature is a complete contract", which TRAMA-00 says is not true yet; "every measurement so far was made by reviewers on text".
- [c] ADR-0005 rejects propagation with no mark, which is now decided. [c] ADR-0016 says no source is emitted for other languages, against ADR-0018.
- [c] IDEAS.md points at numbered decisions of TRAMA-00 that no longer exist.
- [c] The skill is 3,123 tokens; TRAMA-03 and T-010 give other counts.
- T-016 is partly done: parts C to E remain.
- `tools/eval/build_tasks.py` shows pieces of the held-back tasks to whoever opens it. Move them out.

## 3. To cut or mark as history

- Mark historical: `docs/research/01-Origin.md`, `02-Second-round.md`. Label annexes B and E as serving the host.
- Fold `docs/before-implementation.md` into the task list.
- Remove `tools/eval/pilot.py` and `census/kit/census_names.py`, once their figures are kept.
- Creator: `docs/review/_records` is 516 files and 3.3 MB on disk [c]. It is declared unedited.

## 4. Missing from the task list

The rest of the semantics; the checker of types, effects and failures; what an answer looks like; the smallest surface; the naive translator with its prelude; a TRAMA arm that runs programs; tasks that change a repository, needed if T-017's gate stops.

## 5. Proposed order

1. The fixes to the runner, and decision 1.
2. The stale texts, the bugs of the pass over names, and what remains of T-016.
3. T-017, up to its gate. T-006 beside it.
4. Decisions 2 to 10, then the checker.
5. T-010, after a session closes the held-back mutants.

## Not covered

`tools/eval/test_runner.py` was not run: Docker was off. No outside source was fetched again except a spot check of annex L. The held-back tasks were not opened, though one reviewer saw the pieces in `build_tasks.py`.
