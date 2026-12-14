# Round 4 — Devil's advocate

## 1. Verdict

The project's own best source says frontier models already write Rust at 96–98% success for about 1.2–1.4 times Python's output tokens, with ownership costing no more than Java's verbosity; the semantics TRAMA wants already ship in Roc, Koka and Swift; and what is specific to TRAMA is either deferred past stage 1 or obtainable as lints and libraries over Rust. A real core remains (an ownership-free, effect-inferred surface lowered to safe Rust), but stage 1 as written tests it on tasks where the baseline is at ceiling, without the control that would attribute a win to the notation. Two tests that need no translator should run first and may cancel it.

`Ready to implement stage 1: no` (stage 0.5, extended as in F1, F2 and I1: yes)

## 2. Scores

- Soundness of the core design: **5** — coherent for pure pipelines; no in-place parameter, no bit or wrapping arithmetic, copy elimination undesigned.
- Fit to the goal: **3** — its own evidence predicts no token win over Rust on the tasks stage 1 uses.
- Quality of the evidence: **6** — tagged and honest, but the one premise that carries ADR-0018 is contradicted by the study it cites.
- Feasibility for one person directing agents: **4** — "weeks" covers a type-and-effect checker, a translator that removes copies, a run-time library and a three-arm, three-vendor evaluation.
- Clarity and internal consistency: **5** — three documents still promise a control arm that ADR-0018 deletes.
- Novelty that matters: **4** — the new parts (pins, plans, laws by hash) are parked or late; stage 1 tests the part that exists elsewhere.

## 3. Findings

**F1 — blocker — ADR-0018 Context, docs/eval "decision rule". The premise is contradicted and the threshold is near-unreachable on the chosen family.**
Wu, Anderson, Guha (arXiv 2607.22807, PDF read): output tokens relative to Python are 1.16 (Rust) and 1.18 (Java) for Sonnet 4.6, 1.36 and 1.30 for GPT-5.5; solve rates in Rust 96% and 98%; Sonnet's median turns to a first pass in Rust: 1; median input per Rust trajectory 5,927 (GPT-5.5) and 11,214 (Sonnet); the final Rust file is about 303 tokens of a 4,300-token median output (pooled over the three open models). So (a) ownership adds nothing measurable beyond "not Python", against ADR-0018's third context bullet; (b) spelling is a few percent of a trajectory, so the "23% to 49% shorter" figure buys almost nothing; (c) the stage-1 tool carries a 2,586-token reference in every request (TRAMA-03 §2): two TRAMA turns cost about GPT-5.5's whole Rust trajectory, while the rule demands an upper bound under 0.8.
*Change*: write the predicted token budget per arm into docs/eval before any build, saying how the reference and cached input are counted; make the deciding family programs where the Rust arm is not at ceiling (several hundred lines, shared state, several failure types). Rust-SWE-bench (arXiv 2602.22764, abstract) is where Rust has room: 21–29% with Claude 3.7, type and trait semantics named.
*Alternative rejected*: keep small definition tasks because checks are cheap. *Would change my mind*: census first attempts in TRAMA costing at least 20% fewer reasoning-plus-output tokens than Rust. Confidence: high on the arithmetic, medium on generality.

**F2 — blocker — README line 54, ADR-0002 "Alternatives", ADR-0016 decision 9, second round §6, against ADR-0018 decision 5 and docs/eval "Arms". The control was deleted and the texts disagree.**
TRAMA gets one purpose-built check-and-run tool with compact answers; baselines get "usual file and shell tools". Zero's data (annex A §1.5) shows reply length and lookups move model time more than language level. A win is unattributable.
*Change*: add an arm **plain Rust**: stock rustc, the same single tool and answer format, a 300-token style guide (pass by value, clone freely, `?`, no lifetimes, derive only), `overflow-checks = true`, `IndexMap`, clippy `disallowed_methods`/`disallowed_types` for ambient I/O. Nothing is compiled by the project, so ADR-0018's objection to dialects does not apply. TRAMA must beat this arm. *Alternative rejected*: a checked Python subset (silent divergences, as ADR-0018 says). *Would change my mind*: plain Rust costing 1.3 times unrestricted Rust. Confidence: high.

**F3 — major — ADR-0008 Question 1, annex A §2. "It already exists" is unanswered.**
The candidate table lists Rust, Swift, C, Zig, Go; it omits the nearest neighbours although "the model never reads the translation". Roc 0.1.0 (30 Nov 2026; secondary summary, https://zeli.app/story/50698834): purity inference, all I/O from a platform (TRAMA-00's core/host table), native and WebAssembly, community benchmarks within 2.6–8.9% of libdeflate and 91–96% of redis-rs, after eight years. Koka: inferred effect rows plus Perceus (annex C §1.1). Swift: value types, trapping overflow, typed `throws`, `inout`. MoonBit: SWE-AGI (arXiv 2602.09447) has gpt-5.3-codex at 19/22 and claude-opus-4.6 at 15/22 on tasks of 1,000–10,000 lines. Codon compiles a typed Python subset natively (https://docs.exaloop.io/start/faq/).
*Change*: add Roc, Swift and MoonBit as census arms on the same 60 prompts; add Koka and Roc to the spike, since their compilers already solve reuse. If a model with a 2,500-token reference writes Roc as validly as TRAMA, adopt or target it. *Alternative rejected*: leaving them as related work. *Would change my mind*: TRAMA clearly ahead of all three on first-attempt validity and tokens. Confidence: medium.

**F4 — major — TRAMA-02 §8, §3 (T2008); ADR-0004 decision 1. Value semantics without an in-place parameter hands bookkeeping back to the model.**
No `inout` exists anywhere in `spec/`. Programs I wrote parse and show it: memoised recursion must thread its table (`fn fib(n: Nat, memo: Map[Nat, Nat]) -> (Nat, Map[Nat, Nat])`); a traversal helper returns every array it touches. Rust writes `&mut`, Swift `inout`, Python mutates. And `Some(xs) => { out[w] = push(xs, i) }` holds the list twice, so each push copies: quadratic, correct, silent, with the only detectors (`inplace`, copy counters) in stage 4 while stage 1 measures speed.
*Change*: add a second-class in-place parameter (mutable value semantics, annex C §1.5), and a copied-bytes line in the stage-1 run answer. *Alternative rejected*: uniqueness analysis alone. *Would change my mind*: under 5% of census tasks reaching for it. Confidence: high.

**F5 — major — TRAMA-02 §3, TRAMA-01 §12.6, docs/eval "Task families". Performance tasks are partly inexpressible.**
No bit operators, no wrapping arithmetic, fixed sizes reserved until stage 3: `h = (h ^ to_u64(b)) * p` fails in the parser at `^`. Hashes, bitsets and generators are staples of public performance sets.
*Change*: fix the exclusion rule before choosing tasks and publish the excluded share; add `xor`, `shl`, `wrapping_mul` as prelude functions. Confidence: high.

**F6 — major — TRAMA-00 "Stages". What stage 1 tests is the non-novel part.**
Pins, provenance and approvals are parked; plans are stage 4; laws by hash are stage 2. A fail kills them untested; a pass does not validate them. Each has a layer over Rust: proptest with cargo-mutants, rustfmt, vendored offline builds, clippy deny-lists, a component's import list as a module-level row. Only per-function inferred rows and derived signatures are not available.
*Change*: TRAMA-00 names the hypothesis each stage tests; stage 2's baseline is Rust with that layer. Confidence: medium.

**F7 — major — TRAMA-00 "weeks and not months".**
Bidirectional inference with row variables, copy elimination, a run-time library, run-time errors mapped to TRAMA positions, adapters for 100+ tasks in three arms. Zero changed authoring model four times in seven months (annex A §1.1).
*Change*: stage 1a is F1, F2 and I1 with no translator; translator v0 uses `Arc::make_mut` copy-on-write. Confidence: medium.

**F8 — minor — docs/eval "What a result decides", row 5.** Slow translated code excuses the notation, against ADR-0018 decision 6. Allow one translator fix round, then it counts.

**F9 — minor — annex D §5.** Two samples written by the project carry "where the room is" in three documents. Demote.

**F10 — minor — consistency.** Plans are "stage 4" (README, TRAMA-00 table, TRAMA-02 §1) and "stage 3" (ADR-0004, TRAMA-02 §7, TRAMA-00 "What it is"); second round §9 has two items 4; README says annexes A to H; the eval example has `total (decimal)` against `Money = Int`.

## 4. Improvements the project has not considered

1. **A lower-bound kill test inside the census.** Record reasoning plus output tokens of first attempts in TRAMA, Rust, Swift, Roc and Python; translate 20 parsed TRAMA answers to Rust by hand to run hidden checks. Repairs only add cost, so if TRAMA is not 20% under Rust here, stop. Prior work: Wu et al.; the Cangjie study.
2. **TRAMA as the contract layer over Rust.** The model writes Rust; the tool derives each function's effect row and failure types from the call graph, prints the elaborated signature, runs laws by hash and reports behaviour changes. Nearest: Ronacher's formatter-propagated markers (annex A §3.1); effect audits of crates.
3. **Plans without directives.** For the flagship `shop.top`, columnar query engines already choose layout, SIMD and parallelism with the model writing familiar code. Make that the stage-4 baseline and let the bench search choose.
4. **An ablation of derivation.** Run TRAMA with canonical text required as input. If derived types, rows and `try` save nothing, the last claim unique to the notation is gone.

## 5. What to cut or postpone

Until I1 and F2 have run: the store and three hashes, the four-tool surface, TRAMA-04, ADR-0009 to ADR-0017, plans, `trama merge`, accepted spellings. If the core survives, the project is only: surface, checker with inferred rows, lowering to Rust, laws. If the tests fail, replace the notation with plain Rust plus the contract layer of improvement 2.

## 6. Choices you questioned

1. **A new surface (ADR-0002, ADR-0018)**: argued by fit, never measured. Starting today: Rust's spelling wherever meanings coincide, the plain-Rust arm as control, a new notation only if I1 passes. Alternative rejected: TRAMA as is.
2. **Target candidates (ADR-0008)**: habit; five mainstream names though familiarity is declared irrelevant. I would pick Rust with copy-on-write after a spike that includes Koka and Swift. Rejected: Koka (best fit, small team); Swift (fastest programs 1.07 to 23 times slower than Rust's, median about 2.7, several Rust entries using unsafe or SIMD: https://benchmarksgame-team.pages.debian.net/benchmarksgame/fastest/swift-rust.html).
3. **No references at all (ADR-0004)**: fit for plans, habit for authoring. I would choose mutable value semantics with in-place parameters. The census decides.

## 7. Not checked

AILANG's leaderboard (page did not render); Roc's own post; Mojo 1.0 (search titles only); Koka's status; Lobster's benchmarks; MoonBit's error types; Rust-SWE-bench beyond its abstract; whether clippy lists hold as an effect floor; any one-method trend of Rust ability across model generations (SWE-bench Multilingual gives one model: Rust 58%, highest of seven languages; Anthropic's compiler report gives about 100,000 lines of Rust for under $20,000). TRAMA-03, TRAMA-04 and ADR-0009 to ADR-0017 were read in summary only.
