# ADR-0006 — Laws are part of the program

Date: 2026-12-13 · Status: working assumption · Decider: the creator · Based on: annex [C](../../docs/research/annexes/C-Performance-without-low-level-authoring.md) §5 and §8.4; annex [A](../../docs/research/annexes/A-Languages-for-agents.md) §3.3 and §6.1.

## Context

- **Agents distrust the tests they are given** and invent inputs of their own, and they keep revising solutions that already pass. Both are measured sources of wasted tokens (annex A §3.3).
- **Plans need a reference.** A promise that an optimisation preserved a result is only as good as the inputs it was tried on (annex C §5).
- **The pieces exist separately.** Unison caches test results by hash; AILANG has contracts that return counterexamples and a reference evaluator as oracle for its fast back end; midad checks identical output across back ends (annex A §2 and §4.1). Properties with generated inputs as first-class definitions were found in none of them.

## Decision

1. **`law` is a kind of definition**: a boolean function whose parameters are generated from their types. With no parameters it is an example.
2. **A law is a node of the graph.** It runs again when something it depends on changes, and its result is cached by hash.
3. **Runs are reproducible within an implementation.** Inputs are decoded from a sequence of choices; the seed derives from the law's elaborated term, so neither a rename nor editing the function under test reshuffles its inputs; a small domain is enumerated in full. Two implementations need not try the same inputs: the conformance corpus stores the inputs it wants tried (TRAMA-02 §6).
4. **A failing law reports a small input that breaks it and the value obtained.** Shrinking works on the sequence of choices. The input can be committed next to the law as a law without parameters, so that a reviewer and a fresh clone try it too; the index outside Git is only a cache.
5. **Generator health is reported with every result**: the share of inputs discarded by `implies`, and a law that discards nearly everything is an error.
6. **A broken law does not block saving**, unless `strict` is set, and a type error always blocks. In the repository a failing law fails `trama check` unless the text marks it as known to fail, so the state of the laws is visible in a diff and enforced in continuous integration.
7. **`all laws pass` is the terminal signal** of a change.
8. **Laws feed the comparison of plans.** Their inputs, plus generated ones, are what a planned version is run on against the unplanned one ([ADR-0004](0004-value-semantics-and-plans.md)).
9. **No solver in v0.1.** Later, and only for small algebraic facts about a reducer (associativity, commutativity, identity), where a proof raises a reordering directive from *tested* to *checked*.

## Alternatives rejected

- **Example tests only** (Zero's `test` blocks). They check the cases someone thought of, which is what the agent then distrusts.
- **Contracts discharged by a solver** (AILANG, Dafny, Verus). Stronger when they hold. Dafny's own blog describes proofs that break on irrelevant edits (annex C §5.3), which in an agent loop is a cost with no bound.
- **Tests outside the language.** Not tied to definitions, not cached by hash, not usable as a reference for plans.

## Consequences and risks

- **A law can be wrong.** In a study where an agent wrote property tests for 100 Python packages, 56% of its bug reports were valid on manual review (annex C §5.2). A failing law is evidence to read, which is why the input and the value are always shown.
- **Generators have to be derived** for every user type, with a size distribution that is not trivial.
- **Running laws on every change costs time.** The cache and a budget bound it; the budget is the host's.
- **Only pure code.** A law's one possible effect is `fail`. Code with other effects needs doubles for them, which is outside v0.1.
- **The comparison of plans is a second line of defence**, not a proof: Halide calls its own a sanity check, and a wrong vectorisation has passed both unit tests and a bounded verifier (annex C §5.1 and §8.1).
