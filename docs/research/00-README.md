# TRAMA research

| Document | What it contains | Status |
|---|---|---|
| [01 — Origin](01-Origin.md) | The creator's brief, what the research changed in it, and what the first sketch got wrong | Current |
| [02 — Second round](02-Second-round.md) | Where the cost is, the eight proposals of ADR-0009 to ADR-0016, what was rejected, what "universal" would take, and what appears to be new | Current |
| [Annex A — Languages and toolchains designed for coding agents](annexes/A-Languages-for-agents.md) | Zero's seven months and four authoring models, and what it measured when it moved to machine code; MoonBit, AILANG, Jac, midad, ilo, KARN; Ronacher's essay; token cost of syntax and of the process; code as a database (Unison, Darklang); typed holes and search by type; takeaways per ADR | Current |
| [Annex B — Code Mode, MCP and sandboxed execution](annexes/B-Code-Mode-MCP-and-sandboxed-execution.md) | Cloudflare's Code Mode and its durable runtime; Anthropic's code execution with MCP; MCP `2026-07-28` (stateless core, multi round-trip requests, elicitation, tasks, tool data model); client limits; tool poisoning and what a pin covers; sandboxes, step budgets and resumable execution; effects and capabilities as a manifest | Current |
| [Annex C — Performance without low-level authoring, and how to verify it](annexes/C-Performance-without-low-level-authoring.md) | Reference counting with reuse (Koka, Lean 4, Roc), mutable value semantics; schedules that preserve results (Halide, Exo, Futhark) and what buys the guarantee; equality saturation; data layout; differential testing, property tests and solvers; feedback a model can act on; back ends for a small team | Current |

| [Annex D — NERD, and what syntax costs in tokens when it is measured](annexes/D-NERD-and-token-measurements.md) | NERD read at its source and its published counts reproduced; symbols against words; TRAMA against Python, TypeScript and Rust on six tasks, as text and as tool arguments; result formats and TOON; what TRAMA's own vocabulary costs | Current |
| [Annex E — Untrusted data in tool-calling code](annexes/E-Untrusted-data-and-information-flow.md) | Indirect prompt injection and three incidents; Dual LLM, CaMeL, FIDES and their costs; typed and formal neighbours; language-based information-flow control and why it saw little use; what static inference could give TRAMA | Current |
| [Annex F — Tests, holes and constraints](annexes/F-Tests-holes-and-constraints.md) | Expect tests and snapshots; how good the tests written by models are; mutation testing at scale; typed holes as context; constrained decoding and what vendors offer; synthesis from types and examples | Current |
| [Annex G — Editing, reading and running code as an agent](annexes/G-Edits-context-and-code-actions.md) | Edit formats and their failures; codemods and migrations done with models; code as the action; state between calls; repository maps; prompt caching; incremental computation and replay; what a reviewer is given | Current |
| [Annex H — Cost before running, other ecosystems, bootstrapping](annexes/H-Static-cost-targets-and-bootstrapping.md) | Static resource analysis; termination and totality; compilers with several targets and the component model; how a language unseen in training gets used; what made a notation universal | Current |
| [References for annexes A to C](references-A-C.md) | Authors, year, title, venue and URL of every work those annexes cite, as each source states them | Current |
| [Token measurements](data/tokens/RESULTS.md) | The output of `tools/measure_tokens.mjs`, with the samples next to it | Regenerated when a sample changes |

## Conventions

- The annexes mark every claim **VERIFIED** (the primary source was fetched in that session and its URL is given) or **INFERRED** (reasoning, secondary sources or prior knowledge). Annex D adds **MEASURED** for counts produced by `tools/measure_tokens.mjs`. Each annex ends with what could not be verified.
- Annexes A to C give sources inline; annexes E to H number them in a list at the end.
- "KEDO annex F" and "KEDO annex G" are annexes of KEDO, linked below. They are not annexes F and G of this repository.
- Figures were read from the fetched pages by an automated reader. **Check a number at its source before it enters an ADR.**
- Annexes A to C were written before the v0.1 drafts of the specification. Where they name syntax or directives (`par: chunks`, `hash(presized)`, `layout: columns`), the specification is the authority.
- The annexes feed the ADRs; each ADR names the sections it rests on.

## Inherited from KEDO

TRAMA follows the working method of [KEDO](https://github.com/Kaux-Studios/KEDO) and reuses two of its research annexes without repeating them:

- [KEDO annex G — AI tooling](https://github.com/Kaux-Studios/KEDO/blob/main/docs/research/anexos/G-Herramientas-para-IA.md): MCP `2026-07-28`, client limits, skills, evidence on models and unfamiliar languages (§3.3), syntax choices for models (§4.1), machine-readable diagnostics (§4.2), the recommended tool list (§7).
- [KEDO annex F — Performance and toolchain architecture](https://github.com/Kaux-Studios/KEDO/blob/main/docs/research/anexos/F-Rendimiento-y-arquitectura-del-toolchain.md), and the decisions that came out of it in [KEDO ADR-0007](https://github.com/Kaux-Studios/KEDO/blob/main/spec/adr/0007-arquitectura-del-toolchain.md): lexer, parser, tree, incremental checking, register machine, measurement.

## Not researched yet

- User-defined interfaces: traits, type classes, and what they cost a model.
- What each MCP client passes to the model from a text result, and where it places cache breakpoints.
- A tolerant reader for model authors: no source measures one (annex F §8.7).
- The refusal and ask rate of a static flow check on agent-written scripts (annex E §6.3).
- The run-time cost of insertion-ordered maps and ordered float reductions.
- Packaging and versioning of definitions shared between graphs.
