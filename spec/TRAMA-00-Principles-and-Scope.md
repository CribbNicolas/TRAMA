# TRAMA-00 — Principles and scope

Revised: 2026-12-14 · Status: the pillars, how they are read, the stages and the decisions listed at the end are the creator's; what the other sections add is proposed. This document fixes what TRAMA is, what it is not, in which order its qualities are prioritised and what is still undecided.

The direction of the project, and the reason for it to exist, are in [DIRECTION.md](../DIRECTION.md), which comes before this document. What follows is how that direction is judged, staged and decided.

## The three pillars

Set by the creator. Every decision in this repository is judged against them, and a proposal that serves none of them does not belong here.

1. **Less time to a solution.** A model solves a problem sooner writing TRAMA than writing an existing language. Time is what the model spends thinking and writing: reasoning, output and the turns in between. What the toolchain spends translating or compiling TRAMA does not count.
2. **Significantly fewer tokens.** Input and output together, over the whole task.
3. **Code of a high standard.** The program that results is fast, and its quality is that of careful engineering.

**How they are read**, as the creator settled it:

- **What leads is the cost of the correction loop.** The gain is in the input: the least that is precise and readable. A model given exact, short input answers better and faster, and its context stays clean. So failures must be fast and cheap; what a tool answers is built for a model and bounded in size; and the text is cheap to read. The measures are what is added to the context at each iteration and how many iterations a solution takes.
- **The second pillar is two numbers**: tokens generated (reasoning and output) per solved task, and cost under a price list with raw tokens reported next to it. Parity is expected on small tasks; the saving is looked for on programs of several hundred lines and inside repositories, where most of what an agent spends is spent reading.
- **Performance comes later.** The meanings that make fast code possible are decided now, because they cannot be added afterwards; making translation fast is work for a later stage, and until then nothing here claims the third pillar. Translated code within 1.25 times code written directly is an aspiration.
- **A gain everywhere is the aspiration**; the claim is made first where a language has leverage.

Measuring starts loose and becomes strict ([docs/eval](../docs/eval/README.md)): coarse tests that give a clear indication while the language is being shaped, extensive ones once there is a considerable implementation.

## What it is

TRAMA is a general-purpose typed language for programs that **AI agents write and people review**. It lives in a repository as the source of truth and has no engine of its own: a command turns it into packaged, compiled, working code in an existing language, which the developer chooses.

- **It is not tied to a target.** The language is specified without reference to any language it is translated to: integers, floats, text and the order of evaluation mean one thing everywhere, and the prelude is defined by tables of cases. Rust is the first target ([ADR-0018](adr/0018-one-notation-translated.md), [ADR-0008](adr/0008-implementation-and-back-end.md)); a second one is what will prove the claim. Translated code is an output of the build, and no model reads it.
- **It is not written "like" any one language.** The spelling of each construct is chosen among those of existing languages by measurement: what it costs in tokens, how reliably models write it, and what it leads them to expect (rule 4 below).
- The source of truth is canonical text in Git. Agents find, read and change the program through a small surface made for them, over a typed graph derived from that text, without reading files to learn where to write ([ADR-0001](adr/0001-canonical-text-and-derived-graph.md), [ADR-0007](adr/0007-fixed-stateless-mcp-surface.md), [ADR-0020](adr/0020-a-code-first-tool-surface.md)).
- The logic has value semantics, with no pointers and no collector; a function can update its receiver in place; what is copied and what is shared is decided at translation ([ADR-0004](adr/0004-value-semantics-and-plans.md), [ADR-0019](adr/0019-in-place-update-and-static-ownership.md)).
- Effects and failures are inferred and visible in every signature, so that a signature can be read in place of a body ([ADR-0005](adr/0005-inferred-effects-and-pinned-tools.md)).
- Properties (`law`) are part of the program, run on every change and cached by content hash ([ADR-0006](adr/0006-laws-as-part-of-the-program.md)).
- A program uses what exists in a target's ecosystem through declarations that give each outside function a signature and its effects ([ADR-0021](adr/0021-using-a-targets-ecosystem.md), open).

The language is meant for whole programs in a repository first. Short scripts that call tools (the role TypeScript plays in today's Code Modes) are a second use, and need a host that is a separate project.

## The thesis, and how it can fail

TRAMA rests on one claim that can be tested: **a model that writes TRAMA reaches a correct, fast program in less of its own time and with significantly fewer tokens than a model that writes an existing language.** Nothing measured so far shows it, and what has been measured is against it on small tasks:

- In text TRAMA is not shorter than Python: 479 tokens against 429 on six samples (annex D §5; 450 on the starting syntax, which left the return type out), and 1.26 times typed Python on sixteen tasks a reviewer wrote three times, where it was 0.80 times Rust. Those sixteen are on the starting syntax too, without `let` or return types; with both added by hand they come to about 1.32 and 0.84, to be recounted by a script before T-010.
- Current models already write Rust well on small tasks: 96% to 98% solved, for 1.16 to 1.36 times the output tokens of Python (annex A §3.3).
- A language no model has seen starts behind (annex H §4.3).

The claim can still hold where those measurements do not reach: on programs large enough for turns and failed attempts to dominate, and wherever a wrong program would otherwise run.

**Where the gain could come from** is stated before anything is measured ([ADR-0018](adr/0018-one-notation-translated.md)):

- the model writes the plain version of a program and translation decides what it would otherwise have to think about and get right: copies, layout, the plumbing of failures;
- a line says more, so there are fewer lines to write, to reason about and to get wrong;
- a wrong program is refused before it runs more often, so fewer turns are spent finding out;
- a signature says what a body does, so less is read. This is the largest term in a repository, where most of an agent's tokens are spent reading, and it is not true yet: two versions of one function that order ties differently have the same signature and pass the same laws. What a definition must show so that its body is never opened (its effects and failures, its laws as written, one filled example, a hash of that interface apart from the hash of the body) is the design question behind the second pillar, and is listed with the ideas of review.

So the first things done are the ones that can say cheaply whether the claim is alive ([docs/eval](../docs/eval/README.md)): coarse first measurements with one model, which need little more than the parser that exists today; then the checker, the tool surface and a naive translator, tested on the same tasks in Python and in Rust; then a real application, where the strict measuring starts. The project stops after three months without a favourable measurement on some pillar, or after two reviews of its foundations each followed by a failed gate. It advances as each step shows that what it does works, and adds no complexity ahead of a good result.

## What changes with the models, and what does not

The language is designed for models that keep changing, so it separates what is improving fast from what is not (annex [I](../docs/research/annexes/I-What-models-improve-at-and-what-they-do-not.md)).

- **Ahead and improving**: the length of task an agent finishes, most of all where the result can be verified; work that several agents can check against a clear metric; well-formed code in a known language.
- **Behind, flat, or not known to improve**: judgment where nothing checks the answer; reliability per unchecked step, which multiplies over a long task; reporting success that did not happen; changing a test so that it passes; invented names; insecure handling of text that will be interpreted. Only some of these have been measured across generations of models; the census is where this project measures them.

Four rules follow, and each is about the language itself:

1. **Turn judgment into verification.** Every property the checker establishes moves work to the side where models are ahead, and takes it out of what the model has to think about (pillar 1).
2. **Look for the tokens where they are.** Fewer tokens is a pillar, and most of them are not in the spelling of a line: they are in failed attempts, in turns, in text read again and in the reference. A significant saving comes from programs that need fewer lines because the language says more per line, from code that is right the first time, and from reading signatures where a body would otherwise be read. A few tokens shaved off a keyword are the smallest term.
3. **Permanent problems get semantics; passing problems get diagnostics.** A weakness that is flat is answered by what programs mean (a closed world of names, values without aliasing, failures in types). A weakness that is shrinking is answered in the reader and the reference, where the answer can be removed.
4. **New meaning; for each construct, the best spelling that exists.** The budget for novelty goes to semantics. No language is the model for the syntax: for each construct the candidates are the ways existing languages write it, and the choice is made by measurement of three things, in this order: that it cannot silently mean something else; how reliably models write and read it; what it costs in tokens. A first table is in [`SPELLINGS.md`](../docs/research/data/tokens/SPELLINGS.md): no language is cheapest throughout, and a type with two cases costs 35 tokens in one spelling and 75 in another. A construct is borrowed together with the forms that surround it in its language, or those are refused by name, because a model completes the language a construct came from.

## What it is not

- **Not a language to write at a low level.** The agent writes the plain version; representation and execution strategy are a separate, checked layer. Zero tried the opposite extreme, programs written as machine code, and its own measurements have the same models taking 1.5 times longer per accepted edit in assembly than in C, and 3.2 times longer in hex (annex A §1.5; one day of exploratory runs, harness unpublished).
- **Not a terse or symbolic notation.** Familiar ASCII syntax comes before brevity. The measured cost of an unfamiliar language is in the process, not in the size of the files (annex A §3.3), and glyphs split into several tokens each (annex A §3.2).
- **Not a proof system.** Laws are tests with generated inputs. Solvers may come later for small algebraic facts only (annex C §5.3).
- **Not an ecosystem, yet.** v0.1 has no packages and no interface to C.
- **Not an agent framework.** TRAMA writes, runs and measures programs. The host owns the catalogue of tools, the policy and the conversation with the person.

## Priorities, in order

1. **The cost of the correction loop, and tokens per solved task** (pillars 1 and 2). What is added to the context at each iteration, how many iterations, tokens generated; measured on whole trajectories ([docs/eval](../docs/eval/README.md)). Time the toolchain spends translating or compiling is not counted.
2. **Quality and performance of the resulting program** (pillar 3). Correctness always; speed from the stage that takes it up.
3. **Determinism and verifiability.** The same inputs give the same result on any machine and under any plan; every claim the toolchain makes can be re-run.
4. **A small core.** One way to do each thing, and a reference that fits in a context window.

When two priorities clash the lower number wins, and the decision is recorded in an ADR.

**Safety is not in the ranking: it is a floor.** No saving in tokens or time is traded against the invariants of [TRAMA-04](TRAMA-04-Threat-model.md): no ambient effects, tools resolved only through the catalogue, bounded execution, approvals the model cannot give itself or word, and nothing that came from a tool shown to the model unless a script returned it.

## Core and host

| TRAMA | Host (for example, a hub that curates MCP tools) |
|---|---|
| Grammar, parser, formatter, canonical text | Where a graph lives and who may write to it |
| Graph, hashing, resolution, transactions | Catalogue of external tools: curation, namespaces, effect scopes, pins |
| Types, effect inference | Policy for each effect scope: allowed, ask, denied |
| Laws: generation, shrinking, cache | The approval dialogue with the person |
| Plans: legality checks, differential oracle | Budgets: steps, time, output |
| Translation to a target; a definitional evaluator as a judge | Providers of each effect: clock, randomness, tool calls |
| Diagnostics with stable codes and fixes | Transport, authentication, hosting |
| The MCP tools and the command line | The cost of each tool observed in real use |

## Stages

| Stage | What exists at the end | What it has to show before the next one starts |
|---|---|---|
| 0. Specification | This repository: a grammar that parses its own examples, semantics, the MCP surface, the ADRs and the research behind them | — |
| 0.5 First measurements | Almost nothing is built. One frontier model writes first attempts in TRAMA, Python and Rust on a small fixed set of tasks; the candidate spellings of each construct are compared | **Hypothesis: a model can write the language from a short reference, and some spelling of each construct is clearly better than the others.** Coarse figures: validity, tokens generated, the names models reach for, what they believe a program means. It settles the open syntax questions (TRAMA-01 §12) and the prelude |
| 1. The loop | A parser that builds a tree, name resolution, a type and effect checker whose answers are built for a model; the code-first surface for finding, reading and changing definitions ([ADR-0020](adr/0020-a-code-first-tool-surface.md)); a naive translator to Rust so that programs run ([ADR-0018](adr/0018-one-notation-translated.md)) | **Hypothesis: a wrong program is found and corrected in fewer iterations, each adding less to the context, than in Python or Rust.** Coarse tests on the same tasks in every language |
| 2. A real program | The store and the formatter; laws with generators, shrinking and a cache by hash; the use of a target's ecosystem ([ADR-0021](adr/0021-using-a-targets-ecosystem.md)); modules and the build command. A small real application written wholly in TRAMA by an agent | **Hypothesis: inside a repository an agent reads less and iterates less.** The same application written directly in Python and in Rust; tokens read per change, iterations, tokens generated. The extensive, strict phase of measurement starts here |
| 3. Scripts over tools | `tool` definitions, the manifest of a script, `trama_run`. It needs a host, which is a separate project (see "Core and host") | **Hypothesis: effects known before a run are worth a new language for scripts.** Script tasks against a Code Mode as shipped |
| 4. The performance layer | Ownership analysis in the translator; plans and directives, deterministic counters, reasons for missed optimisations; a second target | **Hypothesis: translated code is within reach of code written directly, and the same program gives the same results on two targets.** |

Each stage is measured before the next one starts, coarsely at first and strictly from stage 2. A stage that does not pass is a reason to stop and revisit the records, not to continue. Each stage is meant to be small: one person directing agents, weeks and not months. Whatever is not needed for the next measurement waits.

## What the design rests on

- A non-text source of truth has been tried and abandoned. Zero moved from canonical text to a binary graph and re-admitted text edits four days later; Unison made a store work at the price of building its own version control, hosting and review (annex A §1.1, §4).
- A less familiar language costs frontier models about 1.3 times the output tokens of Python at equal accuracy (measured on OCaml), and the extra is spent on repeated compile failures, identical re-emissions and polishing after success (annex A §3.3). A language absent from training should expect more. The surface is designed against those three behaviours.
- Effects and capabilities are the idea most agent-oriented languages share. Tools pinned by a hash of their interface were found in none of the languages surveyed, and nothing in MCP pins a tool definition; wrappers and scanners that block a changed tool exist outside the protocol (annex A §6.1, annex B §4.2 and §4.3).
- Every system that promises a result-preserving schedule gets there by restricting what a program can observe (annex C §2.4). TRAMA states the promise by class and says which level applied.
- In the studies found, a condensed profile helped a model more than a bare timing, and the compiler's reason for a missed vectorisation turned failed attempts into successful ones (annex C §6).

No surveyed project combines a derived graph interface, a derived effect row written into the text, a separate plan layer and inferred effects with pinned tools (annex A §6.2). The pieces exist separately; the integration is the risk.

## Decisions

A record is **accepted** (binding), a **working assumption** (built against, and revisited at the gate of its stage), **proposed**, **open** or **parked**.

### Decided by the creator

| Subject | Decision |
|---|---|
| What the language is | The source of truth of a repository, with no engine, translated by a command to a target the developer chooses; specified without reference to any target |
| The pillars | The three above, read as above: the correction loop leads; the second pillar is two numbers; performance later |
| Syntax | No language is the model. Each construct takes the best existing spelling, chosen by measurement (rule 4). For a first implementation, entered in one change ([T-012](../docs/tasks/T-012-the-decided-syntax.md)): `let` before every new name a statement introduces, unpacking included, with a pattern that always matches, and `var` for a variable, with `=` on a name never declared an error whose fix adds `let`; `fn` requires `->`, a function that returns nothing writes `-> ()`, and a `law` has none; no `try` in stored text, and a `try` written on input is accepted, means nothing and is dropped by the formatter until the census says whether to refuse it; `x.f(a)` is the field `f`, called, if the type of `x` has one, and otherwise `f(x, a)`, and it does not update `x`; three forms that read silently as something else are errors (`--`, an integer with a leading zero, an escape not on the list, which gains `\r`) |
| Translation | [ADR-0018](adr/0018-one-notation-translated.md) accepted. Rust is the first target and the language the tools are written in ([ADR-0008](adr/0008-implementation-and-back-end.md)): what fits frontier models best, not what anyone already knows |
| Updating in place | [ADR-0019](adr/0019-in-place-update-and-static-ownership.md) as a working assumption: `inout`, on the receiver only |
| Meanings | Integer `/` is an error and division has named functions; `%` is an error on `Int`, where `rem` and `mod` are its fixes, and stays on `Nat`; reading an absent key panics, with `get_or` and `counts`; failures are inferred tags: `fail EmptyInput` needs no declared failure type, and the row of the signature lists the cases ([T-019](../docs/tasks/README.md) carries it into the texts); a panic inside a law is a third outcome; text is indexed by Unicode scalar values with a fast path for ASCII; `Int` is a checked 64-bit integer |
| Prelude | Large, about eighty to a hundred and twenty names, in one data file from which the specification, the reference and the tables are generated |
| Tools | A code-first surface that ships with the language ([ADR-0020](adr/0020-a-code-first-tool-surface.md); the design is open). It is the main work of stage 1, after the parser (T-003) and the resolution of names (T-005): first the smallest surface (search, the card, reading a definition), measured before it grows. The checker of types and effects comes before the card, which shows what only the checker infers. The ceiling of [annex K](../docs/research/annexes/K-The-ceiling-of-reading-less.md) (a median of 89% and 93%) says where the effort goes; it is a ceiling, not a promised saving |
| The language before its tools | The language has to show, by itself, at least one of two things, and better both, before work on the tool surface starts: **it solves the same with fewer tokens** (a text that costs less, and thinking that does not grow considerably), or **it gives code of more quality** (fewer errors, and fewer iterations to the result asked for). None of the four is shown yet; how each is measured is in [T-027](../docs/tasks/T-027-the-cost-of-writing.md). The order of work: the text and the thinking first, then errors and iterations, and the tool surface last. This comes before the order of the row above |
| Hebra | The lighter language that came out of [T-027](../docs/tasks/T-027-the-cost-of-writing.md) is named Hebra, and the work goes on with it. TRAMA as specified here is kept and reviewed later |
| Measuring | Loose first, strict later. One frontier model to start (Opus 5.5 at high effort, or Fable 5.2 at normal): today's frontier is next year's floor. Yardsticks: an easy language, a hard one, the two most popular others, and C for speed; start with Python and Rust. Problems come from outside the project. First measurements do not stop the project for failing to show a saving on small tasks |
| Stopping | Three months without a favourable measurement on some pillar, or two reviews of the foundations each followed by a failed gate. A fallback in which the model writes another language and TRAMA is a layer over it is rejected |
| Records | ADR-0001 to ADR-0007 are working assumptions; ADR-0003 is revised to what remains of it, the derived effect row. Three statuses, as above |
| Way of working | A Rust workspace; the checks in continuous integration; sessions push to branches and `main` changes by pull request; Apache-2.0, for the corpus too |
| Scope | The host for tools stays a separate project. The short study of the cost of reading is done (annex K) |

### Still open

| # | What | Needed for |
|---|---|---|
| 1 | The design of the code-first surface ([ADR-0020](adr/0020-a-code-first-tool-surface.md)), after a short study of prior work | Stage 1 |
| 2 | How a program uses a target's ecosystem ([ADR-0021](adr/0021-using-a-targets-ecosystem.md)); modules, the build command, how a failure at run time is reported in TRAMA's terms | Stage 2 |
| 3 | The spelling of each construct, by the method of rule 4; the comment lexeme, by counting | The grammar after the first measurements |
| 4 | The rest of the semantics a checker needs: inference of an empty collection typed by a later use; the tables of `spec/cases`; the rules listed in [the review](../docs/tasks/REVIEW-findings.md), "Before the checker" | Stage 1 |
| 5 | ADR-0010 to ADR-0012 and ADR-0014 to ADR-0016 | Stage 2 and later |
