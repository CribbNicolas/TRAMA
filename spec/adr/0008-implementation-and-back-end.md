# ADR-0008 — The target of translation and the implementation language

Date: 2026-12-13 · Status: accepted for the first target and for the language of the tools, which are both Rust; the rest is open · Decider: the creator · Based on: annex [C](../../docs/research/annexes/C-Performance-without-low-level-authoring.md) §3, §7 and §8.5; annex [B](../../docs/research/annexes/B-Code-Mode-MCP-and-sandboxed-execution.md) §5 and §7; annex [A](../../docs/research/annexes/A-Languages-for-agents.md) §1.5 and §6.1; annex [G](../../docs/research/annexes/G-Edits-context-and-code-actions.md) §7; annex [H](../../docs/research/annexes/H-Static-cost-targets-and-bootstrapping.md) §3.

## Context

Stage 1 needs a parser, name resolution, type and effect inference, and a translator to an existing language ([ADR-0018](0018-one-notation-translated.md)). Nothing in stage 0 depends on how they are built, so this ADR was written to record the options; the first target and the language of the tools were decided later, and are Rust.

What the research says:

- **The first gain to show is the absence of a build step.** The only setup in which Zero's hex beat C was the one where C paid for compiling and linking; the models' own time was equal (annex A §1.5).
- **A reference interpreter as oracle, with faster back ends checked against it**, is a recurring shape: AILANG, midad (annex A §6.1).
- **Wall-clock time is a poor signal for a model.** Reference patches stayed valid across machines in only 11 of 140 tasks of one benchmark; deterministic counters do not flip (annex C §6.2 and §6.3).
- **Equality saturation does not pay in the compile path.** The author of Cranelift's mid-end reports about 2% better code for 7–8% more compile time (annex C §3).

## Question 1: what TRAMA is translated to

The model never reads the translation, so how well models write the target does not matter here. What matters, in this order:

1. **Fit of meaning.** How much of TRAMA's semantics the target has already: integer overflow that stops the program, collections and records that behave as values, sum types with exhaustive matching, failures carried in types. Every meaning the target lacks is run-time code the translator must emit and get right.
2. **Speed of the result** (the third pillar), and how much of it survives value semantics: whether the target lets the translator say "this copy is not needed" and have it honoured.
3. **Identical results** on every machine: defined integer behaviour, no undefined behaviour reachable from translated code, control over floating point.
4. **Reach**: the platforms and the WebAssembly the target's toolchain produces ([ADR-0016](0016-other-languages-and-a-public-corpus.md)).
5. **Time to compile.** Not counted by the first pillar; a person still waits for it.

| Candidate | For | Against |
|---|---|---|
| **Rust** | Sum types, exhaustive matching and `Result` map directly; checked arithmetic is available on every operation; no undefined behaviour in safe code; strong WebAssembly support; ownership lets a translator express that a value is not shared | Value semantics have to be mapped onto ownership, which is the hard part moved into the translator; slow compilation |
| **Swift** | The closest meanings: arithmetic that stops on overflow, arrays and structs that are values with copy on write, enums with payloads, typed `throws`, `inout` parameters; WebAssembly is supported since version 6.2 (as a reviewer read in the release notes) | Performance of copy on write is less predictable; weaker reach outside its home platforms; slow compilation; could not be installed for the spike |
| **C** | Reaches everywhere, compiles fast, compilers report missed optimisations (annex C §6) | Nothing of TRAMA's meaning is there: every check, every sum type and every container is emitted code, and undefined behaviour has to be fenced off by construction |
| **Zig** | Overflow checks and tagged unions in the language; fast compilation; compiles C alongside | The language is not stable yet; smaller ecosystem |
| **Go** | Very fast compilation, simple output | Integers wrap silently, slices alias, no sum types; a collector decides memory behaviour |

The table is reasoning from general knowledge and has to be checked at each language's documentation before a choice.

**A first spike has been run** (round 4 of review; code, scheme and outputs in `docs/review/_records/round-4/work/J1`). The four canonical examples were translated by hand, as a mechanical translator would, to Rust and to C; kernels also to Zig and Go. Swift could not be installed.

- **The translation holds.** Every law passes in Rust and in C, and values agree across Rust, two C compilers, Zig and Go, except where the specification leaves a meaning open (floats, text).
- **Speed against code written directly in the target** (time ratio; mechanical translation, then with stages fused and ownership reused): numeric kernels 1.8 to 2.1, then 0.8 to 1.0; a list updated in a loop 1.1; a pipeline over two million records 3.3 to 3.6, then 1.8; integer recursion 1.5 in Rust and 2.1 in C.
- **Run-time support**: 182 lines in Rust and 142 in C for these examples; a real library will be several times that. 66 lines of TRAMA became 184 of Rust and 314 of C, the C with 70 hand-placed releases of memory.
- **Compile time with optimisation**: Rust 1.4 to 2.1 seconds, C under a second, Zig and Go 8 to 16 seconds cold.
- **What each target lacks**: Rust, little (an ordered map, TRAMA's float equality, one emitted type per set of failures); C, everything; Go, checked arithmetic, sum types and values; Zig, closures.

**Decided by the creator: Rust, as the first target.** Its derived operations give copying, equality and hashing; `Result` and `?` are `fail` and the propagation of a failure, which TRAMA writes with no mark; floats are strict without a flag; and its own checker verifies the translator's ownership analysis, where the same mistake in C is a use of freed memory. The strongest alternative is Swift, whose meanings are closest and which was not tested. What would reverse it: a Swift spike within the limit on the list and record programs with no analysis by the translator, or a Rust compile of more than thirty seconds on five thousand emitted lines.

**The languages nearest in meaning are not better targets.** A reviewer read each at its own documentation (`docs/review/_records/round-5/J2.md`): Koka calls itself a research language, its integers are not checked 64-bit integers and its reuse of memory is the run-time test that ADR-0019 moves away from; MoonBit makes a missing case of a `match` a warning and has ambient output; Roc says of its 0.1 that it is not a 1.0. They matter as the answer to "does this language already exist", which the census tests ([docs/eval](../../docs/eval/README.md)).

**The fast baseline of the evaluation is chosen independently of this.** How well models write the target does not matter for translation; it decides the comparison, so the baseline is fixed by the pilot and not by this choice.

## Question 1b: an executor of TRAMA's own, later

Not needed for stage 1. If laws or budgets later need an evaluator that is the definition of the language, the recommendation recorded before translation was proposed still stands (annex C §8.5):

Recommended (annex C §8.5):

1. **A reference evaluator that is the definition of the language**: an evaluator with an explicit stack over the typed core, small enough to read (a few thousand lines), with steps counted on language constructs (TRAMA-02 §4.5), a depth limit, and frames that can be saved. Speed is not its job. A register machine was the earlier proposal; it is a choice shaped by speed for a component whose job is to be right, and it comes back only if laws cost more than about a second per change in stage 2.
2. **Core WebAssembly** as the first compiled form. It is deterministic, it is the form in which ADR-0016 delivers code to other languages, and it avoids the undefined behaviour that emitted C has to be guarded against.
3. **Emitted C** only where WebAssembly cannot go: threads for `par` and vectors wider than 128 bits for `simd`, and for the compiler remarks about missed optimisations that annex C §6 found useful.

Random programs are the build harness from the first day: determinism gives every generated program one meaning, so formatting twice, hashing twice and evaluator against compiled form can all be compared mechanically (annex C §5.1).

Not recommended on the evidence found: Cranelift (12–14% behind LLVM in the two data points of annex C §7, for a modest gain in compile time) and a native back end of our own. The figures in annex C §7 were read by an automated reader and have to be checked at their sources before this ADR is accepted.

## Question 2: implementation language

Nothing is built yet and no code is carried over from another project, so the options are compared on what TRAMA needs. The criteria, in the order that seems to matter:

1. **Exact control of the semantics the specification promises**: checked 64-bit integers, ordered maps, float reductions in a fixed order, a deterministic step count (TRAMA-02 §4.4).
2. **Where the checker and the translator have to run**: as a local process next to a coding agent first; later inside a host that runs scripts for many users, which today means a WebAssembly module or a JavaScript runtime (annex B §5.1). [ADR-0016](0016-other-languages-and-a-public-corpus.md) delivers native code as a WebAssembly component.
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

This belongs to scripts over tools (stage 3) and to the host that runs them. It is kept for when that stage comes. v0.1 does not need to pause: approval happens before the first instruction ([ADR-0005](0005-inferred-effects-and-pinned-tools.md)). Two later needs do: approving one call with its real arguments, and scripts that outlive a request. Two families work (annex B §5.3 and §7.5):

- **Journal and replay**, as Cloudflare, Temporal and Restate do. Cloudflare and Temporal make the programmer keep the clock and randomness out of replayed code. In TRAMA those are effects the host can record, so replay is sound by construction.
- **Serialisable frames**: the executor saves its registers and its position at a call and resumes from there. Nothing is recomputed, and saved frames need a migration story when code changes.

Either way the pause surfaces through the Tasks extension and not as a blocked call. Recommendation: defer. The journal is needed in any case if [ADR-0013](0013-runs-as-values.md) is accepted, which favours replay.

## Question 4: hashes

A cryptographic hash for everything that identifies a definition or pins a tool: the structural hash is what `base` compares and what a reviewer trusts, and a pin is a security control. A faster hash is acceptable only for caches in memory. Which cryptographic hash, and how many of its digits are shown to a model (annex D §8 measures what a digit costs), is part of this question.

## Consequences of leaving this open

None for stage 0 or for the census. Stage 1 waited for questions 1 and 2, and both are answered: Rust.
