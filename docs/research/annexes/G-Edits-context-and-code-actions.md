# Research G — Editing, reading and running code as an agent: where the tokens go

Date: 2026-12-14. Target: TRAMA, a general-purpose, performance-oriented language whose primary author is an AI agent.
Claims are tagged **VERIFIED** (primary source fetched this session, URL given) or **INFERRED** (reasoning / secondary sources / prior knowledge).

Scope: evidence for and against six ideas: (a) a `replace` edit inside one definition; (b) typed rewrite rules as an edit; (c) budgeted views; (d) runs as values, with replay of recorded tool responses; (e) change reports for the reviewer; (f) outputs designed for prompt caching. Not redone: token cost of syntax and the "Tokenmaxxing" study ([annex A](A-Languages-for-agents.md) §3); Cloudflare's Code Mode, "Code execution with MCP", MCP `2026-07-28`, client limits, sandboxes and durable execution ([annex B](B-Code-Mode-MCP-and-sandboxed-execution.md)); result formats ([annex D](D-NERD-and-token-measurements.md) §6).

Conventions: `[n]` is an entry of the numbered source list at the end, which carries the URL; "VERIFIED [n]" means that page was fetched today. "Abstract-level" means only the abstract page was read. Most pages arrived as stored copies. Figures were read by an automated reader, which cannot read charts: check a number at its source before it enters an ADR. A vendor's post is primary for what the vendor says, not for whether it holds.

---

## 1. Edit formats and their measured effect

### 1.1 Aider: one model, several formats

- VERIFIED [1]. Formats: `whole` (each changed file returned in full), `diff` (search/replace blocks), `diff-fenced` (the same, for Gemini models that miss the fencing), `udiff` (a simplified unified diff), and `editor-diff` / `editor-whole` for the second model of a pair. Aider sets a default per model.
- VERIFIED [2]. 2023, 133 Exercism Python exercises: formats sent through function calls did worse than plain-text whole files for every model; GPT-3.5 often put the whole file on both sides of a search/replace block; for GPT-4, `whole` and `diff` were comparable and `whole` cost more. Caveat stated: the API is not deterministic, and runs were not repeated enough to average that out.
- VERIFIED [4]. 2024, same exercises, five runs per pair: four models all scored lower returning code inside JSON than inside a Markdown fence, and strict schemas did not help. The scores are in charts only. Reasons offered: escaping, and distraction (Sonnet made no syntax errors either way and still lost points).
- VERIFIED [3]. 89 refactoring tasks built to provoke elision, judged by sanity checks the page calls not rigorous: GPT-4 Turbo scored 20% with search/replace blocks and 61% with unified diffs, and tasks with placeholder comments fell from 12 to 4. Without the instruction to write "high level" hunks (a whole function or block, not single lines) edit errors rose 30–50%; without flexible patch application they rose ninefold on the Exercism set.
- VERIFIED [5]. Architect and editor (2024): one model describes the change, a second writes the edit. o1-preview scored 79.7% alone and 85.0% with an editor writing whole files. With DeepSeek as editor, whole against diff gave 85.0 / 80.5 under o1-preview, 78.9 / 78.9 under Claude 3.5 Sonnet and 73.7 / 74.4 under GPT-4o. Cost named: two requests, and whole-file output probably too slow for interactive use.
- VERIFIED [6] (copy of 2026-12-13; page last updated 2025-11-20). Polyglot leaderboard, 225 exercises in six languages: the share of responses in a well-formed edit format runs from 64.4% to 100% across models; the top row, `gpt-5 (high)`, is 88.0% correct with 91.6% well-formed. Weaker models are run with `whole`.

### 1.2 The contracts vendors ship

| Tool | Contract | On a miss | Source |
|---|---|---|---|
| Anthropic text editor, `text_editor_20250728` | `str_replace` with `old_str` and `new_str`: exact match, whitespace included, at one place. Also `view` with a range, `create`, `insert`. The schema is built into the model and costs 745 or 974 input tokens | The sample code returns an error for zero matches and for several | VERIFIED [7] |
| Claude Code `Edit` | The same, plus `replace_all`. The file must have been read, and a truncated read does not count. A file changed since the read is edited only if the string still matches once | A longer string, or read again | VERIFIED [9] |
| OpenAI `apply_patch` | `create_file`, `update_file`, `delete_file`, each with a V4A diff: no line numbers, three lines of context on each side, `@@` lines naming a class or function to tell repeats apart | The caller's harness applies the patch and answers `failed` with a message | VERIFIED [10][11] |

- VERIFIED [8]. The string-replace editor comes from the agent that reached 49% on SWE-bench Verified with Claude 3.5 Sonnet: replace only when the text occurs exactly once, otherwise return an error; absolute paths, because the model got relative ones wrong. The post concludes that "much more attention should go into designing tool interfaces for models".
- VERIFIED [11]. OpenAI says its models were trained on V4A, and that two other formats did well in its tests: search/replace blocks and a pseudo-XML pair of old and new code. What they share: no line numbers, and both the exact old code and the new code between clear delimiters. No failure rates are published [10].

### 1.3 A second model that applies the edit

- VERIFIED [12] (2024-05-14). Cursor's main model sketches a change and a fine-tuned Llama-3-70b rewrites the whole file at about 1,000 tokens per second with speculative decoding. Reasons given for rewriting: "Diffs force the model to think in fewer tokens", whole files are more common in training data than diffs, and line numbers are hard to emit. Search/replace hunks were tried; at that date only Claude Opus wrote them accurately in Cursor's tests. Evaluation: about 450 edits of files under 400 lines, graded by a model the authors say may favour its own family. Files up to 2,500 lines were future work.
- VERIFIED [13] that Morph's page states 10,500 tokens per second and 98% accuracy for the same step. It gives no method.
- INFERRED: an apply model exists because files are long. It adds a step that can be wrong, and TRAMA's unit is short.

### 1.4 Benchmarks of instructed editing

- **CanItEdit** (VERIFIED [14], abstract and PDF): 105 hand-written Python tasks with hidden tests, each with a detailed and a terse instruction. Models return the whole edited program (mean 92 lines), which the authors list as a limitation. GPT-4 pass@1: 63.3 detailed, 52.0 terse.
- **EDIT-Bench** (VERIFIED [15], abstract-level): 540 problems from real use; one of 40 models scores above 60%; the context supplied (highlighted code, cursor position) moves success by up to 11%.
- **Diff-XYZ** (VERIFIED [16]): 1,000 real commits in five languages, files of 40 to 1,000 lines; tasks: apply a diff, reverse it, generate it. Generating search/replace beat unified diff for the stronger models (exact match 0.95 against 0.81 for GPT-4.1, 0.94 against 0.82 for Claude 4 Sonnet, 0.68 against 0.23 for Qwen2.5-Coder-32B) and collapsed for GPT-4.1-nano (0.07 against 0.50). Left without a description of the format, GPT-4.1 tended to emit V4A. No result is broken down by file or edit size. Limits stated: non-reasoning models, greedy decoding, no tools.
- **Copy-as-Decode** (VERIFIED [17]; one author, preprint): on 97 oracle-written edits, mean output was 274 tokens for full regeneration, 68 for a unified diff and 48 for search/replace; search/replace failed to round-trip in 11 of the 97 because its search text occurred more than once. Edits addressed by line range fell from 100% to 15% exact match when an endpoint was off by one.
- **"The harness problem"** (VERIFIED [18]; self-reported, own harness): 180 synthetic bug fixes in React files, 16 models, 3 runs. Each line is served with a short content hash and an edit cites hashes, not text. The author reports the patch format failing in 50.7% of attempts for Grok 4 and 46.2% for GLM-4.7, and Grok Code Fast 1 rising from 6.7% to 68.3% with hashed lines.

### 1.5 Failure modes

| Failure | Reported by | Remedy in the source |
|---|---|---|
| Anchor not found: whitespace, a reworded line | every exact-replace tool [7][9] | Error and retry; flexible matching (nine times more errors without it [3]) |
| Anchor not unique | 11 of 97 oracle edits [17] | Ask for more context; `replace_all` [9] |
| Blocks out of order, wrong delimiters | Cline [19] | Apply in any order, accept several delimiters: edit success up by over 10% on average, absolute rates not given |
| Elision ("rest unchanged") | [3], [12] | A different format; whole-function hunks |
| Line arithmetic | [12], [17], [11] | No line numbers, or content hashes [18] |
| Code escaped inside JSON | [2], [4] | Plain text |
| Stale base | [9] | Read before edit; match again |
| A failed edit derails the run | SWE-agent (§5.2) | A guard that rejects the edit and shows both versions |

VERIFIED at the sources named in each row.

### 1.6 Whole unit or partial edit, as a function of size

- No fetched source reports accuracy by file or edit size (VERIFIED for [16]; INFERRED for the rest from what was read).
- The indirect evidence (VERIFIED [2][3][5][12]): GPT-4 did as well with whole files as with diffs on small exercises, at higher cost; an editor writing whole files beat one writing diffs under o1-preview and was within a point under two other architects; Cursor trusted full rewrites only under 400 lines; hunks that cover a whole function cut edit errors. Zero moved from node edits to whole functions within a week and found that the length of the reply mattered more than the level of the language (annex A §1.1, §1.5).
- INFERRED: models edit a whole small unit most reliably. A partial edit pays when the unit is large next to the change, and its price is the anchor failures of §1.5, one round trip each.

---

## 2. Codemods and semantic patches

### 2.1 Rule tools

| Tool | A rule is | Types | Checks meaning | Source |
|---|---|---|---|---|
| Coccinelle (SmPL) | A patch with `-` and `+` lines and declared metavariables; `...` matches along control-flow paths | Inference inside one file | No, on purpose: only well-formedness, so that bug fixes can be written | VERIFIED [20] |
| Comby | A template matched by one generic parser that knows balanced delimiters, strings and comments; 44 languages | — | — | VERIFIED [21] |
| ast-grep | The code itself with `$VAR` holes, on tree-sitter trees; `--rewrite`, YAML rules | Not stated | — | VERIFIED [22] |
| GritQL | A snippet in backticks with `$metavariables`, `=>` and `where`; tree-sitter | Not stated | — | VERIFIED [24] |
| Semgrep `fix:` | Replacement text using the rule's metavariables, or `fix-regex` | — | Not stated; `--dryrun` previews | VERIFIED [25] |
| jscodeshift | An imperative transform over the tree; recast keeps the formatting | Not stated | No; dry run and test helpers | VERIFIED [28] |
| OpenRewrite | A recipe over a tree that carries types and formatting | Yes: its example is telling which logging library a call belongs to | Not stated | VERIFIED [27] |
| Refaster | Before and after templates in plain, compilable Java | INFERRED yes | — | VERIFIED [26], abstract-level |
| Rerast (archived 2024) | A Rust function whose parameters are typed placeholders and whose body is `replace!(a => b)` | Yes: a placeholder matches only its type; the code must compile before and after | No | VERIFIED [31] |
| Retrie | An equation in Haskell; also taken from `RULES`, from function definitions (fold, unfold) and from type synonyms | Not stated; respects scope, avoids capture | No | VERIFIED [30] |
| GHC `RULES` | `forall` variables and `lhs = rhs` | Both sides type-checked, same type | No: "the responsibility is entirely the programmer's!"; termination and confluence unchecked too | VERIFIED [29] |
| HLint hints | `lhs` / `rhs` pairs in YAML | None, by design | No; the README lists how a hint can change strictness or defaulting | VERIFIED [32] |

- VERIFIED [20]. Coccinelle was built for *collateral evolutions*: the changes callers need after an API changes. Over 6,000 Linux commits used it by v4.15, and 59 semantic patches live in the kernel tree. The authors credit a notation that looks like a patch, no need for a build, and speed (a full kernel run takes under an hour for all but one rule).
- INFERRED: a rule is written in a new notation (SmPL, GritQL, YAML), as code over a tree (jscodeshift), or in the language itself with holes (Refaster, Rerast, Retrie, `RULES`). Only the third asks the author to learn nothing. Several tools type-check a rule; none checks that it keeps the meaning.

### 2.2 Large migrations done with models

| Who | What | Deterministic part | Model part | Reported |
|---|---|---|---|---|
| Google, VERIFIED [34][35] | 32-bit to 64-bit IDs in Ads (over 500M lines, tens of thousands of locations); JUnit 3 to 4 (5,359 files in 3 months); Joda to `java.time` | Finding locations (code search, Kythe, scripts, AST filters); build and tests; AST diffing to catch unwanted changes | The edits, and a repair pass after a failed build | 80% of landed modifications written by the model in the ID migration, time about halved by the engineers' estimate; about 87% of generated JUnit code committed unchanged |
| Google, VERIFIED [36], abstract-level | 39 migrations, 3 developers, 12 months | Location discovery | The edits | 74.45% of 595 changes and 69.46% of 93,574 edits by the model |
| Slack, VERIFIED [37] | Over 15,000 Enzyme tests to React Testing Library | A codemod alone converted about 45% | A model alone 40–60%; with the codemod's partial output and the rendered DOM in the prompt, about 80% on selected files | 22% of developer time saved, counting tests that pass; quality judged on nine files |
| Airbnb, VERIFIED [38] | About 3,500 test files, same migration | None described; Jest, lint and the type checker gate each step | Everything, as a per-file state machine with retries; prompts of 40,000 to 100,000 tokens | 75% of files in 4 hours, 97% after 4 days of prompt tuning, the rest by hand; 6 weeks against an estimate of 1.5 years |
| Amazon, VERIFIED [39][40] | Java 8 and 11 to 17, tens of thousands of applications | Not described | "Generative AI-powered agent": plan, dependencies, deprecated calls, build, tests | Over 4,500 developer-years saved by its own estimate; 79% of generated reviews applied unchanged |

- VERIFIED [34]. It is an experience report with no comparison. The authors write that prompting alone is enough only for the simplest migrations; humans reverted some model changes; and in the JUnit migration review capacity was the limit, so generation was throttled.
- The share that was mechanical is stated only by Slack (VERIFIED [37]). At Google and Airbnb the deterministic work is locating and validating, not rewriting (INFERRED from [34][38]).

### 2.3 Models writing the rule, not the edits

- VERIFIED [41], abstract-level: Cummins et al. have the model write a transform from a few examples, with execution feedback. On 16 Python transformations the transforms were fully precise for 7 and less imprecise than direct rewriting for the rest. Their argument: a transform can be inspected, and running it is cheaper than a model per site.
- VERIFIED [42], abstract-level: CodePlan derives a multi-step plan of edits from dependency and may-impact analysis; on changes spanning 2 to 97 files, 5 of 6 repositories passed validity checks against none for baselines without the plan.
- VERIFIED [23]: ast-grep's own guidance is that a model hallucinates rules unless given the full documentation, needs a loop that tests a rule against an example, and may ignore an installed skill: "Discovered is not the same as preferred."

---

## 3. Code as the action

- **CodeAct** (VERIFIED [43], abstract and PDF; ICML 2024): Python in an interpreter against JSON or text calls, 17 models, no demonstrations. On single calls (API-Bank) the result is mixed: code is best for 8 models, JSON for 5, all closed, including `gpt-4-1106-preview` (82.7 against 76.7). On M3ToolEval, 82 hand-made tasks that need several tools over at most 10 turns, the same model reaches 74.4% with code, 52.4% with JSON and 53.7% with text, in 5.5 turns against 7.7; code is best for 12 of 17 models. The best open model reaches 13.4%. The impact statement notes a model describing a variable's contents without printing it.
- **smolagents** (VERIFIED [44][45]): the default agent writes Python. Reasons given: composition, keeping objects in variables, generality, training data. It cites CodeAct; its own comparison is a chart. The same guide says that when a fixed workflow covers the cases, one should code it and use no agent.
- **Anthropic, late 2025** (VERIFIED [46][47][48]). Annex B §2.2 has the figures for tool search and programmatic tool calling; they read the same today. Added here: *tool use examples* (`input_examples`, one to five per tool) raised accuracy on complex parameters from 72% to 90% in internal tests. The documentation now reports both signs for programmatic calling: on two search benchmarks, 11% better results with 24% fewer input tokens; on a 75-tool benchmark, about 38% fewer billed input tokens at equal accuracy; on τ²-bench, where turns hold one or two sequential calls, equal scores at about 8% more cost. Results of calls made from code are neither added to context nor billed as tokens. Tools reached through the MCP connector, and `strict` tools, cannot be called this way. Results arrive as strings that may contain code, and the page says to validate them.
- INFERRED: three sources agree. Code wins when a task chains calls and ties or loses on single calls. `trama_run` is the first case and the other four tools the second.

---

## 4. State between calls, and what a full context costs

### 4.1 Interpreter state in vendor tools

| Tool | What persists | Lifetime | Source |
|---|---|---|---|
| Anthropic code execution | Files, in a container reused by id; interpreter state from version `code_execution_20260120` | Checkpointed after about 5 idle minutes, restorable for 30 days | VERIFIED [47][48] |
| OpenAI Code Interpreter | Files, and in-memory objects until expiry | Expires after 20 idle minutes and cannot be revived; the docs say to treat it as ephemeral | VERIFIED [49] |
| Gemini code execution | Not stated | 30 seconds per run, up to 5 regenerations after an error | VERIFIED [50] |

### 4.2 Hidden state: the notebook evidence

VERIFIED [51]: of 863,878 Python notebooks from GitHub with an unambiguous execution order, 24.11% ran without error and 4.03% reproduced their stored results; 36.36% had cells run out of order; 14.53% of executions failed with `NameError`. Missing dependencies were the largest cause (29.23%). INFERRED: the hazard is a mutable kernel whose state depends on the order of past cells, not persistence as such.

### 4.3 Quality as the context fills

- VERIFIED [52], abstract-level: on multi-document question answering and key-value retrieval, accuracy is highest when the relevant item is at the start or end of the input and drops in the middle, also for long-context models.
- VERIFIED [53] (Chroma, which sells a retrieval database): 18 models. With the task fixed and only irrelevant input growing, accuracy fell; one distractor already hurt; on LongMemEval, focused inputs of about 300 tokens beat full ones of about 113,000 for every family. Caveats stated: length is not fully separated from difficulty, and no mechanism is offered.
- VERIFIED [54], abstract-level: on SWE-bench Verified an agent harness resolved up to 31% (GPT-5-nano, 100 samples) with successful runs under 20,000–30,000 tokens; given the relevant files in one 64,000-token prompt, models resolved 0–7%, with invented diffs, wrong files and malformed patch headers.

### 4.4 Vendor guidance

- VERIFIED [55]: treat context as a finite attention budget; return token-efficient results; keep identifiers (paths, queries, links) and load data when needed. Trade-off named: exploring at run time is slower than retrieval computed in advance.
- VERIFIED [56][57]: clearing stale tool results improved an internal agentic-search evaluation by 29% (39% with a memory tool) and cut tokens by 84% in a 100-turn evaluation. The strategy triggers at 100,000 input tokens by default and keeps the last three tool uses. **Clearing invalidates the cached prefix**, which is why a minimum amount to clear can be set.
- VERIFIED [58] (vendor essay, no measurements): input outweighs output about 100 to 1 in the author's agent; compression should be restorable: drop the content, keep the URL or path.

---

## 5. Repository maps and retrieval

### 5.1 Aider's repository map

VERIFIED [59][60][61]. The map lists files with the signatures of their most referenced symbols. tree-sitter tag queries extract definitions and references; files are nodes, an edge runs from a referencing file to the defining one, and `nx.pagerank` ranks them. The weights are hand-set constants (×10 for identifiers named in the chat, ×50 for edges from files in the chat, ×0.1 for names starting with `_`), with the chat's files as the personalisation vector. A binary search over the number of ranked entries fits the output to `--map-tokens` (default 1,024, times 8 when no file is in the chat), within 15%. Neither page measures what the map buys, and the ranking depends on the state of the conversation.

### 5.2 SWE-agent's interface ablations

VERIFIED [62], abstract and PDF.

- Principles: simple actions, compact actions, feedback that is informative and concise, guard rails.
- SWE-bench Lite with GPT-4 Turbo, 18.0% resolved by the full system. Removing the linter that rejects an edit with a syntax error and shows both versions costs 3.0 points; having no edit command, 7.7. A viewer showing the whole file instead of a 100-line window costs 5.3, and a 30-line window 3.7. Search that steps through results one by one, instead of a list capped at 50 that otherwise asks for a narrower query, costs 6.0. Keeping the full history instead of the last five observations costs 3.0.
- 51.7% of trajectories had at least one failed edit. An edit attempt eventually succeeded 90.5% of the time, and 57.2% once one had failed.
- Limits stated: designed on GPT-4 Turbo from a small set of examples; two models studied in depth.

### 5.3 Agentless

VERIFIED [63], abstract and PDF. No agent loop: narrow from a tree listing of the repository to files, then to a *skeleton* of each file (signatures and headers only), then to edit locations; repair in search/replace form, chosen over whole files as cheaper and less open to hallucination; 40 candidate patches filtered by tests and a vote. 32.00% on SWE-bench Lite at $0.70 an issue with GPT-4o. The skeleton step contained the right element in 58.33% of cases for $0.02, against 53.67% for $0.15 with full files. File localisation: prompting over the tree 78.67%, embeddings about 70%, both 81.67%. Caveats stated: possible leakage, one benchmark.

### 5.4 Search by the agent, or an index

- VERIFIED [55]: Claude Code loads `CLAUDE.md` up front and finds files with glob and grep at run time, which avoids stale indexes.
- VERIFIED [64] (vendor, own benchmark, no sample sizes): adding Cursor's trained semantic search to grep raised accuracy on its retrieval benchmark by 12.5% on average, 6.5% to 23.5% by model; in an A/B test code retention rose 0.3%, and 2.6% on codebases over 1,000 files.
- VERIFIED [65] (opinion, no data): Cline builds no index because chunks split related code, indexes go stale and embeddings are a second copy of the code.
- INFERRED: the dispute concerns indexes of text. An index derived from typed definitions and addressed by hash is exact and cannot be stale in that sense; [63] and [64] both show an index and exploration working better together.

### 5.5 Tool output

VERIFIED [66]: a `response_format` switch gave 72 tokens in concise form against 206 in detailed form in the post's example; large results should be paginated, filtered and truncated with defaults; a truncation or error message should say what to do next; readable names instead of opaque ids reduced hallucination, though ids are needed to chain calls.

---

## 6. Prompt caching

| | Anthropic [67][68] | OpenAI [69] | Google, Gemini API [70][71] |
|---|---|---|---|
| How | Up to 4 `cache_control` breakpoints, or one automatic marker; prefix order tools, system, messages | Automatic; `prompt_cache_key` steers routing | Implicit by default from 2.5 on; explicit cache objects on 2.5 and 3 models only |
| Read | 0.1× input; 0.05× or 0.025× on the newest models | 0.1× from GPT-5.6 on, 0.05× on several later models | A "reduced rate"; no percentage on the page |
| Write | 1.25× for 5 minutes, 2× for 1 hour | 1.25× for 30 minutes, 2.5× for 12 hours, from GPT-5.6 on | Explicit caches pay storage by tokens and duration |
| Minimum | 512 to 4,096 tokens, by model | 1,024 | 2,048 or 4,096, by model |
| Lifetime | 5 minutes refreshed on use, or 1 hour | 30 minutes or 12 hours; earlier models 5–10 idle minutes | Explicit TTL defaults to 1 hour |
| Match | Identical prefix up to the breakpoint | Exact rendered prefix | Prefix; common content first |

VERIFIED at the pages named in the header row.

- VERIFIED [67][68]: changing any tool definition invalidates tools, system and messages together; toggling web search or citations invalidates system and messages; changing `tool_choice` or adding an image invalidates messages. Deferred tools stay outside the prefix and arrive as `tool_reference` blocks, so discovering one keeps the cache. A troubleshooting note warns that JSON key order which varies between requests breaks hits.
- VERIFIED [69]: keep definitions, their order and schemas stable; restrict with `tool_choice` or `allowed_tools` and do not remove tools.
- VERIFIED [58] (no measurements): cache hit rate as the first metric of an agent; no timestamp at the head of the prompt; append-only history; deterministic serialisation; mask tools, do not remove them.

---

## 7. Incremental computation and replay

### 7.1 Recomputing only what changed

- VERIFIED [72]: *Build Systems à la Carte* splits a build system into a scheduler and a rebuilder. Rebuilders: a dirty bit; *verifying traces* (hashes of the dependencies seen last time); *constructive traces* (the result is stored too, so it can come from a shared cache: Bazel); *deep constructive traces* (keyed on terminal inputs only: Nix, Buck; no early cutoff, deterministic tasks required). *Early cutoff*: when a rebuilt task gives the same result, its dependents are not rebuilt. A volatile task, such as a random number, cannot be cached. Dependencies are either known before running or discovered while running.
- VERIFIED [73]: Salsa keeps, per derived function, the value, its dependencies and the revision of its last change; a re-run that yields an equal value is backdated, which is early cutoff; durability levels let a change to volatile inputs skip results that depend only on stable ones.
- VERIFIED [74]: Kladov compares per-file indexes merged into one (needs fully qualified names), headers, and queries. He argues that laziness, not incrementality, makes an IDE fast, and reports a cache bug caused by a non-deterministic macro.
- VERIFIED [75]: Skip, a Facebook research language (2015–2018), lets a function be memoised only when the type system proves it free of side effects; the runtime invalidates.
- VERIFIED [76]: Bazel's remote cache is an action cache plus a content-addressed store. The page warns that undeclared inputs (tools outside the workspace, environment) give two different actions one hash.

### 7.2 Recording and replaying effects

- VERIFIED [77][78]: VCR records HTTP interactions into a cassette and replays them, matching requests on configurable attributes. vcrpy's modes: `once` (default; a new request against an existing cassette is an error), `new_episodes` (replay known, record new), `none` (replay only), `all` (always live). Cassettes can be re-recorded on an interval.
- VERIFIED [79]: rr records what a process receives from the kernel plus the few non-deterministic CPU effects, and replays the identical execution; at most 1.2× slowdown on Firefox tests; one core.
- VERIFIED [80][81][82]: FoundationDB runs a whole cluster in one deterministic single-threaded process with simulated network, disks and failures; TigerBeetle runs its real code under injected faults at 1,000× speed on 1,024 cores; Antithesis makes the whole environment deterministic, so every bug reproduces and any event can start a new timeline.
- VERIFIED [83], abstract-level: Chronicle records an agent's model and tool calls as immutable records; *cut-point replay* serves a chosen subset from the record and runs the rest live against new code. Full replay was bit-identical over 20 repetitions; the evaluation is 6 recorded incidents with simulated model calls.
- Cloudflare's runtime replays by sequence number and ends with a divergence error when a pass differs (annex B §1.4).
- INFERRED: each system records the non-deterministic inputs at one boundary and re-runs deterministic code. In TRAMA that boundary is the effect row (ADR-0005).

---

## 8. What the reviewer is given

- VERIFIED [34]: review capacity bounded Google's JUnit migration (§2.2), and AST diffing is named as a way to catch unwanted changes.
- VERIFIED [84], abstract-level: of 567 pull requests written with Claude Code in 157 projects, 83.8% were merged; 54.9% of those went in unmodified, and the rest needed human changes, mostly bug fixes, documentation and project conventions.
- VERIFIED [85], abstract-level: across 18,256 pull requests with generated descriptions, review took less time and merging was more likely; the figures are not in the abstract, and the study is observational.
- VERIFIED [86]: cargo-semver-checks derives breaking API changes from compiler-produced type data with a stated goal of no false positives, and says it misses some.
- Not found: a study that compares reviewing an agent's change with a semantic report against reviewing a plain diff.

---

## 9. Takeaways for TRAMA (INFERRED)

**(a) `replace` edit: adapt.** *For:* it is the contract models know best (§1.2), the cheapest in output tokens and the best-generated format for strong models (§1.4). *Against:* its failures are anchors, each a round trip; weak models collapse on it; whole small units are edited at least as reliably (§1.6), and ADR-0001 already makes the unit small. *Smallest version:* an operation of `trama_put`, `{op: "replace", name, old, new}`, not a sixth tool. `old` must occur once inside that one definition. Compare token sequences, not bytes: indentation means nothing (ADR-0002) and the formatter has no options, so the whitespace class of §1.5 disappears. The `base` hash covers staleness, and the result is type-checked in the same transaction. A miss answers with the number of matches and the nearest candidates. No line numbers and no per-line hashes. The whole definition stays the default; the length above which `replace` wins is `saved output tokens > miss rate × cost of a round trip`, to be measured. Drop any apply model.

**(b) Typed rewrite rules: adopt, narrowly; the signature change is the case.** *For:* one statement instead of every broken caller resent whole (T8002 asks for that today); deterministic and reviewable; the lineage runs from collateral evolutions to equations in the language (§2.1); writing the transform beat rewriting each site in the one study found (§2.3). *Against:* a rule alone covered 45% at Slack, and the migrations that reached 80–97% used a model per site (§2.2); models are not fluent in rule notations; no tool checks meaning. *Design:* (1) a pattern is a TRAMA expression with named holes, and `?name` is already a token (TRAMA-01 §2); (2) match on the resolved graph, names by hash and holes typed, which Rerast and OpenRewrite need a compiler for; (3) a rule between pure expressions is **a law with a direction**: generate inputs for the holes, test `lhs == rhs` before applying, and report `tested`, the word plans use (ADR-0004, ADR-0006). After a signature change the old definition is still addressable by hash, so "old call equals new call" can be tested too; (4) one pass, outermost first, no fixpoint; (5) one transaction, `check_only` lists the sites, and sites the rule misses stay in the T8002 list. *Smallest version:* `{op: "rewrite", from, to, in?}`, expressions only, pure only.

**(c) Budgeted views: adapt.** *For:* a bounded window, capped search and signatures before bodies each have a measured gain (§5.2, §5.3), and focused input beats long input (§4.3). *Against:* too small a window also hurts (−3.7 points at 30 lines); Aider's ranking is unmeasured and depends on the conversation, which a stateless, deterministic surface cannot (ADR-0007); a truncated view cannot be the basis of an edit [9]; a budget in tokens depends on the tokenizer (annex D). *Smallest version:* budgets belong to the server. `trama_view` on a namespace returns an outline, signatures only, ordered by number of uses in the graph and then by name, cut at a fixed cap, with a last line saying how many were left out and which call returns them. `sig`, `body`, `full` stay as the ladder. One optional `max_output_chars` on `find` and `view`, as `run` has. `body` is never cut.

**(d) Runs as values: adopt handles now, replay with ADR-0008.** *For handles:* vendors now keep interpreter state (§4.1); intermediate data kept out of context is the measured gain of code actions (§3); identifiers loaded on demand are the published guidance (§4.4). *Against:* notebooks (§4.2). So a handle is an immutable snapshot of named values, never a live kernel: later scripts read it and cannot change it, which value semantics gives for free. The answer lists each binding with its type and size, so the model does not guess contents (§3). It is new server-minted state (ADR-0007 has only fix handles): opaque, expiring, authorised on every call, and it holds tool results at rest, which are untrusted and may be sensitive, so retention is the host's policy (ADR-0005). Hashes are not part of programs (TRAMA-01 §2), so the handle is an argument of `trama_run`. *Replay, for:* ADR-0008 needs the journal anyway, and since effects are the only non-determinism, replay is exact (§7.2). Key each record by content (tool pin, canonical arguments, occurrence), as an action cache does, so an edited script still hits; a sequence number diverges. *Against:* a replayed read is stale by definition (a volatile task, §7.1), and a replayed write is skipped, which is right after a fix and wrong if the effect was wanted again. So replay is asked for explicitly, in vcrpy's vocabulary; the answer counts replayed and live calls per tool; only live calls need approval; a changed pin never replays.

**(e) Change reports: adopt, outside the MCP surface.** *For:* review is the bottleneck, and close to half of merged agent changes needed human edits (§8); a deterministic report from type data is practical [86]; the graph already holds signatures, effect rows and law results, and a rename is exact because the hash ignores names; it costs the model nothing. *Against:* no measured gain was found, and a report lends false confidence when laws are weak (annex C §5.2). *Smallest version:* `trama report <base>..<head>` on the command line: definitions added, removed, renamed and changed; signature and effect differences, a new effect scope first; laws with result, seed and discard rate, and what did not run; plans with their class. Derived on demand, never stored (ADR-0001).

**(f) Prompt caching: adopt as a rule and a test.** ADR-0007 already fixes the definitions and the order of results. Add: (1) `tools/list`, the instructions and the reference are byte-identical for a version, with a fixed order of tools and keys and nothing that varies by request or by graph (no namespace list, no counts, no dates), checked by `tools/check_repo.py`; (2) a description never carries state, and anything added later arrives as a deferred tool; (3) a result that a client clears (§4.4) can be fetched again byte-identical, since `@hash` is a restorable pointer: keep volatile fields such as milliseconds last, and out of anything compared; (4) the fixed cost in TRAMA-03 §2 is above the minimum cacheable size of some current models and below that of others (§6), and the client, not TRAMA, places breakpoints.

**Across the six.** Three operations in `trama_put` and two arguments in `trama_run` keep the five tools at five; re-measure the definitions afterwards. Add to `docs/eval`: `replace` misses and their round trips, sites rewritten by rule against resent by hand, tokens per lookup, cache-read share of input, replayed against live calls. Order: (f) and (c) are rules on what exists; (a) is one operation; then (d) handles, (b), (e) with laws, and replay with ADR-0008.

---

## Not verified

- Scores that exist only in charts: Aider's 2023 results and JSON against Markdown [2][4], smolagents' comparison [45], the tool evaluations of [66].
- Refaster's documentation (the page came back empty; type-aware matching is prior knowledge); Scalafix's syntactic and semantic rules (only the landing page was readable); rust-analyzer's structural search and replace; Comby's template syntax; Elm's enforced versioning.
- What share of Amazon's upgrades fixed recipes did, and whether OpenRewrite is used: not on [39][40].
- "30% fewer steps" for code agents, often attributed to smolagents: on neither page. CodeAct says up to 30% fewer actions.
- Averages in [18] (its table was hard to read; only per-model figures are used). [16] gives slightly different unified-diff figures in two tables. Effect sizes of [85]. Full texts of [15], [36], [41], [42], [52], [54], [83], [84].
- Venues not shown on the pages read: [14], [51], [62], [63].
- Discounts for OpenAI models before GPT-5.6 and for Gemini; whether Gemini caches tools explicitly.
- How each MCP client serialises tool lists and where it puts cache breakpoints.
- VCR's default matchers; rr's mechanism beyond its site and abstract; how TigerBeetle reproduces a run.
- No source was found for: edit accuracy as a function of definition size; the benefit of Aider's map; a controlled study of semantic change reports.

---

## Sources (primary, fetched this session)

"n.a." = author not stated on the page.

**Edit formats**
- Aider (n.a.). [1] *Edit formats*, https://aider.chat/docs/more/edit-formats.html ; [2] benchmark page on edit formats (2023), https://aider.chat/docs/benchmarks.html ; [3] *Unified diffs make GPT-4 Turbo 3X less lazy*, https://aider.chat/docs/unified-diffs.html ; [4] post on code returned in JSON (2024-08-14), https://aider.chat/2024/08/14/code-in-json.html ; [5] post on the architect and editor split (2024-09-26), https://aider.chat/2024/09/26/architect.html ; [6] polyglot leaderboard, https://aider.chat/docs/leaderboards/
- Anthropic (n.a.). [7] *Text editor tool*, Claude Platform docs, https://platform.claude.com/docs/en/agents-and-tools/tool-use/text-editor-tool ; [9] *Tools reference*, Claude Code docs, https://code.claude.com/docs/en/tools-reference.md
- [8] Anthropic Engineering; written by Erik Schluntz (2025-01-06). Post on the SWE-bench Verified agent for Claude 3.5 Sonnet. https://www.anthropic.com/engineering/swe-bench-sonnet
- OpenAI (n.a.). [10] *Apply patch* guide, https://developers.openai.com/api/docs/guides/tools-apply-patch ; [11] GPT-4.1 prompting guide, https://developers.openai.com/cookbook/examples/gpt4-1_prompting_guide
- [12] Aman Sanger (2024). *instant apply*. Cursor blog. https://cursor.com/blog/instant-apply
- [13] Morph (n.a.). Documentation home. https://docs.morphllm.com/
- [14] Federico Cassano, Luisa Li, Akul Sethi, Noah Shinn, Abby Brennan-Jones, Jacob Ginesin, Edward Berman, George Chakhnashvili, Anton Lozhkov, Carolyn Jane Anderson, Arjun Guha (2023; v6 2024). *Can It Edit? Evaluating the Ability of Large Language Models to Follow Code Editing Instructions*. https://arxiv.org/abs/2312.12450
- [15] Wayne Chi, Valerie Chen, Ryan Shar, Aditya Mittal, Jenny Liang, Wei-Lin Chiang, Anastasios Nikolas Angelopoulos, Ion Stoica, Graham Neubig, Ameet Talwalkar, Chris Donahue (2025). *EDIT-Bench: Evaluating LLM Abilities to Perform Real-World Instructed Code Edits*. https://arxiv.org/abs/2511.04486
- [16] Evgeniy Glukhov, Michele Conti, Egor Bogomolov, Yaroslav Golubev, Alexander Bezzubov (2025). *Diff-XYZ: A Benchmark for Evaluating Diff Understanding*. Workshop "Deep Learning for Code in the Agentic Era". https://arxiv.org/html/2510.12487v2
- [17] Ziyang Liu (undated; cites 2026 sources). *Copy-as-Decode: Grammar-Constrained Parallel Prefill for LLM Editing*. https://arxiv.org/pdf/2604.18170
- [18] Can Bölük (2026-02-12). *We improved 15 LLMs at coding in one afternoon. Only the harness changed.* https://stencil.so/blog/the-harness-problem
- Nick Baumann, Cline blog. [19] *Improving Diff Edits by 10%* (2025-06-24), https://cline.bot/blog/improving-diff-edits-by-10 ; [65] *Why Cline Doesn't Index Your Codebase (And Why That's a Good Thing)* (2025-05-27), https://cline.bot/blog/why-cline-doesnt-index-your-codebase-and-why-thats-a-good-thing

**Codemods and migrations**
- [20] Julia Lawall, Gilles Muller (2018). *Coccinelle: 10 Years of Automated Evolution in the Linux Kernel*. USENIX ATC 18, 601–614. https://www.usenix.org/conference/atc18/presentation/lawall
- Project pages (n.a.). [21] Comby, https://comby.dev/docs/overview ; [22] ast-grep, https://ast-grep.github.io/guide/introduction.html ; [23] *Using ast-grep with AI Tools*, https://ast-grep.github.io/advanced/prompting.html ; [24] GritQL, https://github.com/biomejs/gritql ; [25] Semgrep, rule-defined fixes, https://docs.semgrep.dev/writing-rules/rule-defined-fix ; [27] OpenRewrite, *Lossless Semantic Trees*, https://docs.openrewrite.org/concepts-and-explanations/lossless-semantic-trees ; [28] jscodeshift, https://github.com/facebook/jscodeshift ; [29] GHC User's Guide, rewrite rules, https://downloads.haskell.org/ghc/latest/docs/users_guide/exts/rewrite_rules.html ; [30] Retrie, https://github.com/facebookincubator/retrie ; [31] Rerast, https://github.com/google/rerast ; [32] HLint, https://github.com/ndmitchell/hlint
- [26] Louis Wasserman (2013). *Scalable, Example-Based Refactorings with Refaster*. Workshop on Refactoring Tools. https://research.google/pubs/scalable-example-based-refactorings-with-refaster/
- [34] Stoyan Nikolov, Daniele Codecasa, Anna Sjovall, Maxim Tabachnyk, Satish Chandra, Siddharth Taneja, Celal Ziftci (2025). *How is Google using AI for internal code migrations?* https://arxiv.org/abs/2501.06972
- [35] Stoyan Nikolov, Siddharth Taneja (2024-07-18). *Accelerating code migrations with AI*. Google Research blog. https://research.google/blog/accelerating-code-migrations-with-ai/
- [36] Celal Ziftci, Stoyan Nikolov, Anna Sjövall, Bo Kim, Daniele Codecasa, Max Kim (2025). *Migrating Code At Scale With LLMs At Google*. https://arxiv.org/abs/2504.09691
- [37] Sergii Gorbachov (2024-05-22). *Balancing Old Tricks with New Feats: AI-Powered Conversion From Enzyme to React Testing Library at Slack*. https://slack.engineering/balancing-old-tricks-with-new-feats-ai-powered-conversion-from-enzyme-to-react-testing-library/
- [38] Charles Covey-Brandt (2025-03-13). *Accelerating large-scale test migration with LLMs*. The Airbnb Tech Blog. https://medium.com/airbnb-engineering/accelerating-large-scale-test-migration-with-llms-9565c208023b
- AWS DevOps & Developer Productivity Blog. [39] Aytul Arisoy Cholkar (2024-08-01), *Amazon Q Developer just reached a $260 million dollar milestone*, https://aws.amazon.com/blogs/devops/amazon-q-developer-just-reached-a-260-million-dollar-milestone ; [40] Jonathan Vogel, Yiyi Guo (2024-10-03), *Accelerate application upgrades with Amazon Q Developer agent for code transformation*, https://aws.amazon.com/blogs/devops/accelerate-application-upgrades-with-amazon-q-developer-agent-for-code-transformation
- [41] Chris Cummins, Volker Seeker, Jordi Armengol-Estapé, Aram H. Markosyan, Gabriel Synnaeve, Hugh Leather (2024). *Don't Transform the Code, Code the Transforms: Towards Precise Code Rewriting using LLMs*. https://arxiv.org/abs/2410.08806
- [42] Ramakrishna Bairi, Atharv Sonwane, Aditya Kanade, Vageesh D C, Arun Iyer, Suresh Parthasarathy, Sriram Rajamani, B. Ashok, Shashank Shet (2023). *CodePlan: Repository-level Coding using LLMs and Planning*. https://arxiv.org/abs/2309.12499

**Code actions, state and context**
- [43] Xingyao Wang, Yangyi Chen, Lifan Yuan, Yizhe Zhang, Yunzhu Li, Hao Peng, Heng Ji (2024). *Executable Code Actions Elicit Better LLM Agents*. ICML 2024. https://arxiv.org/abs/2402.01030
- Hugging Face. [44] smolagents guide to agents (n.a.), https://huggingface.co/docs/smolagents/conceptual_guides/intro_agents ; [45] Aymeric Roucher, merve, Thomas Wolf (2024-12-31), smolagents launch post, https://huggingface.co/blog/smolagents
- Anthropic. [46] Bin Wu and contributors (2025-11-24), post on advanced tool use, https://www.anthropic.com/engineering/advanced-tool-use ; [47] *Programmatic tool calling* (n.a.), https://platform.claude.com/docs/en/agents-and-tools/tool-use/programmatic-tool-calling ; [48] *Code execution tool* (n.a.), https://platform.claude.com/docs/en/agents-and-tools/tool-use/code-execution-tool ; [55] Prithvi Rajasekaran, Ethan Dixon, Carly Ryan, Jeremy Hadfield (2025-09-29), *Effective context engineering for AI agents*, https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents ; [56] article on context editing and the memory tool (n.a., 2025-09-29), https://claude.com/resources/articles/context-management ; [57] *Context editing* (n.a.), https://platform.claude.com/docs/en/build-with-claude/context-editing ; [66] Ken A. and contributors (2025-09-11), post on writing tools for agents, https://www.anthropic.com/engineering/writing-tools-for-agents
- [49] OpenAI (n.a.). *Code Interpreter* guide. https://developers.openai.com/api/docs/guides/tools-code-interpreter
- [50] Google (n.a.). Gemini API, code execution. https://ai.google.dev/gemini-api/docs/code-execution
- [51] João Felipe Pimentel, Leonardo Murta, Vanessa Braganholo, Juliana Freire (2019). *A Large-scale Study about Quality and Reproducibility of Jupyter Notebooks*. https://leomurta.github.io/papers/pimentel2019a.pdf
- [52] Nelson F. Liu, Kevin Lin, John Hewitt, Ashwin Paranjape, Michele Bevilacqua, Fabio Petroni, Percy Liang (2023). *Lost in the Middle: How Language Models Use Long Contexts*. TACL. https://arxiv.org/abs/2307.03172
- [53] Kelly Hong, Anton Troynikov, Jeff Huber (2025-07-14). *Context Rot: How Increasing Input Tokens Impacts LLM Performance*. Chroma Technical Report. https://www.trychroma.com/research/context-rot
- [54] Ravi Raju, Mengmeng Ji, Shubhangi Upasani, Bo Li, Urmish Thakker (2026). *The Limits of Long-Context Reasoning in Automated Bug Fixing*. https://arxiv.org/abs/2602.16069
- [58] Yichao 'Peak' Ji (2025-07-18). *Context Engineering for AI Agents: Lessons from Building Manus*. https://manus.im/blog/Context-Engineering-for-AI-Agents-Lessons-from-Building-Manus

**Repository maps and retrieval**
- Aider (n.a.). [59] *Repository map*, https://aider.chat/docs/repomap.html ; [60] post on the tree-sitter map (2023-10-22), https://aider.chat/2023/10/22/repomap.html ; [61] source file `aider/repomap.py`, https://github.com/Aider-AI/aider/blob/main/aider/repomap.py
- [62] John Yang, Carlos E. Jimenez, Alexander Wettig, Kilian Lieret, Shunyu Yao, Karthik Narasimhan, Ofir Press (2024). *SWE-agent: Agent-Computer Interfaces Enable Automated Software Engineering*. https://arxiv.org/abs/2405.15793
- [63] Chunqiu Steven Xia, Yinlin Deng, Soren Dunn, Lingming Zhang (2024). *Agentless: Demystifying LLM-based Software Engineering Agents*. https://arxiv.org/abs/2407.01489
- [64] Stefan Heule, Emily Jia, Naman Jain (2025-11-06). *Improving agent with semantic search*. Cursor blog. https://cursor.com/blog/semsearch

**Prompt caching** (documentation, n.a.)
- [67] Anthropic, *Prompt caching*, https://platform.claude.com/docs/en/build-with-claude/prompt-caching ; [68] Anthropic, *Tool use with prompt caching*, https://platform.claude.com/docs/en/agents-and-tools/tool-use/tool-use-with-prompt-caching ; [69] OpenAI, *Prompt caching*, https://developers.openai.com/api/docs/guides/prompt-caching ; [70] Google, Gemini API caching, https://ai.google.dev/gemini-api/docs/caching ; [71] the same for `generateContent`, https://ai.google.dev/gemini-api/docs/generate-content/caching

**Incremental computation and replay**
- [72] Andrey Mokhov, Neil Mitchell, Simon Peyton Jones (2018). *Build Systems à la Carte*. ICFP 2018. https://www.microsoft.com/en-us/research/publication/build-systems-la-carte/
- [74] Aleksey Kladov (2020-07-20). *Three Architectures for a Responsive IDE*. rust-analyzer blog. https://rust-analyzer.github.io/blog/2020/07/20/three-architectures-for-responsive-ide.html
- [79] Robert O'Callahan, Chris Jones, Nathan Froyd, Kyle Huey, Albert Noll, Nimrod Partush (2017). *Engineering Record And Replay For Deployability: Extended Technical Report*. https://arxiv.org/abs/1705.05937 ; project site https://rr-project.org/
- [83] Tisha Chawla, Susheem Koul (2026). *Chronicle: Cut-Point Replay for Regression Testing of LLM Agents*. https://arxiv.org/abs/2609.20625
- Project pages (n.a.). [73] Salsa, algorithm reference, https://salsa-rs.github.io/salsa/reference/algorithm.html ; [75] Skip, https://github.com/skiplang/skip ; [76] Bazel, *Remote caching*, https://bazel.build/remote/caching ; [77] VCR, https://github.com/vcr/vcr ; [78] vcrpy, usage, https://vcrpy.readthedocs.io/en/latest/usage.html ; [80] FoundationDB, simulation and testing, https://apple.github.io/foundationdb/testing.html ; [81] TigerBeetle, safety, https://docs.tigerbeetle.com/concepts/safety/ ; [82] Antithesis, how it works, https://antithesis.com/docs/introduction/how_antithesis_works/

**Review**
- [84] Miku Watanabe, Hao Li, Yutaro Kashiwa, Brittany Reid, Hajimu Iida, Ahmed E. Hassan (2025). *On the Use of Agentic Coding: An Empirical Study of Pull Requests on GitHub*. https://arxiv.org/abs/2509.14745
- [85] Tao Xiao, Hideaki Hata, Christoph Treude, Kenichi Matsumoto (2024). *Generative AI for Pull Request Descriptions: Adoption, Impact, and Developer Interventions*. https://arxiv.org/abs/2402.08967
- [86] cargo-semver-checks (n.a.). README. https://github.com/obi1kenobi/cargo-semver-checks
