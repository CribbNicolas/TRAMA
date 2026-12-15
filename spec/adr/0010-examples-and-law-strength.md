# ADR-0010 — Example values filled by evaluation, an example beside each signature, and law strength

Date: 2026-12-14 · Status: proposed · Decider: the creator · Based on: annex [F](../../docs/research/annexes/F-Tests-holes-and-constraints.md) §1, §2, §3, §5.3 and §8.1 to §8.3; annex [C](../../docs/research/annexes/C-Performance-without-low-level-authoring.md) §5.2; annex [D](../../docs/research/annexes/D-NERD-and-token-measurements.md) §8.

## Context

[ADR-0006](0006-laws-as-part-of-the-program.md) makes laws part of the program and admits that a law can be wrong. Three findings say where laws written by a model go wrong, and what a tool can do about it.

- **Models print values where they should assert them, and derive expected values unreliably.** In 86,156 test patches from pull requests written by agents, 80.2% carry weak or no explicit oracle (annex F §2.1). A 2026 model predicts the output of tiny Python functions at 99%, and perturbed inputs cut that by 20% to 24% (annex F §2.2). In a language absent from training it should be worse, and each wrong value costs a round trip.
- **A tool can write the value.** Expect tests in OCaml, snapshots in Rust and JavaScript, golden files in Go and the compiler tests of Rust all let the tool write what the code produced and let a person accept it (annex F §1.1). Measured on 51 JavaScript projects, snapshot tests and other tests killed mutants at rates that do not differ significantly; 9.5% of mutants were killed only by snapshot tests and 9.9% only by the others (annex F §1.3).
- **A value taken from the code records what the code does, bugs included.** Two test generators that keep only passing tests rejected hundreds of tests that would have exposed a bug (annex F §1.4). In a survey of developers who use snapshot tests, 16.7% name missing a problem and updating by accident (annex F §1.3).
- **Mutants tell whether tests notice a change.** At Google, of 66,798 mutants shown during review with feedback, 82% were marked as worth fixing, after rules that suppress uninteresting code took the useful share from 15% to 80% (annex F §3.2). A property test finds about 50 times as many mutants as an average unit test, most within the first 20 inputs (annex F §3.3, §3.4). Equivalent mutants cannot be detected in general, and each one asks for impossible work (annex F §3.1).
- **Examples help a reader that has not seen an interface.** Example code was the most useful part of retrieved documentation for less common libraries, and one to five examples on a tool definition took an internal accuracy measure from 72% to 90% (annex F §5.3).

TRAMA has what makes the mechanisms cheap: a deterministic executor, no build per mutant, a step budget that ends a mutant that loops, and hashes that key every result.

## Decision

1. **In a law without parameters, `expr == ?` with a pure `expr` is completed by the tool.** It evaluates `expr` and writes the value where the hole was. The canonical text carries a derived mark on a filled value, as it carries the derived effect row, so the fact survives a rebuild of the graph from text.
2. **The answer shows the value that was written**, and a value above a size limit is refused: such a case needs a property or a smaller example.
3. **Stated and filled are counted apart** everywhere: `laws 4/4, 1 filled`.
4. **A filled law that stops holding shows both values and a fix handle that accepts the new one.** That handle is never applied automatically.
5. **`trama_view` shows one example under the signature**: the shortest law without parameters that calls the definition with non-empty literals, under a token limit, or nothing. `trama_find` shows none. The evaluation runs with the line on and off.
6. **A law that no mutant breaks gets a warning (T5004).** The tool applies a small fixed set of mutations to the definitions a law calls directly, at most one per line, drops mutants whose elaborated hash equals the original, and runs the law. If every mutant passes, the law would hold whatever the definition did, within that set.
7. **Surviving mutants are listed on request only**, in `trama_view` with detail `laws`: at most three, no score, and kills by filled examples counted apart. The warning of decision 6 is a note printed before the closing line, which counts it (ADR-0007).
8. **All of this is stage 2.** Stage 1 has no laws.

Measured cost of the forms: an example law with its value written out takes 37 tokens on the sample and 15 with the hole (annex D, proposals table).

## Spec changes if accepted

- TRAMA-01 §10: a hole on one side of `==` in a law without parameters; the derived mark. TRAMA-02 §6: filled laws, the size limit, the mutation set, T5004.
- TRAMA-03 §3.2: the example line of `sig`; strength under `laws`. §3.3: the `filled` line, the two counts, the accept handle. §4.2: T5004 and the code for a value that is too large.
- ADR-0003: the filled value and its mark join the parts the formatter writes. ADR-0006: decision on what a filled law proves.
- `docs/eval`: wrong expected values per task with and without filling; the example line on and off; cost per solved task with T5004 on and off.

## Alternatives rejected

- **Writing a filled value with no mark.** Nobody could tell later which values were stated by an author and which were observed (annex F §8.8).
- **A mutation score.** Scores are inflated by duplicate mutants, depressed by equivalent ones, and unreliable when the code itself may be wrong (annex F §3.1, §2.4).
- **Listing survivors after every save.** A list after `all laws pass` invites the polishing loop that line exists to stop (annex A §3.3), and encouraging test-writing moved cost and not success in the one study that varied it (annex F §2.1).
- **Coverage guidance or targeted generation.** At a hundred inputs and budgets of milliseconds they do not pay; constructing valid inputs does (annex F §4).
- **Examples in every search result.** Answer length dominates cost (annex A §1.5).

## Consequences and risks

- **A filled value is evidence about a change and no evidence about correctness.** It is the previous behaviour; [ADR-0012](0012-rewrites-and-behaviour-reports.md) reports the same thing for every pure definition without a law being written.
- **Accepting a new value is cheaper than understanding it.** That is the failure every snapshot tool reports.
- **T5004 can be wrong**: every mutant in the fixed set may be equivalent for that law. It is a warning.
- **`all laws pass` certifies the laws.** Among patches that pass a benchmark's tests, maintainers would merge about half (annex F §2.3).
- **No study was found** of expect tests used by an agent, or of mutation feedback measured against cost per solved task.

## Prior work, and what is added here

- Expect tests and snapshots: ppx_expect at Jane Street, insta, Jest, Go's golden files, rustc's UI tests (annex F §1.1).
- Mutation analysis in review and of properties: Google's deployment (Petrović et al., 2021), FitSpec (Braquehais and Runciman, 2016), Meta's mutation-guided test generation (Foster et al., 2025) (annex F §3).
- Examples that are executed so that they stay true: rustdoc (annex F §5.3).
- Added: the stated and observed parts of a suite kept apart in the text and in every count, and a warning for the law that nothing breaks as the one report shown unasked.
