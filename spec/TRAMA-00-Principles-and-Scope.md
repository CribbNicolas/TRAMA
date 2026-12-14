# TRAMA-00 — Principles and scope

Revised: 2026-12-13 · Status: **proposed**. Authority: decisions of the creator. This document fixes what TRAMA is, what it is not, in which order its qualities are prioritised and what is still undecided. Nothing here is accepted until the creator accepts the ADRs it points to.

## What it is

TRAMA is a general-purpose typed language, and its toolchain, for programs that **AI agents write and people review**.

- The source of truth is canonical text in Git. Agents never edit files: they read and change the program through five MCP tools, over a typed graph derived from that text ([ADR-0001](adr/0001-canonical-text-and-derived-graph.md), [ADR-0007](adr/0007-fixed-stateless-mcp-surface.md)).
- An agent writes a short form in a familiar syntax; the formatter saves the elaborated text, with everything the compiler derived written out ([ADR-0002](adr/0002-familiar-single-pass-syntax.md), [ADR-0003](adr/0003-short-input-elaborated-canonical-text.md)).
- What a function computes is separate from how it runs. The logic has value semantics, with no pointers and no collector; a `plan` chooses layout, vectorisation and parallelism and cannot change a result ([ADR-0004](adr/0004-value-semantics-and-plans.md)).
- Effects are inferred and visible in every type. External MCP tools are typed functions pinned by a hash of their interface, so a script's type says what it can touch before it runs ([ADR-0005](adr/0005-inferred-effects-and-pinned-tools.md)).
- Properties (`law`) are part of the program, run on every change and cached by content hash ([ADR-0006](adr/0006-laws-as-part-of-the-program.md)).

The same language serves two uses: short scripts that call tools (the role TypeScript plays in today's Code Modes) and programs that have to be fast.

## What it is not

- **Not a language to write at a low level.** The agent writes the plain version; representation and execution strategy are a separate, checked layer. Zero tried the opposite extreme, programs written as machine code, and its own measurements have the same models taking 1.5 times longer per accepted edit in assembly than in C, and 3.2 times longer in hex (annex A §1.5; one day of exploratory runs, harness unpublished).
- **Not a terse or symbolic notation.** Familiar ASCII syntax comes before brevity. The measured cost of an unfamiliar language is in the process, not in the size of the files (annex A §3.3), and glyphs split into several tokens each (annex A §3.2).
- **Not a proof system.** Laws are tests with generated inputs. Solvers may come later for small algebraic facts only (annex C §5.3).
- **Not an ecosystem, yet.** v0.1 has no packages and no interface to C.
- **Not an agent framework.** TRAMA writes, runs and measures programs. The host owns the catalogue of tools, the policy and the conversation with the person.

## Priorities, in order

1. **Cost per solved task.** Tokens in and out, turns and wall-clock time, measured on whole trajectories ([docs/eval](../docs/eval/README.md)).
2. **Performance of the resulting program.** Measured, with the unplanned version as the reference.
3. **Determinism and verifiability.** The same inputs give the same result on any machine and under any plan; every claim the toolchain makes can be re-run.
4. **Safety by construction.** No ambient effects, pinned tools, bounded execution, approvals the model cannot give itself.
5. **A small core.** One way to do each thing, and a reference that fits in a context window.

When two priorities clash the lower number wins, and the decision is recorded in an ADR.

## Core and host

| TRAMA | Host (for example, a hub that curates MCP tools) |
|---|---|
| Grammar, parser, formatter, canonical text | Where a graph lives and who may write to it |
| Graph, hashing, resolution, transactions | Catalogue of external tools: curation, namespaces, effect scopes, pins |
| Types, effect inference, `try` marks | Policy for each effect scope: allowed, ask, denied |
| Laws: generation, shrinking, cache | The approval dialogue with the person |
| Plans: legality checks, differential oracle | Budgets: steps, time, output |
| Reference executor, later native back ends | Providers of each effect: clock, randomness, tool calls |
| Diagnostics with stable codes and fixes | Transport, authentication, hosting |
| The five MCP tools and the command line | The cost of each tool observed in real use |

## Stages

| Stage | What exists at the end | Decided by |
|---|---|---|
| 0. Specification | This repository: a grammar that parses its own examples, semantics, the MCP surface, the ADRs and the research behind them | The creator accepting or rejecting the ADRs |
| 1. Core for scripts | Parser, formatter, types and effects, a reference executor with a step budget, `find`, `view`, `put`, `run`, policy and approval. Usable as a Code Mode | [ADR-0008](adr/0008-implementation-and-back-end.md) |
| 2. Laws | Generators, shrinking, cache by hash, stored counterexamples | Stage 1 measured |
| 3. First native back end and `bench` | Representation directives, deterministic counters, reasons for missed optimisations | Stage 2 measured |
| 4. Reordering and tuning | `simd`, `par`, `approx`, a bounded search of plans | Stage 3 measured |

Each stage is measured with the evaluation suite before the next one starts. A stage that does not lower the cost per solved task against the baseline is a reason to stop and revisit the ADRs, not to continue.

## What the design rests on

- A non-text source of truth has been tried and abandoned. Zero moved from canonical text to a binary graph and re-admitted text edits four days later; Unison made a store work at the price of building its own version control, hosting and review (annex A §1.1, §4).
- A less familiar language costs frontier models about 1.3 times the output tokens of Python at equal accuracy (measured on OCaml), and the extra is spent on repeated compile failures, identical re-emissions and polishing after success (annex A §3.3). A language absent from training should expect more. The surface is designed against those three behaviours.
- Effects and capabilities are the idea most agent-oriented languages share. Tools pinned by a hash of their interface were found in none of the projects surveyed, and nothing in MCP pins a tool definition (annex A §6.1, annex B §4.3).
- Every system that promises a result-preserving schedule gets there by restricting what a program can observe (annex C §2.4). TRAMA states the promise by class and says which level applied.
- In the studies found, a condensed profile helped a model more than a bare timing, and the compiler's reason for a missed vectorisation turned failed attempts into successful ones (annex C §6).

No surveyed project combines a derived graph interface, short input with elaborated text, a separate plan layer and inferred effects with pinned tools (annex A §6.2). The pieces exist separately; the integration is the risk.

## Decisions the creator has to make

1. The order of priorities 1 and 2. KEDO puts performance first.
2. Each ADR from 0001 to 0007: accept, reject or change.
3. [ADR-0008](adr/0008-implementation-and-back-end.md), which is open: implementation language, first executor, and how a script pauses.
4. The three syntax questions that most affect what models write: derived parts of a signature, `try` as a derived mark, and shadowing (TRAMA-01 §12).
5. Whether stage 1 is built as the execution layer of a tool hub from the start. It decides how much of the right column above is specified here.
6. Each proposal of the second round, [ADR-0009](adr/0009-provenance-of-tool-data.md) to [ADR-0016](adr/0016-other-languages-and-a-public-corpus.md). They extend the first eight and none of them is in the v0.1 texts yet; each lists the changes it would make. [The second round](../docs/research/02-Second-round.md) §9 proposes an order.
7. The terms under which the conformance corpus is published (ADR-0016 decision 3). The repository is under the Apache License 2.0.
