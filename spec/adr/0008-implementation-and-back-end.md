# ADR-0008 — Implementation language and back end

Date: 2026-12-13 · Status: **open**: it needs the creator's decision · Decider: the creator · Based on: annex [C](../../docs/research/annexes/C-Performance-without-low-level-authoring.md) §3, §7 and §8.5; annex [B](../../docs/research/annexes/B-Code-Mode-MCP-and-sandboxed-execution.md) §5 and §7; annex [A](../../docs/research/annexes/A-Languages-for-agents.md) §1.5 and §6.1; KEDO ADR-0007.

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

| Option | For | Against |
|---|---|---|
| **A. C# on .NET 8 with NativeAOT**, reusing the architecture of KEDO's toolchain | The byte-level lexer, the Pratt parser with error recovery, the arena tree, incremental checking by hash, rustc-style diagnostics, the register machine with serialisable frames and the MCP server on the official SDK already exist and are measured (KEDO ADR-0007) | KEDO's machine is integer-only and built for game content: the architecture carries over, the machine does not. Fewer compiler libraries than Rust |
| **B. Rust** | The largest set of compiler libraries; one static binary | Everything KEDO already has is rebuilt |
| **C. TypeScript on Workers** | Closest to the runtime of today's Code Modes | The weakest base for a native back end and for deterministic budgets |

Recommendation: **A** for stages 1 and 2, and decide again at stage 3 with measurements in hand.

## Question 3: how a script pauses

v0.1 does not need to pause: approval happens before the first instruction ([ADR-0005](0005-inferred-effects-and-pinned-tools.md)). Two later needs do: approving one call with its real arguments, and scripts that outlive a request. Two families work (annex B §5.3 and §7.5):

- **Journal and replay**, as Cloudflare, Temporal and Restate do. Cloudflare and Temporal make the programmer keep the clock and randomness out of replayed code. In TRAMA those are effects the host can record, so replay is sound by construction.
- **Serialisable frames**, which KEDO's machine has. Nothing is recomputed.

Either way the pause surfaces through the Tasks extension and not as a blocked call. Recommendation: defer, and prefer frames if option A is chosen.

## Question 4: hashes

A fast structural hash for the caches (KEDO uses XxHash128) and a cryptographic one, SHA-256, for the pins of external tools, which are a security control.

## Consequences of leaving this open

None for stage 0. Stage 1 cannot start until questions 1 and 2 are answered.
