# ADR-0008 — Implementation language and back end

Date: 2026-12-13 · Status: **open**: it needs the creator's decision · Decider: the creator · Based on: annex [C](../../docs/research/annexes/C-Performance-without-low-level-authoring.md) §3, §7 and §8.5; annex [B](../../docs/research/annexes/B-Code-Mode-MCP-and-sandboxed-execution.md) §5 and §7; annex [A](../../docs/research/annexes/A-Languages-for-agents.md) §1.5 and §6.1; annex [G](../../docs/research/annexes/G-Edits-context-and-code-actions.md) §7; annex [H](../../docs/research/annexes/H-Static-cost-targets-and-bootstrapping.md) §3.

## Context

Stage 1 needs a parser, a formatter, type and effect inference, an executor and an MCP server. Nothing in stage 0 depends on how they are built, so this ADR records the options and a recommendation and decides nothing.

What the research says:

- **The first gain to show is the absence of a build step.** The only setup in which Zero's hex beat C was the one where C paid for compiling and linking; the models' own time was equal (annex A §1.5).
- **A reference interpreter as oracle, with faster back ends checked against it**, is a recurring shape: AILANG, midad (annex A §6.1).
- **Wall-clock time is a poor signal for a model.** Reference patches stayed valid across machines in only 11 of 140 tasks of one benchmark; deterministic counters do not flip (annex C §6.2 and §6.3).
- **Equality saturation does not pay in the compile path.** The author of Cranelift's mid-end reports about 2% better code for 7–8% more compile time (annex C §3).

## Question 1: which executors, in which order

Recommended (annex C §8.5):

1. **A reference executor**, a register machine with a deterministic step budget. No compile latency; it is the oracle for everything after it and the source of the counters `trama_bench` reports.
2. **Emitting C** for release and measurement builds. It is the cheapest way to code of LLVM or GCC quality and to their remarks about missed optimisations. Value semantics lets the emitter mark buffers as non-aliasing.
3. **WebAssembly as a sandbox artifact**, through the same C path. Its 128-bit vectors cap what `simd` can do there.

Not recommended on the evidence found: Cranelift (12–14% behind LLVM in the two data points of annex C §7, for a modest gain in compile time) and a native back end of our own. The figures in annex C §7 were read by an automated reader and have to be checked at their sources before this ADR is accepted.

## Question 2: implementation language

Nothing is built yet and no code is carried over from another project, so the options are compared on what TRAMA needs. The criteria, in the order that seems to matter:

1. **Exact control of the semantics the specification promises**: checked 64-bit integers, ordered maps, float reductions in a fixed order, a deterministic step count (TRAMA-02 §4.4).
2. **Where the executor has to run**: as a local process next to a coding agent, and inside a host that runs scripts for many users, which today means a WebAssembly module or a JavaScript runtime (annex B §5.1). [ADR-0016](0016-other-languages-and-a-public-corpus.md) delivers native code as a WebAssembly component.
3. **Who writes it**: coding agents directed by one person. Fast builds and a compiler that rejects mistakes early both lower the cost of an iteration.
4. **Libraries** for the MCP server, for WebAssembly and for emitting C.
5. **One artifact that is easy to install** where agents run.

| Option | For | Against |
|---|---|---|
| **A. Rust** | Exact numerics and layout; one static binary and a WebAssembly build from the same source; the component model's runtime and binding tools are furthest along for it (annex H §3.4); a large set of compiler libraries | The slowest builds of the four; the strictest compiler, which costs turns as well as saving them |
| **B. TypeScript** | The runtime of today's Code Modes (annex B §1); the fastest iteration; installs with one command wherever an agent runs | 64-bit integers need a big-integer type or hand-written arithmetic; the weakest base for a deterministic budget and for a native back end |
| **C. C# with ahead-of-time compilation** | Good numerics; a managed runtime; one native binary | A smaller set of compiler and WebAssembly libraries; a WebAssembly build is not its main path |
| **D. Go** | Fast builds, simple code, static binaries | No sum types or pattern matching for a compiler's own data; a heavy WebAssembly build |

Apart from the references given, the table is reasoning from general knowledge of the four ecosystems and has to be checked before a choice is made; official MCP libraries exist for all four, and which of them implements revision 2026-07-28 was not checked.

No recommendation is made here. Two shapes look viable and they differ in what they optimise: one implementation in Rust for every stage, or a reference implementation in TypeScript for stages 1 and 2 followed by a second implementation for the native stages, with the conformance corpus holding the two together (ADR-0016). The second gives the two independent implementations that a common notation ends up needing (annex H §5) and pays for them with a rewrite.

## Question 3: how a script pauses

v0.1 does not need to pause: approval happens before the first instruction ([ADR-0005](0005-inferred-effects-and-pinned-tools.md)). Two later needs do: approving one call with its real arguments, and scripts that outlive a request. Two families work (annex B §5.3 and §7.5):

- **Journal and replay**, as Cloudflare, Temporal and Restate do. Cloudflare and Temporal make the programmer keep the clock and randomness out of replayed code. In TRAMA those are effects the host can record, so replay is sound by construction.
- **Serialisable frames**: the executor saves its registers and its position at a call and resumes from there. Nothing is recomputed, and saved frames need a migration story when code changes.

Either way the pause surfaces through the Tasks extension and not as a blocked call. Recommendation: defer. The journal is needed in any case if [ADR-0013](0013-runs-as-values.md) is accepted, which favours replay.

## Question 4: hashes

A cryptographic hash for everything that identifies a definition or pins a tool: the structural hash is what `base` compares and what a reviewer trusts, and a pin is a security control. A faster hash is acceptable only for caches in memory. Which cryptographic hash, and how many of its digits are shown to a model (annex D §8 measures what a digit costs), is part of this question.

## Consequences of leaving this open

None for stage 0. Stage 1 cannot start until questions 1 and 2 are answered.
