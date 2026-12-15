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
- What a function computes is separate from how it runs. The logic has value semantics, with no pointers and no collector. From stage 4 on, a `plan` chooses layout, vectorisation and parallelism and cannot change a result ([ADR-0004](adr/0004-value-semantics-and-plans.md)).
- Effects are inferred and visible in every type. External MCP tools are typed functions pinned by a hash of their interface, so a script's type says what it can touch before it runs ([ADR-0005](adr/0005-inferred-effects-and-pinned-tools.md)).
- Properties (`law`) are part of the program, run on every change and cached by content hash ([ADR-0006](adr/0006-laws-as-part-of-the-program.md)).

The language is meant for two uses: programs that have to be right and fast, and short scripts that call tools (the role TypeScript plays in today's Code Modes). The first is where the pillars can be tested without anything but the language, so it is built first. The second needs a host for the tools, and waits for it.

## The thesis, and how it can fail

TRAMA rests on one claim that can be tested: **a model that writes TRAMA reaches a correct, fast program in less of its own time and with significantly fewer tokens than a model that writes an existing language.** Nothing measured so far shows it, and what has been measured is against it on small tasks:

- In text TRAMA is not shorter than Python: 450 tokens against 429 on six samples (annex D §5), and 1.26 times typed Python on sixteen tasks a reviewer wrote three times, where it was 0.80 times Rust.
- Current models already write Rust well on small tasks: 96% to 98% solved, for 1.16 to 1.36 times the output tokens of Python (annex A §3.3).
- A language no model has seen starts behind (annex H §4.3).

The claim can still hold where those measurements do not reach: on programs large enough for turns and failed attempts to dominate, and wherever a wrong program would otherwise run.

**Where the gain could come from** is stated before anything is measured ([ADR-0018](adr/0018-one-notation-translated.md)):

- the model writes the plain version of a program and translation decides what it would otherwise have to think about and get right: copies, layout, the plumbing of failures;
- a line says more, so there are fewer lines to write, to reason about and to get wrong;
- a wrong program is refused before it runs more often, so fewer turns are spent finding out;
- a signature says what a body does, so less is read. This is the largest term in a repository, where most of an agent's tokens are spent reading, and it is not true yet: two versions of one function that order ties differently have the same signature and pass the same laws. What a definition must show so that its body is never opened (its effects and failures, its laws as written, one filled example, a hash of that interface apart from the hash of the body) is the design question behind the second pillar, and is listed with the ideas of review.

So the first things done are the ones that can refute the claim cheaply ([docs/eval](../docs/eval/README.md)): a census of first attempts in TRAMA and in existing languages, which needs little more than the parser that exists today and already reads the first two pillars; then a naive translator and thirty tasks. If TRAMA does not win there, nothing more is built on the language as it is and its foundations are reviewed with the measurements in hand. The project advances as each step shows that what it does works, and adds no complexity ahead of a good result.

## What changes with the models, and what does not

The language is designed for models that keep changing, so it separates what is improving fast from what is not (annex [I](../docs/research/annexes/I-What-models-improve-at-and-what-they-do-not.md)).

- **Ahead and improving**: the length of task an agent finishes, most of all where the result can be verified; work that several agents can check against a clear metric; well-formed code in a known language.
- **Behind, flat, or not known to improve**: judgment where nothing checks the answer; reliability per unchecked step, which multiplies over a long task; reporting success that did not happen; changing a test so that it passes; invented names; insecure handling of text that will be interpreted. Only some of these have been measured across generations of models; the census is where this project measures them.

Four rules follow, and each is about the language itself:

1. **Turn judgment into verification.** Every property the checker establishes moves work to the side where models are ahead, and takes it out of what the model has to think about (pillar 1).
2. **Look for the tokens where they are.** Fewer tokens is a pillar, and most of them are not in the spelling of a line: they are in failed attempts, in turns, in text read again and in the reference. A significant saving comes from programs that need fewer lines because the language says more per line, from code that is right the first time, and from reading signatures where a body would otherwise be read. A few tokens shaved off a keyword are the smallest term.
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
| 0.5 Census | Almost nothing is built: a pass over names is added to `tools/check_examples.py`. Current and previous models of three vendors write first attempts for a fixed set of prompts in TRAMA, Python, Rust and the nearest existing languages | **Hypothesis: a first attempt in TRAMA costs clearly fewer of the model's tokens than one in a fast language, and no existing language does as well.** First-attempt validity and tokens, the errors by construct, the names models reach for, and what they believe a program means. It settles the open syntax questions (TRAMA-01 §12), the prelude and the first accepted spellings ([ADR-0015](adr/0015-a-reader-fitted-to-its-authors.md)). If the hypothesis fails, nothing is built |
| 1. The pillar test | A parser, name resolution, a type and effect checker for the constructs the tasks need, and a translator to one existing language, naive at first ([ADR-0018](adr/0018-one-notation-translated.md), [ADR-0008](adr/0008-implementation-and-back-end.md)). A command line that checks and runs a text. No store, no graph, no hashes, no formatter beyond what the answers need | **Hypothesis: over whole tasks the saving survives repairs, and translated code is fast.** First a look for futility on thirty tasks; then the three pillars against a model writing Python and a fast language, through one scaffold ([docs/eval](../docs/eval/README.md)) |
| 2. Programs that last | The store and the formatter, `trama_find`, `trama_view`, `trama_put`; laws with generators, shrinking and a cache by hash | **Hypothesis: laws and derived signatures find more than they cost.** Changes, repairs and reuse inside a repository, against the fast language with property tests, mutants, lints and a formatter |
| 3. Scripts over tools | `tool` definitions, the manifest of a script, `trama_run`. It needs a host, which is a separate project (see "Core and host") | **Hypothesis: effects known before a run are worth a new language for scripts.** Script tasks against a Code Mode as shipped |
| 4. The performance layer | Plans and directives, deterministic counters, reasons for missed optimisations | **Hypothesis: a separate, checked plan beats what translation and an existing engine give.** Performance tasks beyond what translation gives by itself |

Each stage is measured before the next one starts. A stage that does not pass is a reason to stop and revisit the ADRs, not to continue. Stage 0.5 needs no decision about the implementation; stage 1 needs [ADR-0008](adr/0008-implementation-and-back-end.md). Stage 1 is meant to be small: one person directing agents, weeks and not months. Whatever is not needed to measure the pillars waits.

## What the design rests on

- A non-text source of truth has been tried and abandoned. Zero moved from canonical text to a binary graph and re-admitted text edits four days later; Unison made a store work at the price of building its own version control, hosting and review (annex A §1.1, §4).
- A less familiar language costs frontier models about 1.3 times the output tokens of Python at equal accuracy (measured on OCaml), and the extra is spent on repeated compile failures, identical re-emissions and polishing after success (annex A §3.3). A language absent from training should expect more. The surface is designed against those three behaviours.
- Effects and capabilities are the idea most agent-oriented languages share. Tools pinned by a hash of their interface were found in none of the languages surveyed, and nothing in MCP pins a tool definition; wrappers and scanners that block a changed tool exist outside the protocol (annex A §6.1, annex B §4.2 and §4.3).
- Every system that promises a result-preserving schedule gets there by restricting what a program can observe (annex C §2.4). TRAMA states the promise by class and says which level applied.
- In the studies found, a condensed profile helped a model more than a bare timing, and the compiler's reason for a missed vectorisation turned failed attempts into successful ones (annex C §6).

No surveyed project combines a derived graph interface, short input with elaborated text, a separate plan layer and inferred effects with pinned tools (annex A §6.2). The pieces exist separately; the integration is the risk.

## Decisions the creator has to make

Nothing is accepted yet. Each decision says what waits for it and what review proposes, so that work that does not depend on it can go on.

| # | Decision | Blocks | Proposed in review |
|---|---|---|---|
| 1 | **How the second pillar is counted.** Raw tokens in and out, or cost under a frozen price list with raw tokens reported next to it | The threshold of every gate | On small tasks no language can show a fifth fewer raw tokens: the final file is a few hundred tokens of several thousand, and the reference a new language carries is input on every turn. Price-weighted cost, with parity on small tasks and the saving looked for in large programs |
| 2 | **The census protocol**: its threshold, whether it can stop the project or only inform it, models, effort settings, budget | Stage 0.5 | Two phases; the rule must first pass Python against the fast language; stop only when TRAMA is clearly dearer ([docs/eval](../docs/eval/README.md)) |
| 3 | **Which pillar leads, and how the three are traded** when they disagree (a copy to remove costs a turn) | The decision rule of stage 1 | Lead with the third: fast code and fewer programs that run and are wrong, at a cost no higher than the fast language's |
| 4 | **When the project ends** | Nothing yet | After two reviews of the foundations that are each followed by a failed gate, publish what was learned and stop |
| 5 | [ADR-0018](adr/0018-one-notation-translated.md): one notation, translated | Stage 1 | Accept; answer the Swift subset as an alternative spelling with the census |
| 6 | [ADR-0008](adr/0008-implementation-and-back-end.md): the target of translation and the language of the translator | Stage 1 | Rust as target; a two-day comparison for the translator's language |
| 7 | [ADR-0019](adr/0019-in-place-update-and-static-ownership.md): updating in place, ownership at translation | The grammar after the census; the translator | Accept with the failure rule of its decision 2; spelling by the census |
| 8 | **The semantics a translator needs**: evaluation order, scope, floats (written in TRAMA-02), and what is still open there: integer `/`, reading an absent key, nominal failure types, deferred inference, a panic inside a law, the tables of `spec/cases` | The evaluator of the census; stage 1 | The nine answers of `docs/review/_records/round-5/J3.md` |
| 9 | The syntax questions of TRAMA-01 §12: `let`, shadowing, `try`, a required return type, `x.f(a)`, the comment lexeme | The grammar after the census | The census is the evidence; item 17 is closed whatever it shows |
| 10 | The speed translated code must reach | The rule of stage 1 | Within 1.25 for loops and kernels, 1.5 overall; pipelines over records are at 1.8 today |
| 11 | ADR-0001 to ADR-0007, and 0010 to 0012, 0014 to 0016 | Stage 2 | — |
| 12 | The order of the two uses: programs first, scripts over tools when a host exists | Stage 3 | Keep; the host is another project and its records are parked |
| 13 | The terms under which the conformance corpus is published (ADR-0016 decision 3) | Stage 2 | — |
