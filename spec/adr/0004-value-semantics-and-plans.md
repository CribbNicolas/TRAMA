# ADR-0004 — Value semantics, and plans that cannot change a result

Date: 2026-12-13 · Status: working assumption · Decider: the creator · Based on: annex [C](../../docs/research/annexes/C-Performance-without-low-level-authoring.md) §1, §2, §4 and §8; annex [A](../../docs/research/annexes/A-Languages-for-agents.md) §1.5.

**Changed in part.** [ADR-0019](0019-in-place-update-and-static-ownership.md), a working assumption, replaces the counted references of decision 1 by ownership decided at translation and adds a receiver that is updated in place, after measurements in round 4 of review. Plans are stage 4 of [TRAMA-00](../TRAMA-00-Principles-and-Scope.md).

## Context

TRAMA has to produce fast programs, and the first idea was to have the model write at a low level. Two facts argue against it.

- **Models are slower the lower the level they write at.** In Zero's own runs the same models took 1.5 times longer per accepted edit in assembly than in C and 3.2 times longer in hex, at equal correctness (annex A §1.5; exploratory, harness unpublished).
- **Speed comes from decisions that are not logic**: data layout, vectorisation, parallelism, allocation. When they are mixed into the code, every optimisation is a rewrite that can change behaviour.

Halide, Exo and Futhark separate what is computed from how. Each gets a result-preserving schedule by restricting what a program can observe (annex C §2.4). Koka and Lean 4 show that code written as immutable can update in place under reference counting, with no collector and no lifetime annotations (annex C §1).

## Decision

1. **The surface has value semantics.** No pointers, no references, no identity, no `null`, no lifetime annotations and no collector. Underneath: counted references with drop-guided reuse. The surface has no mutable cells, so cycles cannot exist.
2. **A `plan` is a separate definition that says how a function runs.** It cannot change what the function returns. **Plans are stage 4**: the word is reserved, and the parser, the store and the reference of stages 1 and 2 carry nothing of them, because nothing can test a directive before a back end applies it.
3. **The guarantee is stated by class** (TRAMA-02 §7.1), and exactly: if the unplanned run returns a value, the planned one returns it; if it panics, the planned one panics. Representation holds by construction. Reordering is legal only where the combining operation is associative as the language defines it, panics included: that covers order-free reductions and integer sums checked once at the end, and does not cover a loop that checks an overflow at every step. Everything else is *tested*. Substituting an algorithm is not something a plan can express.
4. **The language defines every observable the guarantee needs**: insertion-ordered maps, no access to addresses or capacities, ordered float reductions, order-free integer reductions, and "the lowest index wins" for failures, panics and matches (TRAMA-02 §4.4).
5. **Legality is checked first.** A directive that cannot be applied is an error and is never ignored in silence. Comparing against the unplanned version is a second line of defence against toolchain bugs.
6. **`approx(tol)` is the only relaxation.** It is explicit, its tolerance is relative to the sum of the absolute values of the terms, and a plan that uses it is *tested*, never accepted by construction.
7. **`inplace` asserts that an update never copies.** Reuse that fails is a silent copy with a correct result; the assertion and copy counters in `trama_bench` make it visible.
8. **Directives stay coarse.** Fine choices belong to a bounded, cached search in `trama_bench`.
9. **A plan is never needed.** An implementation may ignore every plan and still be correct.

## Alternatives rejected

- **Explicit allocation and borrow checking** (Zig, Rust, Zero 0.x). The most control, and it hands the model the long-range bookkeeping it is slowest at.
- **A tracing collector.** Simple for the author; pauses and a larger run time.
- **Hints inside the code** (attributes, pragmas). They mix how into what and carry no guarantee.
- **A full scheduling language.** One Exo kernel of 11 statements carries 162 directives (annex C §2.2).

## Consequences and risks

- **Over-promising.** "Never changes the result" without the classes is falsified by the first user-defined reducer or float pipeline. The tool reports which level applied.
- **Reuse cliffs**: quadratic code with correct results, until `inplace` or a counter shows it.
- **An unmeasured determinism tax.** No source was found for the run-time cost of ordered maps and ordered float reductions (annex C, not verified).
- **Threads.** Atomic counts everywhere cost between 5% and 59% in the Perceus report; workers of `par` should receive borrowed read-only views.
- **Failure paths are not free**: failures compile to explicit result values.
- **Directive creep** toward a scheduling language. The table in TRAMA-02 §7.2 is the budget.
- **None of this exists until stage 4.** The first executor stores plans and applies none.
