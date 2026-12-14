# TRAMA-00 — Principles and scope

Revised: 2026-12-14 · Status: **proposed**. Authority: decisions of the creator. This document fixes what TRAMA is, what it is not, in which order its qualities are prioritised and what is still undecided. Nothing here is accepted until the creator accepts the ADRs it points to.

## The three pillars

Set by the creator. Every decision in this repository is judged against them, and a proposal that serves none of them does not belong here.

1. **Less time to a solution.** A model solves a problem sooner writing TRAMA than writing an existing language. Time is what the model spends thinking and writing: reasoning, output and the turns in between. What the toolchain spends translating or compiling TRAMA does not count.
2. **Significantly fewer tokens.** Input and output together, over the whole task.
3. **Code of a high standard.** The program that results is fast, and its quality is that of careful engineering.

The pillars are the goal. The decision rule of [docs/eval](../docs/eval/README.md) is the gate that says whether to keep going towards it.

## What it is

TRAMA is a general-purpose typed language, and its toolchain, for programs that **AI agents write and people review**.

- The source of truth is canonical text in Git. Agents read and change the program through a small fixed set of MCP tools, over a typed graph derived from that text; a file edited by hand or by another tool is brought back to canonical form by one command ([ADR-0001](adr/0001-canonical-text-and-derived-graph.md), [ADR-0007](adr/0007-fixed-stateless-mcp-surface.md)).
- An agent writes a short form in a familiar syntax; the formatter saves the elaborated text, with everything the compiler derived written out ([ADR-0002](adr/0002-familiar-single-pass-syntax.md), [ADR-0003](adr/0003-short-input-elaborated-canonical-text.md)).
- What a function computes is separate from how it runs. The logic has value semantics, with no pointers and no collector. From stage 3 on, a `plan` chooses layout, vectorisation and parallelism and cannot change a result ([ADR-0004](adr/0004-value-semantics-and-plans.md)).
- Effects are inferred and visible in every type. External MCP tools are typed functions pinned by a hash of their interface, so a script's type says what it can touch before it runs ([ADR-0005](adr/0005-inferred-effects-and-pinned-tools.md)).
- Properties (`law`) are part of the program, run on every change and cached by content hash ([ADR-0006](adr/0006-laws-as-part-of-the-program.md)).

The language is meant for two uses: short scripts that call tools (the role TypeScript plays in today's Code Modes) and programs that have to be fast. They are built in that order, and the second is not started until the first has been measured: a script does not need speed and a fast kernel does not need approvals, so nothing in stages 1 and 2 may depend on stage 3.

## The thesis, and how it can fail

TRAMA rests on one claim that can be tested: **an agent solves tasks at a lower total cost, with the same success, when it writes TRAMA through TRAMA's tools than when it writes a language it already knows through the same tools.** The second half matters. Most of what has been measured so far is a property of the tools and of their answers, not of the notation (annex D §11), and a new language starts with a measured handicap: frontier models spend about 1.3 times the output tokens of Python in a less familiar language at equal accuracy (annex A §3.3).

So the first things built are the ones that can refute the claim cheaply ([docs/eval](../docs/eval/README.md)): a census of what models write on a first attempt, which needs little more than the parser that exists today, and a comparison against a control arm that gives the same tools and the same answers over a checked subset of an existing language. That control is not a second stack: the guarantees are defined on a core, and the subset and TRAMA's notation are two surfaces over it ([ADR-0018](adr/0018-one-core-two-surfaces.md)).

**Why the notation might win** is stated before anything is measured: shorter text where code travels as an argument; fewer programs that run and are wrong, because overflow, failure and mutation each mean one thing; signatures whose derived parts the formatter writes; a native place for laws and, later, plans. No document claims that the notation makes scripts cheaper by itself: on scripts the test is that it is not worse, and the gain is expected on definitions with laws. If TRAMA does not beat that arm, nothing more is built on the language as it is: its foundations are reviewed with the measurements in hand, and the tools and the checks, which do not depend on the notation, continue. The project advances as each step shows that what it does works, and adds no complexity ahead of a good result.

## What changes with the models, and what does not

The language is designed for models that keep changing, so it separates what is improving fast from what is not (annex [I](../docs/research/annexes/I-What-models-improve-at-and-what-they-do-not.md)).

- **Improving fast**: the length of task an agent finishes, most of all where the result can be verified; the price of a fixed ability; well-formed code in a known language.
- **Flat or slow**: judgment where nothing checks the answer; reliability per step, which multiplies over a long task; reporting success that did not happen; invented names; tests that cannot fail; insecure handling of text that will be interpreted.

Four rules follow, and each is about the language itself:

1. **Turn judgment into verification.** Every property the checker establishes moves work from the slow curve to the fast one, and takes it out of what the model has to think about (pillar 1).
2. **Look for the tokens where they are.** Fewer tokens is a pillar, and most of them are not in the spelling of a line: they are in failed attempts, in turns, in text read again and in the reference. A significant saving comes from programs that need fewer lines because the language says more per line, from code that is right the first time, and from reading signatures where a body would otherwise be read. A few tokens shaved off a keyword are the smallest term, and the one that loses value fastest as prices fall.
3. **Permanent problems get semantics; passing problems get diagnostics.** A weakness that is flat is answered by what programs mean (a closed world of names, values without aliasing, failures in types). A weakness that is shrinking is answered in the reader and the reference, where the answer can be removed.
4. **New meaning, known spelling.** The budget for novelty goes to semantics. A construct is spelled the way models already write it, unless that spelling would silently mean something else.

## What it is not

- **Not a language to write at a low level.** The agent writes the plain version; representation and execution strategy are a separate, checked layer. Zero tried the opposite extreme, programs written as machine code, and its own measurements have the same models taking 1.5 times longer per accepted edit in assembly than in C, and 3.2 times longer in hex (annex A §1.5; one day of exploratory runs, harness unpublished).
- **Not a terse or symbolic notation.** Familiar ASCII syntax comes before brevity. The measured cost of an unfamiliar language is in the process, not in the size of the files (annex A §3.3), and glyphs split into several tokens each (annex A §3.2).
- **Not a proof system.** Laws are tests with generated inputs. Solvers may come later for small algebraic facts only (annex C §5.3).
- **Not an ecosystem, yet.** v0.1 has no packages and no interface to C.
- **Not an agent framework.** TRAMA writes, runs and measures programs. The host owns the catalogue of tools, the policy and the conversation with the person.

## Priorities, in order

1. **Time and tokens per solved task** (pillars 1 and 2). The model's time thinking and writing, and tokens in and out, measured on whole trajectories ([docs/eval](../docs/eval/README.md)). Time the toolchain spends translating or compiling is not counted.
2. **Performance and quality of the resulting program** (pillar 3). Measured, with the unplanned version as the reference.
3. **Determinism and verifiability.** The same inputs give the same result on any machine and under any plan; every claim the toolchain makes can be re-run.
4. **A small core.** One way to do each thing, and a reference that fits in a context window.

When two priorities clash the lower number wins, and the decision is recorded in an ADR.

**Safety is not in the ranking: it is a floor.** No saving in tokens or time is traded against the invariants of [TRAMA-04](TRAMA-04-Threat-model.md): no ambient effects, tools resolved only through the catalogue, bounded execution, approvals the model cannot give itself or word, and nothing that came from a tool shown to the model unless a script returned it.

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
| The MCP tools and the command line | The cost of each tool observed in real use |

## Stages

| Stage | What exists at the end | What it has to show before the next one starts |
|---|---|---|
| 0. Specification | This repository: a grammar that parses its own examples, semantics, the MCP surface, the ADRs and the research behind them | — |
| 0.5 Census | Almost nothing is built: a pass over names is added to `tools/check_examples.py`. Models from three vendors write TRAMA for a fixed set of prompts, with and without the reference | First-attempt validity, the errors by construct, and the names models reach for. It settles the open syntax questions (TRAMA-01 §12), the prelude, and the first accepted spellings ([ADR-0015](adr/0015-a-reader-fitted-to-its-authors.md)). The grammar is frozen until it has run |
| 1a. Scripts | The core: a type and effect checker and a reference evaluator with a step budget. The host: `trama_run` with kept bindings, typed stubs over a recorded tool world, policy as a static table. Two surfaces over the core ([ADR-0018](adr/0018-one-core-two-surfaces.md)): a checked subset of Python first, then TRAMA's notation | First that the subset surface is no worse than a Code Mode as shipped; then the decision rule of [docs/eval](../docs/eval/README.md): TRAMA's notation against the subset surface, over the same core |
| 1b. Definitions | The store and the formatter, `trama_find`, `trama_view`, `trama_put` with `rewrite`, the catalogue ([ADR-0017](adr/0017-the-catalogue.md)), approval | Definition tasks against the baselines |
| 2. Laws | Generators, shrinking, cache by hash, stored counterexamples | Whether laws find more bugs than they cost |
| 3. First native back end, plans and `trama_bench` | Representation directives, deterministic counters, reasons for missed optimisations | Performance tasks |
| 4. Reordering and tuning | `simd`, `par`, `approx`, a bounded search of plans | — |

Each stage is measured before the next one starts. A stage that does not pass is a reason to stop and revisit the ADRs, not to continue. Stage 0.5 needs no decision about the implementation; stage 1a needs [ADR-0008](adr/0008-implementation-and-back-end.md).

## What the design rests on

- A non-text source of truth has been tried and abandoned. Zero moved from canonical text to a binary graph and re-admitted text edits four days later; Unison made a store work at the price of building its own version control, hosting and review (annex A §1.1, §4).
- A less familiar language costs frontier models about 1.3 times the output tokens of Python at equal accuracy (measured on OCaml), and the extra is spent on repeated compile failures, identical re-emissions and polishing after success (annex A §3.3). A language absent from training should expect more. The surface is designed against those three behaviours.
- Effects and capabilities are the idea most agent-oriented languages share. Tools pinned by a hash of their interface were found in none of the languages surveyed, and nothing in MCP pins a tool definition; wrappers and scanners that block a changed tool exist outside the protocol (annex A §6.1, annex B §4.2 and §4.3).
- Every system that promises a result-preserving schedule gets there by restricting what a program can observe (annex C §2.4). TRAMA states the promise by class and says which level applied.
- In the studies found, a condensed profile helped a model more than a bare timing, and the compiler's reason for a missed vectorisation turned failed attempts into successful ones (annex C §6).

No surveyed project combines a derived graph interface, short input with elaborated text, a separate plan layer and inferred effects with pinned tools (annex A §6.2). The pieces exist separately; the integration is the risk.

## Decisions the creator has to make

1. The order of priorities 1 and 2.
2. Each ADR from 0001 to 0007: accept, reject or change.
3. [ADR-0008](adr/0008-implementation-and-back-end.md), which is open: implementation language, first executor, and how a script pauses.
4. The three syntax questions that most affect what models write: derived parts of a signature, `try` as a derived mark, and shadowing (TRAMA-01 §12).
5. Whether stage 1 is built as the execution layer of a tool hub from the start. It decides how much of the right column above is specified here.
6. Each later proposal, [ADR-0009](adr/0009-provenance-of-tool-data.md) to [ADR-0018](adr/0018-one-core-two-surfaces.md), and first of all ADR-0018, which changes what stage 1a builds. They extend the first eight and none of them is in the v0.1 texts yet; each lists the changes it would make. [The second round](../docs/research/02-Second-round.md) §9 proposes an order.
7. The terms under which the conformance corpus is published (ADR-0016 decision 3). The repository is under the Apache License 2.0.
8. Whether a `let` keyword replaces the bare `name = expr` for an immutable binding (TRAMA-01 §12). The census of stage 0.5 measures it; the choice is the creator's.
