# Research A — Languages and toolchains designed for coding agents

Date: 2026-12-13. Target: TRAMA, a general-purpose, performance-oriented language whose primary author is an AI agent.
Claims are tagged **VERIFIED** (primary source fetched this session, URL given) or **INFERRED** (reasoning / secondary sources / prior knowledge).

Conventions: press coverage and community-run documentation count as secondary and are tagged INFERRED even when the page was fetched. Some pages reached the fetcher as stored copies; the copy date is given where it matters. ADR numbers refer to the proposed TRAMA ADRs 0001–0008.

---

## 1. Zero (Vercel Labs)

### 1.1 Timeline: four authoring models in seven months

VERIFIED — releases page https://github.com/vercel-labs/zerolang/releases (copy dated 2026-10-08; it prints day and month only, the year 2026 is INFERRED from the launch); changelog at tag v0.3.4 https://cdn.jsdelivr.net/gh/vercel-labs/zerolang@v0.3.4/CHANGELOG.md; READMEs at v0.1.3, v0.3.4 and `main` (URLs in Sources).

| Version | Date | Source of truth | What changed |
|---|---|---|---|
| 0.1.0–0.1.3 | May (0.1.3: 19 May) | Text source | Native compiler; `zero skills` serving version-matched guidance (0.1.1); borrow provenance rebuilt (0.1.2); fix plans and graph edges for imports, codes `BOR001`, `NAM004` (0.1.3) |
| 0.1.4 | 24 May | Text, new surface | New surface syntax ("row syntax" in the release notes, canonical `.0` text in the later changelog); checker rebuilt; wasm and older parser surfaces removed |
| 0.2.0 | 28 May | Canonical `.0` text + editable graph | ProgramGraph becomes an editable artifact; **source-backed graph patches rewrite `.0` files** |
| 0.2.1 | 2 Jun | Same | `extern` C calls; row source parsing retired |
| 0.3.0 | 8 Jun | **Binary `zero.graph` store** | Graph-first by default; `.0` files become projections; **projection inputs rejected at the compiler boundary**; experimental LLVM back end |
| 0.3.1–0.3.2 | 10 Jun | Same | I/O hardening; `zero test`; `zero import` about 12x faster on large programs |
| 0.3.3 | 12 Jun | Same, text re-admitted | **Stores refresh from edited projections**; scoped `zero query`, `zero view --fn`, `zero diff --fn`, `zero patch --replace-fn --body-file` |
| 0.3.4 | 13 Jun | Same | Patching declared the primary agent loop; bodies on stdin, `--replace-in-fn`; **whole-file rewrites accepted when the function set is preserved** |
| "0.10.0" | `main` on 13 Dec | **The executable image** | No source language at all (§1.5) |

- No fetched document gives a reason for any pivot (VERIFIED by absence in the changelog and READMEs).
- A copy of the repository page dated 2026-11-04 still listed the language tree (`native/zero-c`, `std`, `skills/zero`, `conformance`, `evals`) (VERIFIED, https://github.com/vercel-labs/zerolang), so `main` was replaced between early November and 13 December (INFERRED).
- Reading (INFERRED): 0.2.0 is TRAMA's ADR-0001 (canonical text, derived graph, checked patches that rewrite the text). Zero left it after eleven days for a binary store, and four days later had to re-admit text edits.

### 1.2 The graph-first design (0.3.x)

VERIFIED — README, `docs/articles/concepts/graph-architecture.md`, `.../compile-path.md` and `docs/articles/learn-zero.md` at tag v0.3.4 (base https://cdn.jsdelivr.net/gh/vercel-labs/zerolang@v0.3.4/).

- Pitch: "the semantic graph is the program database". A package is `zero.toml`, `zero.graph` (the compile input) and `src/main.0` (a readable projection for review and source maps).
- The store holds symbols, node IDs, graph hashes, types, effects, ownership facts, capabilities, imports, call edges, target and source-map facts. Its binary layout is not documented.
- Read: `zero query --fn main` prints a compact text view of the function, then `graphHash graph:a7f7e6899a73f3b4`.
- Write: `zero patch --expect-graph-hash graph:... --op 'set node="#expr_653eeb6e" field="value" expect="old" value="new"'`. Two guards: the whole-graph hash and a per-operation `expect=` on the old value. A patch that leaves a sparse argument list, a missing expression, a stale hash or an invalid store is refused and nothing is written.
- Higher-level named operations, listed by `--op help`: `addMain`, `addCheckWrite`, `addFunction`, `addParam`, `addReturnBinary`, `addTest`.
- Projections: `zero export`, `zero import`, and `zero verify-projection`, which reports when a projection no longer matches the graph.
- Compile path: store → graph tables → semantic validation → type checking → MIR → direct codegen; text is not parsed on normal commands. Stated payoff: fewer guesses and tool calls, no reparsing.

INFERRED (community docs, footer "Zerolang Community", https://zerolang.pages.dev/docs/reference/program-graph/ and .../how-to/graph-patch-refactoring/, describing the `zero graph` commands of the 0.2 line): `graph dump --json` returns `graphHash`, `nodes` (id, kind, name, type, value, hash, flags) and typed `edges`; six operations (`set`, `insert`, `insertEdge`, `replace`, `delete`, `rename`); the hash ignores whitespace and comments; after a patch the compiler re-parses and re-typechecks, and a type error leaves the source unchanged.

### 1.3 Diagnostics, repair plans and skills

VERIFIED — https://cdn.jsdelivr.net/gh/vercel-labs/zerolang@v0.1.3/README.md, .../@v0.3.4/AGENTS.md, changelog.

- Goals stated in 0.1: syntax an agent learns quickly; structured diagnostics, graph facts, size reports, explanations and fix plans; a broad standard library; one obvious way to write each thing even when it is more verbose.
- Commands: `zero check --json`, `zero explain <code>`, `zero fix --plan --json`, `zero size --json`, `zero doctor --json`.
- Skills: the installable skill is a thin bootstrap; the compiler binary serves the guidance for its own version (`zero skills get agent|graph|language|stdlib`).
- Repo policy for agents: breaking changes are acceptable, no compatibility shims.

INFERRED (community docs, https://zerolang.pages.dev/docs/guides/agent-integration/, .../concepts/agent-native/, .../cli/diagnostics/):

- Each diagnostic carries `severity`, `code`, `message`, position, `expected`, `actual`, `help`, `fixSafety`, `repair {id, summary}`, `related`. Code families (PAR, NAM, TYP, BOR, OWN, ERR, TAR, CAP, CGEN) are treated as a stable contract.
- Fix plans list `operation`, `target`, `fixSafety`, `summary`. Safety ladder: format-only < behavior-preserving < local-edit < api-changing < requires-human-review; agents apply only the lowest levels unaided.
- `zero size --json` includes `sizeBreakdown`, `retentionReasons` and `optimizationHints`.

### 1.4 Language surface, memory and targets

VERIFIED — learn-zero and README at v0.3.4; changelog; AGENTS.md; https://docsearch.algolia.com/mcp/docs/repo/vercel-labs/zerolang (index of the repo docs, copy dated 2026-11-14).

- Capabilities: the entry point is `pub fn main(world: World) -> Void raises`; output goes through `world.out.write(...)`. Library modules also depend on target capability facts (`net`, `proc`, time).
- Fallibility: `raises` on the signature and `check` at the call site (explicit control flow, no exceptions); `Maybe<T>`.
- Memory: fixed arrays `[N]T`, borrowed `Span<T>`, helpers that write into caller-owned buffers, explicit allocators, handles that must be closed, and a borrow checker with provenance traces. No garbage collector is described.
- Tests: `test "name" { expect (...) }` blocks run by `zero test`. Example-based only.
- Toolchain: compiler in C with direct emitters; `--target linux-musl-x64`; experimental LLVM back end; `extern` C.
- Repo quality gates: conformance suite, command-contract tests, a Rosetta Code correctness corpus, "Zero Evals" in a sandbox. No agent success numbers were found.
- Not found in any fetched document (INFERRED from absence): an MCP server, runtime performance feedback for agents (only size and memory reports), a separation between algorithm and optimisation plan, property tests.

### 1.5 December 2026: the program is the executable, and what they measured

VERIFIED — https://cdn.jsdelivr.net/gh/vercel-labs/zerolang@main/README.md, https://zerolang.ai, https://zerolang.ai/llms.txt, https://zerolang.ai/docs/measurements.

- `main` now describes programs written directly as hex machine code: no source language, compiler or linker. Premise: source exists for people; if an agent reads and writes all the code, the executable can be the source of truth and intent moves to `intent.md`.
- Shape: Linux x86-64 static PIE; named byte ranges; leaves of at most 128 bytes; equal-length edits that carry the expected old bytes and a base digest; a verifier that decodes each leaf twice, allows a scalar instruction subset and runs candidates in an isolated guest. Evaluator 0.10.0; `observe` and `edit` specified but not implemented.
- Measurements: one day of exploratory runs dated 2026-12-13, harness unpublished. Each model is compared only with itself; time is end to end per accepted edit.

| Finding | Numbers |
|---|---|
| Hex vs C, 360 runs, 15 tasks | Hex 3.2x slower overall (2.8x low effort, 3.9x high); assembly 1.5x slower than C |
| Median s per edit, low effort (hex / assembly / C) | Astra 4.2 / 2.3 / 1.8; Opus 6.6 / 2.2 / 2.2; DeepSeek 6.4 / 3.1 / 0.7; Neon 17.2 / 7.5 / 5.4 |
| Tool time | Verifier about 0.005 s, C compile about 0.065 s per edit: under 1% of either side |
| Giving the model lookup tools | Slower in 11 of 12 model/effort pairs (1.01x–2.5x); 7x–31x more input read |
| Slow-build projects | Hex beat only a Rust release build with LTO; level with or slower than C and incremental Rust otherwise |
| The one setup that beat C | 1.45 s vs 1.73 s; a re-run found model time equal, the gap being C's compile and link (about 0.85 s) |
| Reply length | C's reply was 62 tokens against about 30; given a one-line reply, C was 1.04x faster than hex |
| Whole 64 KB program in view | Hex 1.84x slower; 3 of 48 edits rejected |
| Correctness | 0 hidden wrong answers reported in runs 2–6 |

- Their conclusion: bytes already in place skip the build; the data does not show that a model writes hex faster than C.

### 1.6 Criticism

INFERRED (secondary: https://infoq.com/news/2026/08/vercel-ships-zero-ai, 6 Aug 2026): commenters said capabilities were the only new idea and poorly explained, that structured errors are decades old, and that agents stay best at languages common in training data. The article notes that 0.3.0 forced text-first packages through `zero import`, and that Zero lacks the maturity of Rust's borrow checker.

---

## 2. Other languages positioned for AI

| Project | Positioning | Evidence quality |
|---|---|---|
| **MoonBit** | General-purpose language and toolchain "for the AI era" | One number, for its decoder-side sampler; no agent comparison |
| **AILANG** | Deterministic kernel for model-written programs | Live leaderboard exists; no numbers on the pages fetched |
| **Jac / Jaseci** | Mostly a language for building AI applications | User study on app-building productivity, not on agent-written code |
| **midad** | "AI-native": checkable before running, repairable errors | None; first released 4 Dec 2026 |
| **ilo** | Language agents write; optimises total tokens to working code | Self-reported micro-measurements |
| **KARN** | Token-minimal language for agents | Unsourced numbers |

- **MoonBit.** VERIFIED — https://www.moonbitlang.com/blog/moonbit-ai (18 Feb 2024), https://www.moonbitlang.com/blog/ai-coding (18 Apr 2024), https://docs.moonbitlang.com/en/stable/toolchain/moonide/index.html. Mandatory type signatures at top level; no nesting, so code is written linearly (argued to suit the model's KV cache); structural interface implementation. A sampler checks tokens against the parser and static analyser while decoding and backtracks: about 3% cost, about 0.86 s average delay per correction, compile-rate figures only in an image. `moon ide` gives `peek-def`, `find-references`, `rename`, `hover`, `outline`, `doc` from the command line using the compiler's semantic view: text source plus a derived index, with no editing protocol.
- **AILANG.** VERIFIED — https://ailang.sunholo.com/docs/why-ailang, https://ailang.sunholo.com/llms.txt (updated 2026-12-01, v0.16.21), https://ailang.sunholo.com/docs/vision. Pure by default; effects written in function types (`! {IO, FS, Net}`) and enforced; capabilities granted per run with `--caps`; `--policy` to confine agent tools. `requires`/`ensures` contracts discharged by Z3 with counterexamples. Typed holes (`_?`, `?goal`), `check --format=agent`, `check --fix`, an LSP, a hosted MCP server (`prompt_get`, `ailang_check`, `ailang_run`, `stdlib_module`, `example_get`) and a versioned teaching prompt that is the text used in their evals. One Go binary with a reference evaluator, described as the specification oracle, and a bytecode VM said to be about 40x faster on pure code. Agent traces and program traces as JSONL. Not aimed at optimised native code.
- **Jac.** VERIFIED — https://docs.jaseci.org/llms.txt, https://arxiv.org/abs/2405.08965. `by llm()` delegates a function to a model with the return type as output schema; graph data model with walkers; Python-like; targets Python bytecode, JavaScript and native. The paper's user study: tasks 3.2x faster with 45% fewer lines than existing LLM frameworks. MCP setup and agent skill in the docs. INFERRED (secondary: The Register, 23 Oct 2026, https://tollbit.theregister.com/a/5305110): Rust-style ownership through LLVM; no measurements of agents writing Jac.
- **midad.** VERIFIED (author's article) — https://dev.to/elbayoumi/what-is-an-ai-native-language-3mi6. TypeScript-like code inside a Markdown document. Frontmatter grants (`fs_read`, `fs_write`, `net`, `env`, `ffi`, `ai`, `listen`) are read by the checker before running; a native build refuses wildcard grants. The reference is generated from the compiler (`midad spec --json`). CI checks identical output across the interpreter and two native back ends. Per-function grants are not done yet.
- **ilo.** VERIFIED — https://docs.rs/crate/ilo/0.11.0/source/MANIFESTO.md, https://docs.rs/crate/ilo/0.11.3. Metric: tokens for spec loading, generation, context, error feedback and retries. Prefix notation, positional arguments, sigils, a closed world of functions. Reported: prefix saves 22% of tokens against infix over 25 expression patterns; 10/10 accuracy on small syntax trials. Compact spec via `ilo -ai`. It concedes that until models are trained on it the spec itself costs tokens.
- **KARN.** VERIFIED (project post) — https://dev.to/gautamkishore/karn-language-agents-speak-2a0h. Its tokens-per-line table and "76% boilerplate" claim come with no method, tokenizer or corpus, and no task-success data.
- **What models propose when asked.** VERIFIED (essay) — https://akitaonrails.com/en/2026/02/09/ai-agents-best-programming-language-for-llms/. Two models asked to design a language for themselves proposed an S-expression AST with inline metadata, semantic edits and a generated human projection; the author calls it guesswork. It contradicts the tokenisation concern in §3.1, a reason not to treat model self-reports as evidence (INFERRED).

---

## 3. Essays and evidence

### 3.1 Armin Ronacher, "A Language for Agents" (9 Feb 2026)

VERIFIED — https://lucumr.pocoo.org/2026/2/9/a-language-for-agents/

- A new language can work without training data because writing code got cheap and ecosystem breadth weighs less: "new languages will work if their value proposition is strong enough".
- Explicit types over inference: with heavy inference a type is only knowable through a language server or a compile error, and agents often read snippets with no server running. One experience with or without tooling.
- Significant whitespace is hard for surgical edits; long runs of closing parentheses tokenise badly.
- Effects: functions declare what they need (`needs { time, rng }`); a missing declaration is a lint that **the formatter fixes by propagating the marker**; tests supply doubles explicitly.
- Typed results over exceptions; checked exceptions spread up the call chain without helping much.
- Greppable code: package-qualified names, no free re-exports, no aliasing.
- Dependency-aware builds with cached test results; one command with a single pass/fail; lint failures fixed mechanically; few macros.
- Brevity is not a goal for him. He does not say he is building such a language.

### 3.2 Token cost of the text itself

- VERIFIED — https://arxiv.org/abs/2508.13666 (Pan et al., ICSE'26): on fill-in-the-middle completion in Java, Python, C++ and C# with ten models, removing indentation and newlines cut input tokens by 24.5% on average with about the same model performance; output shortened only with prompting or fine-tuning (up to 36.1%). INFERRED (secondary: https://blog.dlang.org/2026/08/10/language-plasticity-is-more-important-than-ever/): Java saved about 35%, Python about 6%.
- VERIFIED — https://martinalderson.com/posts/which-programming-languages-are-most-token-efficient/ (8 Jan 2026): Rosetta Code tasks solved in all of 19 languages, GPT-4 tokenizer port. C needed about 2.6x the tokens of Clojure (109 on average); Haskell and F# were almost as compact as the best dynamic languages. APL scored 110 because each glyph splits into several tokens; J, an ASCII array language, scored 70. The author calls it "not a scientific study".
- Zero's re-run (§1.5): halving the reply length mattered more than the language level.

### 3.3 Token cost of the process

VERIFIED — https://arxiv.org/pdf/2607.22807 (Wu, Anderson, Guha, "The Best Programming Language for Tokenmaxxing", submitted 27 Jul 2026).

- Setup: 100 LiveCodeBench problems, mini-swe-agent, 40 turns and 10 minutes per problem, five models (Qwen3.6-35B, Gemma-4-26B, GLM-5.2, GPT-5.5, Claude Sonnet 4.6), four languages, mixed-effects models controlling for difficulty.
- Output-token cost relative to Python (Java / Rust / OCaml): Gemma 0.85 (n.s.) / 1.07 (n.s.) / 1.44; Qwen 1.21 / 1.20 / 1.69; GLM 1.34 / 1.57 / 1.54; GPT-5.5 1.30 / 1.36 / 1.30; Sonnet 1.18 / 1.16 / 1.28.
- Accuracy is mostly unaffected; the exception is Gemma on OCaml (62% solved against 84% in Python). The two proprietary models solve, in Python / Java / Rust / OCaml: GPT-5.5 100 / 99 / 98 / 97%, Sonnet 4.6 92 / 96 / 96 / 95%. Rust is at the ceiling on these tasks.
- Median input tokens per trajectory, Python and Rust: GPT-5.5 4,770 and 5,927; Sonnet 9,707 and 11,214. Median turns to a first passing solution in Rust: 3 for GPT-5.5, 1 for Sonnet. Median total output per trajectory, for the three open models: 2,548 tokens in Python, 4,300 in Rust.
- The identity of the problem explains 73% to 97% of the variance in token cost, depending on the model.
- Final files are similar in size (median tokens: Python 190, Java 276, Rust 303, OCaml 272). The extra cost is process: repeated non-compiling solutions in the unfamiliar language (92% of Gemma's failed OCaml snapshots were compile errors), loops that re-emit identical code, revising solutions that already pass, distrusting the provided tests in favour of invented inputs, and prototyping in Python before translating.
- Limits stated: four languages, one scaffold, self-contained problems.

### 3.4 Languages unseen in training

[Annex H](H-Static-cost-targets-and-bootstrapping.md) §4 covers how models do in languages they have not seen, and [annex F](F-Tests-holes-and-constraints.md) §6 covers constrained decoding. Additions for a new general-purpose language:

- §3.3 is the best current estimate of the price of unfamiliarity for frontier models: about 1.3x output tokens at equal accuracy for a low-resource but real language (VERIFIED). A language absent from training should expect more before tooling helps (INFERRED).
- Zero's hex runs are the extreme case: correctness held, time tripled (VERIFIED, §1.5).
- Serving a version-matched reference from the tool is now common: `zero skills get`, `ailang prompt`, `ilo -ai`, `midad spec --json` (VERIFIED, §1.3 and §2). Only AILANG states that the served text is the one used in its evals.

---

## 4. Code as a database instead of text files

### 4.1 Unison

VERIFIED — https://www.unison-lang.org/learn/the-big-idea/, https://unison-lang.org/unison-1-0, https://www.unison-lang.org/docs/usage-topics/mcp-setup, https://unison-lang.org/docs/tooling/project-workflows/reviewing-prs, https://www.unison-lang.org/blog/introducing-contributions/, https://docsearch.algolia.com/mcp/docs/repo/unisonweb/unison (index of the repo docs).

- Identity: a 512-bit SHA3 hash of each definition's syntax tree after replacing argument names by positions and dependencies by their hashes. Names are metadata pointing at hashes.
- Claimed consequences: parse and typecheck results cached permanently; deterministic test results cached while dependencies are unchanged; instant renames; coexisting library versions; refactors as structured sessions that never leave the codebase broken and keep a to-do list.
- Storage: a SQLite database of binary objects. Editing happens in a text editor through scratch files that the codebase manager ingests; any definition renders back to text with current names.
- Collaboration without Git: own branches, merge and hosting (Unison Share) with its own pull requests ("contributions", Nov 2023; diffs and comments were pending at launch). Conflicts only when two people change the same definition.
- Maturity: 1.0 in Nov 2025; 139,811+ published definitions; C FFI still in progress.
- Agents: `ucm mcp`. Tools listed: `view-definitions`, `docs`, `typecheck-code`, `search-by-type`, `search-definitions-by-name`, `list-definition-dependencies`, `list-definition-dependents`, project and library listings, `lib-install`, two Share search tools. The docs say results improve with a dedicated prompt set.
- Cost conceded on their own page: the ecosystem of text-based tools is given up.

### 4.2 Zero's graph and Unison's codebase

| | Unison | Zero 0.3.x |
|---|---|---|
| Identity | Structural hash per definition, names excluded | One hash per package graph, node IDs inside |
| Edit unit | A definition as text, typechecked on ingest | Guarded node operations, later whole-function bodies |
| Stale-write guard | Not needed: definitions are immutable | Expected graph hash plus expected old value |
| Human review | Own hosting and review tool | Text projection in Git plus a drift check |
| Lifetime | 1.0 after years, current | Under six months, then replaced |

(Rows VERIFIED in §1.2 and §4.1; the comparison is INFERRED.)

### 4.3 Earlier attempts

- VERIFIED — https://blog.darklang.com/an-overdue-status-update/ (12 Mar 2024): Darklang dropped its browser-based structured editor and hosted-only canvases for a language server, a local CLI and a text parser. The editor was buggy, costly and about half the codebase; code-generation experiments in 2023 convinced the team the old setup would not fit.
- INFERRED (prior knowledge, not fetched): Smalltalk images and projectional editors (Lamdu, JetBrains MPS) stayed niche for the same reason: diff, merge, review, search and third-party tools assume text.

### 4.4 Evidence for and against a non-text source of truth

For (VERIFIED as claims by the projects): permanent caches of checking and tests, conflict-free renames, no reparsing, edits that cannot be syntactically invalid, stale writes rejected by hash.

Against:

- Zero re-admitted text edits four days after going graph-only (VERIFIED, §1.1).
- Unison needed its own version control, hosting, review tool, LSP and MCP server, and years to reach 1.0 (VERIFIED, §4.1).
- Darklang's editing surface was half its codebase (VERIFIED, §4.3).
- Most benefits come from content hashing and a semantic index, not from where the bytes live. A derived index over canonical text gets the caches, guards and queries (MoonBit `moon ide`, Zero 0.2, Serena) and keeps Git (INFERRED).
- A derived graph cannot drift from its source; Zero needed `verify-projection` because it had two editable representations (INFERRED).

---

## 5. Typed holes and type-directed search

- VERIFIED — https://downloads.haskell.org/ghc/latest/docs/users_guide/exts/typed_holes.html (GHC 9.14.2). A hole (`_` or `_name`) in an expression makes the compiler report the expected type, the relevant local bindings and the **valid hole fits**: in-scope bindings whose type fits. Defaults: at most 6 fits, ranked, with types. Refinement fits are off by default. Holes work on incomplete programs and can be deferred to warnings.
- VERIFIED — https://arxiv.org/abs/2409.00921 (Blinn et al., 2024, Hazel): giving a model the type and typing context of the hole it is filling, taken from the language server even when surrounding code has errors, improves completions; type definitions were the most effective context. The abstract gives no numbers.
- VERIFIED — https://hackage.haskell.org/package/hoogle-5.0.18.4/docs/README.md. Hoogle searches by name or by approximate type signature (`a -> a` finds `id`), combines both, filters by package, and runs locally from a generated database.
- Already shipped for agents: Unison's `search-by-type` MCP tool; AILANG's typed holes (VERIFIED, §4.1 and §2).
- INFERRED: a hole answer and a search by type are the same query against the same index. Bounding the answer as GHC does keeps replies small.

---

## 6. Takeaways for TRAMA (INFERRED)

### 6.1 Per ADR

**ADR-0001 (canonical text in Git, derived graph).**
- Zero tried both alternatives and gave no reason for leaving either; text survived every phase as the review surface. Unison shows store-first can work at the price of rebuilding version control, hosting and review. Keep 0001.
- Copy from Unison: a structural hash per definition (dependencies by hash, names left out) as the key for check, law and bench caches.
- Copy from Zero: every write carries the hash it was based on; a stale or ill-typed write changes nothing.
- State that the graph is never edited independently, so no drift check is needed.

**ADR-0002 (familiar syntax, braces, pipelines).**
- Supported by Ronacher. Pipelines also avoid runs of closing parentheses.
- ASCII operators only: glyphs cost several tokens each (APL 110 against J 70).
- Do not chase terseness beyond familiar syntax: the measured cost of an unfamiliar language is process, not file size, and the terse-syntax projects have no end-to-end data.
- Formatting is about a quarter of input tokens in brace languages: `view` can serve an unformatted projection and `put` should accept unformatted text.

**ADR-0003 (abbreviated writing, elaborated reading).**
- No surveyed project states this as a design. Ronacher and MoonBit pull the other way: explicit signatures, readable without tooling.
- Resolution to consider: make the **elaborated** form the canonical text in Git. The formatter writes inferred return types and effect rows into the file, the mechanism Ronacher sketches for effect markers. Writing stays short; raw file reads and diffs stay explicit.
- Short replies matter as much as short code (Zero's re-run), which supports applying fixes by identifier.

**ADR-0004 (value semantics, plans).**
- Nothing comparable in this survey (see annex C). Zero's size report with retention reasons and optimisation hints is the nearest precedent for a compiler explaining an optimisation outcome as data.
- Zero's measurements back the premise: the lower the level the model writes at, the more model time per edit (assembly 1.5x, hex 3.2x against C).

**ADR-0005 (inferred effects, failure effect, pinned tools).**
- Effects and capabilities are the most repeated idea: AILANG (rows in types, deny-by-default capabilities, tool policy), Zero (`World`, target facts), midad (per-program grants), Ronacher (declared needs propagated by the formatter).
- Tools pinned by interface hash were not found in any of them (absence not checked exhaustively).
- Implicit propagation of failures is the outlier: Zero (`raises` plus `check`), AILANG and KARN (`?`) mark every fallible call site, and Ronacher doubts checked-exception-style propagation. Mark fallible calls in the elaborated form, or revisit.
- Ronacher's explicit doubles for declared effects are a cheap model for testing effectful code.

**ADR-0006 (laws, differential oracle).**
- AILANG has both halves separately: contracts with counterexamples, and a reference evaluator as oracle for its fast VM. midad checks identical output across back ends. Unison caches test results by hash.
- Property-based laws as first-class nodes were not found elsewhere.
- Two behaviours from §3.3 belong in the ADR: distrust of provided tests (laws generate the inputs) and polishing after success (`put` must return an explicit terminal "all laws pass").

**ADR-0007 (five stateless MCP tools).**
- Unison ships 16 tools, AILANG about five, Zero none. Five is defensible.
- Add a dry-run to `put` (Unison's `typecheck-code` checks without storing).
- Keep the definition as the edit unit: Zero drifted from node-level operations to whole-function replacement within a week.
- Avoid lookups between edits (slower in 11 of 12 cases for Zero): each `put` reply should carry elaborated signatures, diagnostics with fixes and law results.
- Detect resubmission of identical rejected content by hash and answer differently; it is a documented stuck loop.
- Generate `trama://reference` from the compiler's own tables, version-matched, and use that exact text in the evals.
- Consider Zero's impact-based fix-safety ladder next to rustc's applicability levels.
- Holes: expected type, bindings in scope and at most six ranked fits, from the same index as `find` by type.

**ADR-0008 (implementation, back end).**
- Recurrent shape: a reference interpreter as oracle plus faster back ends with cross-back-end equality in CI (AILANG, midad, ilo). It matches ADR-0006.
- The only place Zero's hex beat C was the missing build step. Instant incremental check and run is where a new toolchain can show a measurable gain; rank it above peak code quality for the first back end.

**Evaluation plan (docs/eval).**
- Baseline: about 1.3x output tokens against Python for frontier models in an unfamiliar language at equal accuracy, before any tooling benefit.
- Measure whole trajectories (output and reasoning tokens, input tokens, turns, wall-clock) with a difficulty control; record the share of compile-error iterations and of edits made after first success.

### 6.2 Who already combines what

- AILANG: effects, capabilities, contracts, typed holes, MCP, teaching prompt, traces. Closest to ADRs 0005–0007; not performance-oriented.
- Unison: store, cached tests, search by type, MCP. The rejected alternative of ADR-0001 plus parts of 0006 and 0007.
- Zero 0.2–0.3: graph, guarded patches, fix plans, capabilities, skills. Closest to ADRs 0001 and 0007; abandoned.
- None combines a derived graph interface, abbreviated/elaborated forms, a separate plan layer and inferred effects with pinned tools.
- Read later, on 2026-12-22: Rattle and two languages named Blood, in [annex L](L-Rattle-and-the-two-Bloods.md).

### 6.3 Not verified

- Zero's official "Diagnostics And Repair" page (schema taken from community docs); what happened between 0.3.4 and the current `main`; the reasons for any pivot.
- AILANG's benchmark numbers and its "Known Limitations" page.
- MoonBit's sampler figures (in an image) and its 2026 agent tooling beyond `moon ide`.
- Jac's native back end and ownership claims (press only).
- Per-language figures of arXiv 2508.13666 (secondary).
- How Unison computes and shows diffs in contributions.

---

## Sources (primary, fetched this session)

- Zero: https://github.com/vercel-labs/zerolang (copy 2026-11-04); https://github.com/vercel-labs/zerolang/releases (copy 2026-10-08); https://cdn.jsdelivr.net/gh/vercel-labs/zerolang@main/README.md; https://cdn.jsdelivr.net/gh/vercel-labs/zerolang@v0.1.3/README.md; https://cdn.jsdelivr.net/gh/vercel-labs/zerolang@v0.3.4/README.md and, under the same tag, CHANGELOG.md, AGENTS.md, docs/articles/learn-zero.md, docs/articles/concepts/graph-architecture.md, docs/articles/concepts/compile-path.md; https://docsearch.algolia.com/mcp/docs/repo/vercel-labs/zerolang (copy 2026-11-14); https://zerolang.ai; https://zerolang.ai/llms.txt; https://zerolang.ai/docs/measurements
- MoonBit: https://www.moonbitlang.com/blog/moonbit-ai; https://www.moonbitlang.com/blog/ai-coding; https://docs.moonbitlang.com/en/stable/toolchain/moonide/index.html
- AILANG: https://ailang.sunholo.com/docs/why-ailang; https://ailang.sunholo.com/llms.txt; https://ailang.sunholo.com/docs/vision
- Jac: https://docs.jaseci.org/llms.txt; https://arxiv.org/abs/2405.08965
- midad: https://dev.to/elbayoumi/what-is-an-ai-native-language-3mi6
- ilo: https://docs.rs/crate/ilo/0.11.0/source/MANIFESTO.md; https://docs.rs/crate/ilo/0.11.3
- KARN: https://dev.to/gautamkishore/karn-language-agents-speak-2a0h
- Essays: https://lucumr.pocoo.org/2026/2/9/a-language-for-agents/; https://akitaonrails.com/en/2026/02/09/ai-agents-best-programming-language-for-llms/; https://martinalderson.com/posts/which-programming-languages-are-most-token-efficient/
- Papers: https://arxiv.org/abs/2508.13666; https://arxiv.org/abs/2607.22807 and https://arxiv.org/pdf/2607.22807; https://arxiv.org/abs/2409.00921
- Unison: https://www.unison-lang.org/learn/the-big-idea/; https://unison-lang.org/unison-1-0; https://www.unison-lang.org/docs/usage-topics/mcp-setup; https://unison-lang.org/docs/tooling/project-workflows/reviewing-prs; https://www.unison-lang.org/blog/introducing-contributions/; https://docsearch.algolia.com/mcp/docs/repo/unisonweb/unison
- Darklang: https://blog.darklang.com/an-overdue-status-update/
- Haskell: https://downloads.haskell.org/ghc/latest/docs/users_guide/exts/typed_holes.html; https://hackage.haskell.org/package/hoogle-5.0.18.4/docs/README.md

Secondary, fetched, tagged INFERRED where used: https://zerolang.pages.dev/docs/ (community docs: reference/program-graph, how-to/graph-patch-refactoring, guides/agent-integration, concepts/agent-native, cli/diagnostics); https://infoq.com/news/2026/08/vercel-ships-zero-ai; https://tollbit.theregister.com/a/5305110; https://blog.dlang.org/2026/08/10/language-plasticity-is-more-important-than-ever/
