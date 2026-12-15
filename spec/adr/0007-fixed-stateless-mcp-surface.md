# ADR-0007 — A fixed, stateless MCP surface of four tools

Date: 2026-12-13 · Status: working assumption · Decider: the creator · Based on: annex [B](../../docs/research/annexes/B-Code-Mode-MCP-and-sandboxed-execution.md) §1, §3 and §7; annex [A](../../docs/research/annexes/A-Languages-for-agents.md) §1.5, §3.3, §4.1 and §6.1; annex [G](../../docs/research/annexes/G-Edits-context-and-code-actions.md) §5 and §6.

## Context

- **Every tool definition costs context on every turn**, and hosts without deferred loading pay for all of them: in one published example 58 tools from five servers cost about 55,000 tokens before any work (annex B §2.2). Cloudflare's server for its whole API keeps a constant footprint with two tools, `search` and `execute` (annex B §1.2).
- **MCP `2026-07-28` has no sessions.** State between calls has to be an explicit handle (annex B §3.1).
- **The length of the answer dominates.** In Zero's re-run, halving the reply mattered more than the level of the language, and lookup tools made edits to machine code slower in 11 of 12 model and effort pairs (annex A §1.5; exploratory, and measured on that one kind of edit).
- **Models loop.** They re-emit identical code and keep polishing after success (annex A §3.3).
- Other language servers for agents: Unison ships 16 tools and AILANG about five; Zero had a command line only (annex A §6.1).

## Decision

1. **Four tools**: `trama_find`, `trama_view`, `trama_put`, `trama_run`. The set does not grow with the program or with the catalogue. Stage 1 serves one tool that checks and runs a text; the other three come with stage 2, and `trama_bench` with stage 4 (TRAMA-00).
2. **No sessions.** Each call is a function of the working tree and its arguments. Fix handles and draft handles are the only server-minted state, opaque and with a stated lifetime.
3. **Results are compact text.** No `outputSchema` and no `structuredContent`. The JSON shapes exist for programs and are emitted by the command line with `--json`. Measured on three answers of `trama_put`, the text takes 30% to 41% fewer tokens than compact JSON; a list of records is written as a table, which on eight records takes 18% fewer tokens than compact JSON (annex D §6).
4. **`trama_put` is a transaction over whole definitions**, guarded by the hash each one had when it was read, with a mode that checks without saving.
5. **Every answer is enough for the next step**: elaborated signatures, diagnostics with fixes, law results. No lookup is needed between two edits.
6. **Answers end.** `all laws pass` closes a change, and identical content sent again is answered `unchanged`.
7. **Fixes are applied by handle**, not by resending code, and **a change that was not saved leaves a draft handle**: the agent resends only the definitions it corrected.
8. **A hole returns the expected type and at most six ranked fits**, from the same index as a search by type (GHC's default; annex A §5).
9. **Approval goes through the protocol.** An interim `input_required` result with a form elicitation, a sealed `requestState`, and no argument through which the model could grant itself an effect. A client that cannot ask gets `needs_approval` (TRAMA-03 §5).
10. **The reference is generated from the compiler's tables**, holds the signatures of the prelude, is served by `trama_view` for the server's own version, and is the text used in the evaluation. Nothing a model needs is reachable only as a resource: many clients do not pass resources to the model.
11. **Budgets are checked mechanically** by `tools/check_repo.py`: instruction length, description length, name length, schema shape.

One deliberate departure from the specification: it says a tool that returns structured content should repeat it as text. TRAMA returns no structured content at all, so nothing is duplicated; a client that wants structure uses the command line or the core.

## Alternatives rejected

- **One tool per operation**, as in Unison's sixteen. Clear, and every definition is paid for on every turn.
- **Only `search` and `execute`**, with reading and writing as functions inside a script. The smallest footprint. Set aside for v0.1 because typed arguments and the hash guard are easier to get right as tools; left open in TRAMA-03 §7.
- **Operations on nodes of the tree** (Zero 0.3). Zero moved back to whole functions within a week.
- **Structured output with a schema.** If a client forwards both the text and the structure the model pays twice, and no page read says which clients do (annex B §3.6).
- **A language server first.** Agents do better with a few simple, compact actions than with a wide protocol (annex G §5.2).

## Consequences and risks

- **The text format is a contract.** It needs golden tests like any other output.
- **What each client forwards to the model is unverified.** It has to be tested per client before this is accepted.
- **Fix handles need storage with expiry** on the server.
- The fixed cost measured today is 1,265 tokens of definitions and 841 of instructions, with the `o200k_base` encoding (`tools/count_tokens.mjs`). It is an estimate; Claude's tokenizer gives other numbers.
- `requestState` alone bounds replay by its expiry and does not give single use (annex B §3.2); the nonce that gives it needs a store on the host.

## Amendments proposed by the second round

From annex [G](../../docs/research/annexes/G-Edits-context-and-code-actions.md) §5, §6 and §9 and annex [F](../../docs/research/annexes/F-Tests-holes-and-constraints.md) §8.6. None is in the v0.1 texts yet.

1. **Everything loaded at start is byte-identical for a version**: the tool list, the instructions and the reference, with a fixed order of tools and keys and nothing that varies by request or by graph. A changed tool definition invalidates a provider's cached prefix (annex G §6), so a tool list that grew with the catalogue would lose the cache each time it grew. The fixed surface already avoids this; `tools/check_repo.py` tests the form of the list and that no date is in it.
2. **A result that a client clears can be fetched again unchanged**, since a hash is a pointer that can be followed again. Fields that vary between runs, such as milliseconds, come last.
3. **`trama_view` on a namespace returns an outline**: signatures only, ordered by number of uses and then by name, cut at a fixed size, with a last line that says how many were left out and how to get them. A bounded window, a capped search and signatures before bodies each have a measured gain (annex G §5.2, §5.3). `body` is never cut, because a cut view cannot be the basis of an edit.
4. **`trama_find` and `trama_view` take `max_output_chars`**, as `trama_run` does.
5. **`trama_put.base` becomes a list of name and hash pairs**, so that the input schemas stay within what strict tool schemas accept ([ADR-0015](0015-a-reader-fitted-to-its-authors.md) decision 9).
6. **Operations and arguments proposed elsewhere** (`rewrite` and `replace` in ADR-0012; `use`, `replay` and `probe` in ADR-0013) are added to the four tools and add no tool; the definitions have to be measured again afterwards.
7. **Nothing follows the closing line.** Whatever does not block (a behaviour line, a warning) is printed before `all laws pass`, and the closing line counts it: `all laws pass, 1 note`. A note after the closing line would read as unfinished work.
