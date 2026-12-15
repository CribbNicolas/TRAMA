# ADR-0018 — One notation, translated, and measured against the languages it replaces

Date: 2026-12-14 · Status: accepted · Decider: the creator · Based on: the three pillars of [TRAMA-00](../TRAMA-00-Principles-and-Scope.md); [docs/eval](../../docs/eval/README.md); annex [D](../../docs/research/annexes/D-NERD-and-token-measurements.md) §5; annex [C](../../docs/research/annexes/C-Performance-without-low-level-authoring.md); annex [I](../../docs/research/annexes/I-What-models-improve-at-and-what-they-do-not.md) §3.

## Context

- **The pillars count the model's time and tokens, and the standard of the code that results.** Time spent translating or compiling is explicitly not counted. That gives the design its shape: whatever a compiler can decide should cost the model nothing.
- **Where the room is.** On the two larger samples measured, TRAMA's short form is level with untyped Python, 32% to 40% shorter than typed TypeScript and 23% to 49% shorter than Rust (annex D §5; two tasks, three tokenizers, none of them a current one; measured on the starting syntax, which left out the return type. With the syntax decided later, TRAMA is 5% and 6% longer than Python on the same two tasks, and still 28% to 34% shorter than TypeScript and 19% to 43% shorter than Rust). Against the language models know best there is nothing to gain in size. Against the languages a model has to write to get speed or static guarantees there is.
- **Where the model's time goes.** Most of a trajectory is not the final file (annex A §3.3). What a language can remove is turns and failed attempts.
- **The premise that the fast language is expensive for models is weaker than first written.** On small tasks, current proprietary models solve 96% to 98% in Rust for 1.16 to 1.36 times the output tokens of Python, the same premium as Java (annex A §3.3): ownership costs them nothing that this study can see. The room, if there is any, is on larger programs and in programs that run and are wrong.
- **An executor of TRAMA's own is the largest thing in the plan and measures none of the pillars.** A plan that begins with an evaluator has more than a dozen things to build before its first comparison.

## Decision

1. **TRAMA is one notation with one semantics.** There is no second surface and no dialect of another language. It is specified without reference to any language it is translated to: a target is an output that the developer chooses, and Rust is the first.
2. **The first implementation is a translator.** A parser, name resolution, a type and effect checker, and the emission of source in one existing language whose compiler produces fast code. No evaluator, virtual machine or back end of TRAMA's own is built until a measurement asks for one.
3. **The target is chosen by fit**, and the choice is the creator's ([ADR-0008](0008-implementation-and-back-end.md)): how closely its meanings match TRAMA's (checked integers, values without aliasing, sum types, failures in types), how fast its output is, how far its toolchain reaches. A spike that translates the canonical examples to each candidate decides, not familiarity.
4. **Translation is where the thinking the model does not do is done**: which copies are real, what is updated in place, how a failure travels, where an overflow check can be dropped. The model never reads or edits translated code, and an error of the target's compiler is a bug of the translator, never a message to the model.
5. **The baselines are real languages with their real compilers.** The comparison is with a model writing Python, the language it knows best, and writing a fast compiled language, chosen by a pilot and independently of the target. Every arm works through the same scaffold, and each baseline also runs with a short guide of advice of the same size as TRAMA's reference: if a page of advice gives the same gain, the gain is not the language's. The project builds no subset and no dialect.
6. **What would justify the language is written down before anything is measured.**
   - Against the target language: significantly fewer tokens and less model time at no lower success, with output whose speed is within a stated factor of what the model writes directly.
   - Against Python: no more tokens or model time, output that is much faster, and fewer programs that run and are wrong.
   - If neither holds, the notation stops and its foundations are reviewed.
7. **The hash of a definition is over its elaborated tree** (TRAMA-02 §1). A "core" exists inside the implementation and is not a second language to specify.

## Spec changes if accepted

- TRAMA-00: the stages start with a test of the three pillars on definitions; scripts over tools follow, and need a host.
- docs/eval: arms, measures and rule follow decisions 5 and 6.
- [ADR-0008](0008-implementation-and-back-end.md): the first question becomes the target of translation.
- [ADR-0016](0016-other-languages-and-a-public-corpus.md): one target at a time keeps its promise of identical results; a second target needs the conformance corpus first.
- TRAMA-02 §4.5: steps are defined on the language and counted by translated code only where a budget is asked for.

## Alternatives rejected

- **A typed core with two surfaces, a checked subset of Python first.** A slice of it was built in review and works: paired programs in the two surfaces reached one hash. But on a shared core the subset is a dialect. `-7 // 2`, an update through a second name, a sum past 2^63 and the order of arguments of `map` are accepted, run, and differ from Python, which is the silent difference [ADR-0002](0002-familiar-single-pass-syntax.md) exists to avoid. It also doubles the front ends and needs a normal form that no document states.
- **An evaluator first, native code later.** It delays the third pillar to the last stage and makes the first comparison one about scripts, where the notation moves about a hundredth of the cost.
- **Translating to Python.** It measures two pillars and gives up the third.
- **A Python subset as the product.** It is the right thing to build for someone who wants a guarded way to run scripts. It is not a language, and it cannot change what a wrong program does.

## Consequences and risks

- **Value semantics have to become fast code in a language that has aliasing or ownership.** Removing copies that are not needed is the hard part of the translator and decides the third pillar (annex C).
- **Identical results across machines** depend on the target: integer behaviour can be made exact, floating point needs care, and a second target multiplies the problem (annex H §6.3).
- **A failure at run time has to be reported in TRAMA's terms**: positions, names and values of the source, never of the translation.
- **The target's compiler has a cost in wall-clock time.** It is not counted by the first pillar and is reported, because a person waits for it.
- **Laws, effects and budgets need a run-time library in the target**, which is code to write and to trust.
- **The first comparison no longer isolates the notation from its tools.** It answers the question the pillars ask, whether writing TRAMA beats writing a language, and not why. The census and the per-construct error counts are what explain a result.

## The nearest existing languages

Read by a reviewer at each language's documentation and release notes (sources and the full table in `docs/review/_records/round-5/J2.md`; not re-read here).

| | Values | In-place parameter | Overflow stops | Exhaustive sums | Failure in the type | Effects inferred and in the signature | No ambient input and output | Status |
|---|---|---|---|---|---|---|---|---|
| Swift 6.2 | yes, outside classes | `inout` | yes | yes | typed `throws`, optional | no | no | mature; native and WebAssembly |
| Roc 0.1 | yes | no | yes | yes | yes | pure or not, two arrows | yes, through a platform | not yet 1.0 |
| Koka 3.2 | yes | no | other integers | not established | untyped | yes, rows | no | research |
| Mojo 1.2 | yes, explicit copies | `mut` | no, wraps | no | `raises` | no | no | 1.x |
| Flix | not read | not read | not read | not read | not read | yes, named effects | not read | JVM |

- **In none of nine languages read**: properties whose inputs are generated from the types of the parameters, and saved text in which a formatter writes what was inferred. Values updated in place together with inferred effects: in none.
- **What stage 1 tests, Swift already has**, in a spelling models know. On six small programs a reviewer counted TRAMA at 0.65 of Swift in tokens, and at 0.90 once the pipeline over records and the property test were left out: the difference was the library and `law`, not the notation.
- The creator has decided that no language is the model for the syntax: Swift's spellings are candidates for each construct like those of any other language, chosen by measurement (TRAMA-00, rule 4), and a fallback in which the model writes another language is rejected.
- Agents have built systems of 1,000 to 10,000 lines in a language as new as MoonBit, the best model completing 19 of 22 (reported by the same reviewer from arXiv 2602.09447). Being new is a cost, and not a wall.

## Prior work, and what is added here

- Languages that are translated to another language's source and reuse its compiler are common, and annex C covers the techniques that make value semantics cheap after translation.
- Added: translation chosen because of who the author is. The split between what the author writes and what the compiler decides is drawn where a model's time and mistakes are, and it is tested against the model writing the target directly.
