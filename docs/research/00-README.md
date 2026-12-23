# TRAMA research

| Document | What it contains | Status |
|---|---|---|
| [01 — Origin](01-Origin.md) | The creator's brief, what the research changed in it, and what the first sketch got wrong | Current |
| [02 — Second round](02-Second-round.md) | Where the cost is, the proposals of ADR-0009 to ADR-0019, what was rejected, what "universal" would take, and what appears to be new | Current |
| [Annex A — Languages and toolchains designed for coding agents](annexes/A-Languages-for-agents.md) | Zero's seven months and four authoring models, and what it measured when it moved to machine code; MoonBit, AILANG, Jac, midad, ilo, KARN; Ronacher's essay; token cost of syntax and of the process; code as a database (Unison, Darklang); typed holes and search by type; takeaways per ADR | Current |
| [Annex B — Code Mode, MCP and sandboxed execution](annexes/B-Code-Mode-MCP-and-sandboxed-execution.md) | Cloudflare's Code Mode and its durable runtime; Anthropic's code execution with MCP; MCP `2026-07-28` (stateless core, multi round-trip requests, elicitation, tasks, tool data model); client limits; tool poisoning and what a pin covers; sandboxes, step budgets and resumable execution; effects and capabilities as a manifest | Current |
| [Annex C — Performance without low-level authoring, and how to verify it](annexes/C-Performance-without-low-level-authoring.md) | Reference counting with reuse (Koka, Lean 4, Roc), mutable value semantics; schedules that preserve results (Halide, Exo, Futhark) and what buys the guarantee; equality saturation; data layout; differential testing, property tests and solvers; feedback a model can act on; back ends for a small team | Current |

| [Annex D — NERD, and what syntax costs in tokens when it is measured](annexes/D-NERD-and-token-measurements.md) | NERD read at its source and its published counts reproduced; symbols against words; TRAMA against Python, TypeScript and Rust on six tasks, as text and as tool arguments; result formats and TOON; what TRAMA's own vocabulary costs | Current |
| [Annex E — Untrusted data in tool-calling code](annexes/E-Untrusted-data-and-information-flow.md) | Indirect prompt injection and three incidents; Dual LLM, CaMeL, FIDES and their costs; typed and formal neighbours; language-based information-flow control and why it saw little use; what static inference could give TRAMA | Current |
| [Annex F — Tests, holes and constraints](annexes/F-Tests-holes-and-constraints.md) | Expect tests and snapshots; how good the tests written by models are; mutation testing at scale; typed holes as context; constrained decoding and what vendors offer; synthesis from types and examples | Current |
| [Annex G — Editing, reading and running code as an agent](annexes/G-Edits-context-and-code-actions.md) | Edit formats and their failures; codemods and migrations done with models; code as the action; state between calls; repository maps; prompt caching; incremental computation and replay; what a reviewer is given | Current |
| [Annex H — Cost before running, other ecosystems, bootstrapping](annexes/H-Static-cost-targets-and-bootstrapping.md) | Static resource analysis; termination and totality; compilers with several targets and the component model; how a language unseen in training gets used; what made a notation universal | Current |
| [Annex I — What models improve at and what they do not](annexes/I-What-models-improve-at-and-what-they-do-not.md) | Task horizons and prices; judgment without feedback, reliability per step, false success, invented names, weak tests, insecure code, unseen languages; what each says about a language | Current |
| [Annex K — The ceiling of what reading less can save](annexes/K-The-ceiling-of-reading-less.md) | What two agents read on 100 public trajectories of Python tasks, by kind; what their changes needed; the ceilings by tokens and by token-turns; the hand checks; what the study cannot see | Current |
| [Annex L — Rattle and the two Bloods](annexes/L-Rattle-and-the-two-Bloods.md) | Three languages read at their source: what each answers, where TRAMA overlaps and differs, how it could live beside Rattle, what to learn | Current |
| [Annex M — What makes a model think more](annexes/M-What-makes-a-model-think-more.md) | Why writing TRAMA took four times the thinking of Python: what our run shows, what the provider and five studies say, six candidate causes and what would discard each |
| [Annex N — What would help an agent that writes Rust](annexes/N-Helping-agents-write-Rust.md) | What Rust costs an agent, where agents fail in it (625 public runs), what has lowered cost and what has not, who builds helpers and frameworks, and the idea of a report of behaviour over ordinary Rust | Current |
| [References for annexes A to C](references-A-C.md) | Authors, year, title, venue and URL of every work those annexes cite, as each source states them | Current |
| [Habit probes](data/census/README.md) | Fifty-five forms that other languages make habitual, and what the parser does with each: a seed for the census | Regenerated when the grammar changes |
| [Token measurements](data/tokens/RESULTS.md) | The output of `tools/measure_tokens.mjs`, with the samples next to it | Regenerated when a sample changes |

## Conventions

- The annexes mark every claim **VERIFIED** (the primary source was fetched in that session and its URL is given) or **INFERRED** (reasoning, secondary sources or prior knowledge). Annexes D and K add **MEASURED** for counts produced by scripts in `tools/` (`tools/measure_tokens.mjs`; `tools/studies/reading/`), and annex L for a count whose command it gives. Each annex ends with what could not be verified.
- Annexes A to C give sources inline; annexes E to H number them in a list at the end.
- Figures were read from the fetched pages by an automated reader. **Check a number at its source before it enters an ADR.**
- Annexes A to C were written before the v0.1 drafts of the specification. Where they name syntax or directives (`par: chunks`, `hash(presized)`, `layout: columns`), the specification is the authority.
- The annexes feed the ADRs; each ADR names the sections it rests on.

## Not researched yet

- User-defined interfaces: traits, type classes, and what they cost a model.
- What each MCP client passes to the model from a text result, and where it places cache breakpoints.
- A tolerant reader for model authors: no source measures one (annex F §8.7).
- The refusal and ask rate of a static flow check on agent-written scripts (annex E §6.3).
- The run-time cost of insertion-ordered maps and ordered float reductions.
- Packaging and versioning of definitions shared between graphs.
