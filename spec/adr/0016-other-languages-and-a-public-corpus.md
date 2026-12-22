# ADR-0016 — A public corpus, one artifact for other languages, and code imported by checked translation

Date: 2026-12-14 · Status: proposed · Decider: the creator · Based on: annex [H](../../docs/research/annexes/H-Static-cost-targets-and-bootstrapping.md) §3, §4, §5 and §6.3 to §6.6; annex [C](../../docs/research/annexes/C-Performance-without-low-level-authoring.md) §5.1 and §7; annex [A](../../docs/research/annexes/A-Languages-for-agents.md) §3.4.

**Overtaken in part.** [ADR-0018](0018-one-notation-translated.md), accepted later, translates the language to source code of a target. Decision 6, and the reference executor of decision 5, no longer describe the project; the corpus of decisions 1 to 3 stands as proposed.

## Context

The brief asks for a language that frontier models from any vendor can use, and that fits into projects written in other languages. Three facts bound what a design can promise.

- **A notation becomes common through executable examples and independent implementations.** WebAssembly and ECMAScript require two implementations that pass a public suite before a feature counts; CommonMark is 652 examples inside its specification, run as tests (annex H §5). What a second implementation is held to is the examples and not the prose.
- **Presence in training data cannot be commanded.** Models do worse in languages with little public code (annex H §4.1). What works today is context: on a language first released in 2024, a syntax reference of about 2,100 tokens took one frontier model from 4.8% to 50.4%, and retrieval over documentation or code did worse than the reference (annex H §4.3). Validated synthetic data helps smaller models, and the validation is what makes it useful: fine-tuning on translations that were not filtered by tests left one language below its starting point (annex H §4.2).
- **Every compiler with several source targets documents drift between them**, numbers first (annex H §3.1). TRAMA promises the same result bit for bit on every executor (TRAMA-02 §4.4). The team that shipped verified code as Java at AWS did not use the stock back end: it defined a restricted subset, wrote its own compiler of about 30 passes, and relied on differential and shadow testing (annex H §3.2).

## Decision

1. **A conformance corpus comes first.** Every example in the specification gets its inputs, its expected value or diagnostic code, and its expected signature. A runner contract over the command line's JSON lets any implementation be scored. Because results are deterministic, the same corpus checks every executor, every plan and every artifact.
2. **Two executed sets are kept apart**: conformance cases, which define the language and are mostly edge cases, and idiomatic examples, which the reference quotes.
3. **The corpus is published under terms that allow any use, training included.** The exact licence is the creator's decision.
4. **Other languages are reached through one artifact and a derived interface.** A namespace yields a WebAssembly component and a C header. The interface is derived from the canonical text: values without identity cross the boundary as they are, `fail T` becomes a result type, exported functions are monomorphic, and the effect row becomes the list of imports, so the sandbox enforces what the type states. Bindings for TypeScript, Python and C# come from the generators that already exist for components.
5. **An artifact is accepted only when it agrees with the reference executor** on the inputs of the laws and of the corpus.
6. **No source code is emitted for other languages** unless the evaluation finds a host that cannot load a component.
7. **Code enters from other languages by checked translation.** A model translates a pure function; the original runs in a sandbox as the oracle; the translation is kept when both agree on generated inputs. What is saved: the definition, the input and output vectors as a law, the domain on which agreement was tested, and the provenance (source, licence, model). The result is called `tested`. A failed translation is generated again; counterexamples sent back to the model helped little in the study that tried it (annex H §4.4).
8. **The first use of translation is the standard library and the evaluation set**: a few hundred pure functions from permissively licensed libraries.
9. **The claim about universality that the project makes is the one it can test**: with the served reference and the same scaffold, models from at least two of three vendors meet the decision rule of [docs/eval](../../docs/eval/README.md) against real languages they already know.

## Spec changes if accepted

- `spec/examples` and every `trama` block in the specification gain expected results; `tools/check_examples.py` grows into the runner once an executor exists.
- TRAMA-00: the stages name the corpus before the first executor. TRAMA-02 §10: export moves from "outside v0.1" to a stage.
- ADR-0008 question 1: the order of executors gains the component as the form in which native code is delivered.
- `docs/eval`: the three-vendor comparison against the baselines, and the import pipeline as the source of tasks.

## Alternatives rejected

- **Emitters for TypeScript, C#, Python and C.** Each needs a runtime that re-implements checked 64-bit integers, ordered maps and ordered float reductions, and each multiplies the conformance work (annex H §6.3).
- **A foreign function interface per host.** The component boundary already passes the values TRAMA has.
- **Translation without a check.** It is the ablation that failed (annex H §4.2).
- **Proving a translation equivalent.** Bounded checking and fuzzing are what the literature reaches on real code (annex H §4.4).
- **Waiting for models to be trained on TRAMA.** The base case to plan for is permanent use in context.

## Consequences and risks

- **Components are before 1.0.** Guest toolchains trail the runtime, and browsers are not committed (annex H §3.4).
- **Agreement on generated inputs is evidence.** Source semantics differ (unbounded integers, exceptions, mutated arguments, set order), so the tested domain has to be recorded with each import.
- **Translated code keeps the idiom of its source.** A library of index loops would teach models code that plans cannot use; idiom needs review.
- **Universality is an outcome of adoption and governance.** One author and no implementation is an order of work; a second implementation and a body that no vendor controls are what the precedents needed (annex H §6.6).
- **A permissive licence on the corpus is a one-way door.**

## Prior work, and what is added here

- Executable examples as the definition of a notation: WebAssembly, ECMAScript, CommonMark (annex H §5).
- Validated translation as a source of code and of training data: MultiPL-T and the work before it (annex H §4.2); translation checked by tests, fuzzing or bounded verification (annex H §4.4).
- One implementation with generated bindings: jsii, UniFFI, the component model (annex H §3.3, §3.4).
- Added: the effect row as the import list of a component, and a law as the stored record of a checked translation.
