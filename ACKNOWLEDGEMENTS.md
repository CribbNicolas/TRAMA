# Acknowledgements

TRAMA is built on other people's work. This file says whose, decision by decision, and says how the research was done so that a reader knows how far to trust it.

## Who made this

- **Nicolás Cribb** created TRAMA and directs it. The brief, the priorities and every decision are his; each ADR waits for his acceptance.
- **The research, the drafts and the measurements were produced with Claude**, an AI system made by Anthropic, working under his direction in December 2026. Annexes A to C and E to H were written by research agents and checked afterwards; annex D, the specification and the ADRs were written in the main sessions.
- **How to read the research.** Every claim in an annex is tagged *VERIFIED* (the primary source was fetched in that session and is named) or *INFERRED*. Pages were read through an automated reader, often as stored copies, and long papers sometimes only in part; each annex ends with what could not be verified. A number is re-read at its source before it enters an ADR.
- **Corrections.** If a work is described wrongly, credited to the wrong people or missing, please open an issue. An attribution error here is a defect like any other.

## Work each decision rests on

Short references. The full entries, with authors, venue and URL as each source states them, are in [references for annexes A to C](docs/research/references-A-C.md) and in the source list at the end of each annex from [D](docs/research/annexes/D-NERD-and-token-measurements.md) to [H](docs/research/annexes/H-Static-cost-targets-and-bootstrapping.md).

| Decision | Work it rests on | What was taken from it |
|---|---|---|
| [ADR-0001](spec/adr/0001-canonical-text-and-derived-graph.md) Canonical text and a derived graph | Unison (Unison Computing); Zero (Vercel Labs) and its published measurements; Darklang, Lamdu and JetBrains MPS as earlier attempts | Definitions identified by a hash of their structure; the evidence against a source of truth that is not text |
| [ADR-0002](spec/adr/0002-familiar-single-pass-syntax.md) Familiar syntax | Armin Ronacher, *A Language For Agents* (2026); Wu, Anderson and Guha, *The Best Programming Language for Tokenmaxxing* (2026); Martin Alderson's token comparison (2026); Pan et al., *The Hidden Cost of Readability: How Code Formatting Silently Consumes Your LLM Budget* (2025) | What agents get wrong in existing languages; the cost of an unfamiliar language lies in the process |
| [ADR-0003](spec/adr/0003-short-input-elaborated-canonical-text.md) Short input | Zero's diagnostics and repair plans; rustc's applicability levels | The compiler writes what it can derive |
| [ADR-0004](spec/adr/0004-value-semantics-and-plans.md) Value semantics and plans | Perceus (Reinking, Xie, de Moura, Leijen, 2021); *Counting Immutable Beans* (Ullrich, de Moura, 2019); FP² (Lorenzen, Leijen, Swierstra, 2023); mutable value semantics (Racordon et al., 2021 and 2022), Hylo and Swift; Roc; Halide (Ragan-Kelley et al., 2013); Exo (Ikarashi et al., 2022 and 2025); Futhark (Henriksen et al., 2017); egg (Willsey et al., 2020); Csmith (Yang et al., 2011) and Alive2 (Lopes et al., 2021) | Counted memory with reuse; schedules that are separate from the algorithm and cannot change its result; how to check that an optimisation preserved behaviour |
| [ADR-0005](spec/adr/0005-inferred-effects-and-pinned-tools.md) Effects and pinned tools | Koka (Daan Leijen); AILANG, midad and Austral; Cloudflare's Code Mode (Varda and Pai, 2025; Carey, 2026); Anthropic's posts on code execution with MCP (Jones and Kelly, 2025) and advanced tool use (Wu, 2025); the Model Context Protocol specification; Invariant Labs on tool poisoning (Beurer-Kellner and Fischer, 2025) | Effect rows; code as the way to call tools; what a changed tool description can do |
| [ADR-0006](spec/adr/0006-laws-as-part-of-the-program.md) Laws | QuickCheck (Claessen and Hughes, 2000); Hypothesis; proptest; Maaz et al., *Agentic Property-Based Testing: Finding Bugs Across the Python Ecosystem* (2025); Unison's cached tests | Properties with generation and shrinking; how often an agent's property is wrong; results cached by hash |
| [ADR-0007](spec/adr/0007-fixed-stateless-mcp-surface.md) MCP surface | Cloudflare's `search` and `execute`; the Model Context Protocol, revision 2026-07-28; Zero's measurements of answer length; GHC's typed holes and Hoogle; Blinn et al. (2024); SWE-agent (Yang et al., 2024) | A constant footprint; search by type; answers that carry the next step |
| [ADR-0008](spec/adr/0008-implementation-and-back-end.md) Implementation | QBE, Cranelift, LLVM; Temporal, Restate and Golem on durable execution; the WebAssembly component model | The options on the table |
| [ADR-0009](spec/adr/0009-provenance-of-tool-data.md) Provenance of tool data | Greshake et al. (2023); Simon Willison's Dual LLM pattern (2023) and lethal trifecta (2025); CaMeL (Debenedetti et al., 2025); FIDES (Costa et al., 2025); Beurer-Kellner et al., *Design Patterns for Securing LLM Agents against Prompt Injections* (2025); LLMbda (Garby, Gordon, Sands, 2026); TACIT (Odersky et al., 2026); ELBA (Zhou, D'Antoni, Polikarpova, 2026); Denning (1976); JFlow (Myers, 1999); Flow Caml (Pottier and Simonet); Sabelfeld and Myers (2003); King et al. (2008); AgentDojo (Debenedetti et al., 2024) | The problem; provenance carried to a policy at each call; inference of labels; why earlier languages saw little use |
| [ADR-0010](spec/adr/0010-examples-and-law-strength.md) Examples and law strength | Expect tests at Jane Street (Minsky, 2015; Somers, 2023); insta; Jest; Fujita et al. (2026); Petrović et al. (2021); FitSpec (Braquehais and Runciman, 2016); Foster et al. (2025); rustdoc | The tool writes the expected value; mutants that are few and filtered; examples that are executed |
| [ADR-0011](spec/adr/0011-sketches.md) Sketches | Hazel (Omar et al., 2018; Blinn et al., 2024); GHC's typed holes; SyPet (Feng et al.); Hoogle+ (James et al., 2020) and its engine (Guo et al., 2019); Myth (Osera and Zdancewic, 2015); Parsel (Zelikman et al., 2022) | Holes as context and at run time; search by type and example |
| [ADR-0012](spec/adr/0012-rewrites-and-behaviour-reports.md) Rewrites and behaviour reports | Coccinelle (Lawall and Muller, 2018); Refaster (Wasserman, 2013); Rerast; Retrie; GHC rewrite rules; Aider's measurements of edit formats; the editing tools of Anthropic and OpenAI; Diff-XYZ (Glukhov et al., 2025); Cummins et al. (2024); Nikolov et al. (2025); cargo-semver-checks | Rules written in the language itself; what goes wrong in each edit format; reports derived from type data |
| [ADR-0013](spec/adr/0013-runs-as-values.md) Runs as values | Cloudflare's durable runtime; Temporal, Restate, Golem; Haxl (Marlow, Brandy, Coens, Purdy, 2014); LLMCompiler (Kim et al., 2024); CodeAct (Wang et al., 2024); Pimentel et al. (2019); VCR and vcrpy; Chronicle (Chawla and Koul, 2026); *Build Systems à la Carte* (Mokhov, Mitchell, Peyton Jones, 2018) | Replay of recorded results; implicit concurrency for reads; what goes wrong with kept state |
| [ADR-0014](spec/adr/0014-cost-termination-and-counted-approvals.md) Cost and termination | Resource Aware ML (Hoffmann, Das, Weng, 2016; Hoffmann and Jost, 2022); Infer (Distefano et al., 2019); CEL and its use in Kubernetes; Futhark's prelude; Koka's `div` (Leijen, 2014); F\*; Turner (2004); Starlark; BigO(Bench) (Chambon et al., 2025); Olivo, Dillig and Lin (2015) | Cost stated per library function; divergence as an inferred effect; a static estimate backed by a budget |
| [ADR-0015](spec/adr/0015-a-reader-fitted-to-its-authors.md) A reader fitted to its authors | Cheng et al. (2026) on Cangjie; MultiPL-E (Cassano et al., 2022); RFC 9413 (Thomson and Schinazi, 2023); Mündler et al. (2025); SynCode (Ugare et al., 2024); Tam et al. (2024) | Where failures come from in an unseen language; the case against unspecified tolerance; what a grammar mask does and does not remove |
| [ADR-0017](spec/adr/0017-the-catalogue.md) The catalogue | Invariant Labs' scanner that detects changed tool definitions; FIDES and its adoption, for labels supplied per tool; Pydantic Monty (Samuel Colvin, 2026) as the nearest existing executor with no ambient access | What a pin covers; per-tool marks; the control arm of the evaluation |
| [ADR-0016](spec/adr/0016-other-languages-and-a-public-corpus.md) Corpus, targets, imports | The processes of WebAssembly and ECMAScript; CommonMark (MacFarlane); MultiPL-T (Cassano et al., 2023); Roziere et al. (2021); *Formally Verified Cloud-Scale Authorization* (Chakarov et al., 2025); the WebAssembly component model and WASI; jsii; UniFFI; VERT (Yang et al., 2024); Eniser et al. (2024) | Executable examples as the definition; validated translation; one artifact with generated bindings |

## Projects reviewed at their source

- **Zero**, by Vercel Labs: the nearest project in aim, and the one whose published measurements changed this design most (annex A §1).
- **NERD**, founded by Guru Sattanathan: reviewed at commit `edeafd5`, with its samples measured (annex D). TRAMA disagrees with its thesis about tokens and agrees with its focus on agents; the measurements are published so that the disagreement can be checked.
- **TOON**, by Johann Schopplich: the prior work for returning records as a table (annex D §6).
- **MoonBit, AILANG, Jac, midad, ilo and KARN**: languages positioned for AI authors (annex A §2).
- **KEDO**, an earlier language by the same creator: the working method (a numbered specification, a decision record per decision, research annexes) was first used there. No code and no evidence is taken from it.

## What appears to be new

The ideas we did not find elsewhere are listed, each next to its nearest prior work, in [the second round, §7](docs/research/02-Second-round.md). The list is a statement about what was read, not a claim of priority.

## Third-party material

See [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).
