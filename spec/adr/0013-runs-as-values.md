# ADR-0013 — Runs as values: kept bindings, replay, probes and concurrent reads

Date: 2026-12-14 · Status: proposed · Decider: the creator · Based on: annex [B](../../docs/research/annexes/B-Code-Mode-MCP-and-sandboxed-execution.md) §1.4, §2.1, §2.2 and §5.3; annex [G](../../docs/research/annexes/G-Edits-context-and-code-actions.md) §3, §4, §7 and §9 (d); [second round](../../docs/research/02-Second-round.md) §4.

**Scope: parked.** TRAMA is a language. This record designs part of a host for scripts that call external tools: who curates the tools, what a person approves, where state is kept. That is a separate project, and nothing here is built or decided in this repository. It is kept as the record of what the language would need from such a host, and of what review found. It returns with scripts over tools (TRAMA-00, stage 3).

## Context

A model debugs a script by running it again. In v0.1 each `trama_run` starts from nothing, and four costs follow.

- **A corrected script repeats every call the failed one made.** The latency and the price are paid twice, and a write that already happened happens again. Cloudflare's durable runtime avoids this for approvals by recording results and replaying them, and asks the author to keep everything non-deterministic inside wrappers and to avoid concurrent calls (annex B §1.4). Every replay system surveyed puts that discipline on the programmer (annex B §5.3).
- **Data the model does not need to read still crosses its context** whenever one script produces it and the next one uses it. Keeping intermediate results in the execution environment is the main saving reported for code execution with MCP (annex B §2.1). Across 17 models, actions written as code reached a success rate up to 20% higher than actions written as JSON or text, with the gain on tasks that chain several tools (annex G §3), and the vendors' own interpreters now keep state between calls (annex G §4.1).
- **Kept state has a known failure.** In a study of 863,878 notebooks, 4% reproduced their stored results and 36% had cells run out of order (annex G §4.2). The hazard is a kernel that later code can change.
- **Tool calls run one after another** unless the author writes the concurrency. A planner that issues independent calls in parallel reported latency up to 3.7 times lower than a sequential loop (Kim et al., 2024). In today's Code Modes the model writes `Promise.all` or `asyncio.gather` itself, and Cloudflare's replay forbids it where a pause is possible (annex B §1.4).
- **Looking at an intermediate value costs an edit**: add a print, run, read, remove the print.

TRAMA has the properties that make these cheap. A script is a pure function of the results of its effects (TRAMA-02 §4.4); every effect result passes through the host; values are immutable; and the scope of each tool says whether it reads or writes.

## Decision

1. **Every run has a short identifier**, shown on the first line of the answer (`run r7`). It is minted by the server, bound to the principal, and expires like a fix handle. It is never part of a program.
2. **The top-level bindings of a run are kept as an immutable snapshot**, up to the point of a failure when the run fails, which is the case that needs them most. The answer lists each one with its type and size and shows none of them. Each kept binding keeps the set of sources it came from ([ADR-0009](0009-provenance-of-tool-data.md) decision 2), so a later script that takes it with `use` cannot launder it. `trama_run` takes `use`, a run identifier: the bindings of that run are then in scope under their own names, read-only, as if they were parameters of the script. An answer that was cut says which binding holds the rest.
3. **The host journals every effect result of a run**: each tool call under its pin and its arguments in canonical form, with a count for repeats, and each reading of `clock` and `rand`.
4. **`trama_run` takes `replay`**, a run identifier. Reads are matched by tool, pin and arguments. **A write is matched by where it was made**: its call site and the key of the iteration it ran in, so that a corrected script whose message text changed does not send again the writes that were delivered. Where a tool accepts an idempotency key, the catalogue says so and the same identity is passed as the key. Each journal entry is used at most once; everything else runs live.
   - Replay is never implicit. A replayed read is as old as its journal, and a replayed write is skipped; both are right after fixing a script and wrong when the effect is wanted again.
   - Before anything runs, the answer of a dry run lists the journalled writes that the new script would not match (`r7 already made slack.post x11`), and running needs approval of that list.
   - Approval is asked as if every call were live: which calls replay is known only while running. A tool whose pin changed is never replayed.
5. **`trama_run` takes `probe`**, the name of a definition. The answer adds, for the first call of that definition in the run, the value of each binding and each pipeline stage, each cut to a line. A failed law carries a probe handle for its counterexample.
6. **Reads run concurrently without being asked.** Calls whose scope is marked as reading in the catalogue are issued together when none uses another's result and no write lies between them in program order, up to a limit set by the host. Bindings, failures and the journal follow program order, so the result is the one a sequential run gives. A `map` over a list with one read per element is the common case.
7. **Within one run, a read repeated with the same arguments returns the first answer.** A script sees one consistent picture.
8. **A journal can become a law.** `trama_put` takes `{op: "law_from_run", run, name}`. The saved law replays the journal into the same code and requires the same result and the same writes with the same arguments. The journal stays out of Git unless it is exported on purpose, because it holds tool data.

```text
run r8  replayed github.issues x1, github.comments x20; live slack.post x1
Nat ! {github.read, slack.write, fail ToolError}
ok 20
used 2210 steps, 140 ms
kept issues : [Issue] (20), stale : [Issue] (3)
```

## Spec changes if accepted

- TRAMA-03 §3.4: arguments `use`, `replay` and `probe`; the `run` and `kept` lines; the wording of a cut answer. §3.3: the `law_from_run` operation. §4.3: run identifiers and probe handles follow the lifetime rules of fix handles and are bound to the principal that received them.
- TRAMA-02 §4.4: the journal, the rule for concurrent reads, the rule for repeated reads. §5: the catalogue marks each scope as reading or writing. §6: laws over a journal.
- ADR-0007 decision 2: run identifiers join fix handles as server-minted state, kept in the same store as the graph.
- ADR-0005: its risk "effectful code is hard to test" is answered by decision 8.
- Order: decisions 1 and 2 come with scripts over tools (stage 3), because the evaluation compares TRAMA with Code Modes that keep state, and decision 5 needs only the reference evaluator. Decisions 3 and 4 share the journal that pausing needs ([ADR-0008](0008-implementation-and-back-end.md)). **Decisions 6, 7 and 8 are postponed**: concurrent reads make a catalogue mark safety-critical for a saving that has not been measured, and a law made from a journal cannot be reviewed while the journal stays out of Git.

## Alternatives rejected

- **A live interpreter session**, as notebooks and the vendors' code tools have. Later code can change earlier state, which is the notebook failure.
- **Naming a run inside the code** (`r7.issues`). A script would carry a handle that means nothing tomorrow; as an argument, the script stays an ordinary script and each use costs no extra tokens.
- **Implicit reuse of any identical call.** It saves an argument and returns stale reads.
- **A journal keyed by sequence number.** An edited script diverges at its first change; a key made of pin, arguments and occurrence still matches the calls that did not change.
- **`async`, `await` and a combinator for concurrency.** It is what TypeScript and Python need. Here the effect scope already says which calls commute.
- **Concurrent writes.** Their order is observable.
- **A debugger protocol.** A probe is one argument on a tool that exists.

## Consequences and risks

- **The reading mark in the catalogue becomes a safety property.** A tool marked as reading that writes would be reordered and repeated. The mark is set at curation, never taken from the server's hint (ADR-0005).
- **Kept values and journals hold tool data at rest.** They are untrusted, possibly sensitive, authorised on every call, and kept for as long as the host's policy says.
- **A script that changed early can reach a different state** than the journal expects. Matching by content keeps that safe, and the answer shows what ran live.
- **Concurrency meets rate limits.** The host's limit applies per server.
- **Probes and kept values bring data that came from tools** towards the model. They follow the rules of [ADR-0009](0009-provenance-of-tool-data.md).
- **The server is stateless between requests only because the store holds snapshots and journals.** A deployment with several servers has to share that store.

## Prior work, and what is added here

- Replay of recorded results: Cloudflare's durable runtime, Temporal, Restate and Golem (annex B §5.3); record and replay of HTTP interactions with explicit modes, and cut-point replay for agents (annex G §7.2). Added: no wrappers and no rule for the author, since the language already routes every effect through the host.
- Implicit concurrency for reads with a request cache: Haxl (Marlow et al., 2014), where concurrency is implicit in applicative composition. Added: the same property derived from effect scopes, in a strict language with no special composition.
- Parallel tool calls planned as a graph: LLMCompiler (Kim et al., 2024).
- State kept in the execution environment: annex B §2.1 and annex G §3 and §4.
- Full references for the two papers named here are in the [second round](../../docs/research/02-Second-round.md) source list.
