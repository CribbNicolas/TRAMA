# ADR-0008 — Implementation language and back end

Date: 2026-12-13 · Status: **open**: it needs the creator's decision · Decider: the creator · Based on: annex [C](../../docs/research/annexes/C-Performance-without-low-level-authoring.md) §3, §7 and §8.5; annex [B](../../docs/research/annexes/B-Code-Mode-MCP-and-sandboxed-execution.md) §5 and §7; annex [A](../../docs/research/annexes/A-Languages-for-agents.md) §1.5 and §6.1; annex [G](../../docs/research/annexes/G-Edits-context-and-code-actions.md) §7; annex [H](../../docs/research/annexes/H-Static-cost-targets-and-bootstrapping.md) §3.

## Context

Stage 1 needs a parser, a formatter, type and effect inference, an executor and an MCP server. Nothing in stage 0 depends on how they are built, so this ADR records the options and a recommendation and decides nothing.

What the research says:

- **The first gain to show is the absence of a build step.** The only setup in which Zero's hex beat C was the one where C paid for compiling and linking; the models' own time was equal (annex A §1.5).
- **A reference interpreter as oracle, with faster back ends checked against it**, is a recurring shape: AILANG, midad (annex A §6.1).
- **Wall-clock time is a poor signal for a model.** Reference patches stayed valid across machines in only 11 of 140 tasks of one benchmark; deterministic counters do not flip (annex C §6.2 and §6.3).
- **Equality saturation does not pay in the compile path.** The author of Cranelift's mid-end reports about 2% better code for 7–8% more compile time (annex C §3).

**If [ADR-0018](0018-one-core-two-surfaces.md) is accepted**, the thing implemented first is the core (checker, evaluator, hashes) with a front end over a subset of Python, and the questions below are asked of the core. The recommendation does not change; the reason for a core library with no I/O gets stronger, because two front ends share it.

## Question 1: which executors, in which order

Recommended (annex C §8.5):

1. **A reference evaluator that is the definition of the language**: an evaluator with an explicit stack over the typed core, small enough to read (a few thousand lines), with steps counted on language constructs (TRAMA-02 §4.5), a depth limit, and frames that can be saved. Speed is not its job. A register machine was the earlier proposal; it is a choice shaped by speed for a component whose job is to be right, and it comes back only if laws cost more than about a second per change in stage 2.
2. **Core WebAssembly** as the first compiled form. It is deterministic, it is the form in which ADR-0016 delivers code to other languages, and it avoids the undefined behaviour that emitted C has to be guarded against.
3. **Emitted C** only where WebAssembly cannot go: threads for `par` and vectors wider than 128 bits for `simd`, and for the compiler remarks about missed optimisations that annex C §6 found useful.

Random programs are the build harness from the first day: determinism gives every generated program one meaning, so formatting twice, hashing twice and evaluator against compiled form can all be compared mechanically (annex C §5.1).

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

**Recommendation, for the creator to accept or reject: option A, as a core library with no input or output of its own.**

- The core takes text and data and returns data. It is built twice from one source: as a native command line and as a WebAssembly module, so the same code runs next to a coding agent and inside a hub.
- Its only interface is the JSON contract of the conformance runner (ADR-0016 decision 1). The MCP server is a thin adapter over that contract and can be written in whatever language has the best library for the protocol revision in use.
- The reason is fit, not habit. TRAMA's own thesis is that a strict checker pays when an agent writes and one person reviews; it applies to TRAMA's implementation. Agents pay a premium in every language less familiar than Python; the one study found compares Python, Java, Rust and OCaml and reports about 1.3 times the output tokens for the least familiar (annex A §3.3). Its figures per language have to be read at the source before this is accepted: the claim to check is that Rust's premium is no higher than Java's and that OCaml, which would suit a type checker best, has the highest.
- **The strongest alternative is option B as a reference implementation**, readable by more people and fastest to iterate on. The claim that it would later give two independent implementations is weak: two implementations written by the same agents from the same prose share its misreadings.
- **What would reverse this**: a two-day comparison in which one agent builds the lexer, the parser and the formatter in both languages against `tools/check_examples.py` as the oracle, and Rust costs more than 1.5 times as much per passing case; or a host that matters and cannot load WebAssembly.

## Question 3: how a script pauses

v0.1 does not need to pause: approval happens before the first instruction ([ADR-0005](0005-inferred-effects-and-pinned-tools.md)). Two later needs do: approving one call with its real arguments, and scripts that outlive a request. Two families work (annex B §5.3 and §7.5):

- **Journal and replay**, as Cloudflare, Temporal and Restate do. Cloudflare and Temporal make the programmer keep the clock and randomness out of replayed code. In TRAMA those are effects the host can record, so replay is sound by construction.
- **Serialisable frames**: the executor saves its registers and its position at a call and resumes from there. Nothing is recomputed, and saved frames need a migration story when code changes.

Either way the pause surfaces through the Tasks extension and not as a blocked call. Recommendation: defer. The journal is needed in any case if [ADR-0013](0013-runs-as-values.md) is accepted, which favours replay.

## Question 4: hashes

A cryptographic hash for everything that identifies a definition or pins a tool: the structural hash is what `base` compares and what a reviewer trusts, and a pin is a security control. A faster hash is acceptable only for caches in memory. Which cryptographic hash, and how many of its digits are shown to a model (annex D §8 measures what a digit costs), is part of this question.

## Consequences of leaving this open

None for stage 0. Stage 1 cannot start until questions 1 and 2 are answered.
