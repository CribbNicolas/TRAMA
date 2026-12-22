# T-006: Study: prior work for a code-first tool surface

| | |
|---|---|
| Stage | 0.5 (a study; nothing is built) |
| Depends on | nothing |
| Needs the creator | nothing to start; its last section is written for him to decide from |
| Size | medium: one session of reading, with a limit on sources |

## Why

[ADR-0020](../../spec/adr/0020-a-code-first-tool-surface.md) is accepted in direction and open in design: the language ships with one tool through which an agent finds, reads and changes a program by writing a short expression, and the answers are built for a model. It is the first of the five things still open in [TRAMA-00, "Decisions"](../../spec/TRAMA-00-Principles-and-Scope.md), and stage 1 cannot be planned without it. The record lists the prior work to read and says that none of it has been read for this purpose. Designing the interface before reading it would be choosing by what comes to mind.

The study does not design the surface. It brings back what others built and measured, arranged by the questions the record leaves open, and ends with the alternatives for the creator.

## Read first

- [ADR-0020](../../spec/adr/0020-a-code-first-tool-surface.md), whole, above all "Open".
- [TRAMA-03](../../spec/TRAMA-03-MCP-Surface.md) §1 and §3: the four tools of the starting point and the principles behind them.
- Annex [B](../../docs/research/annexes/B-Code-Mode-MCP-and-sandboxed-execution.md) §1 and §2, and annex [G](../../docs/research/annexes/G-Edits-context-and-code-actions.md) §3, §5 and §9: what the project has already read. **Do not read those sources again**; cite the annex.
- How an annex is written: any existing one, for the tags, the "Not verified" section and the list of sources.

## What exists today

- Annex B covers code written against tool interfaces (Code Modes) and annex G covers edit formats, code as the action, repository maps, an agent interface's ablations and tool output. Both were written for other questions.
- ADR-0020's "Context" rests on a study read at its source and on annex K, both from T-007; this study does not repeat them. Annex A §1.5 found lookup tools slower in most pairs, on edits of machine code: read it for question 7. Rounds 6 and 12 of `research/claude` have measurements for questions 4 and 6.
- Not read by the project at all: what a language server offers and what agents do with it; query languages over code; environments where code is browsed by definition and not by file; stores of code addressed by content, beyond what annex A says of one of them.

## The questions

The study answers these, in this order, and nothing else.

1. **What does an agent ask of a codebase?** The kinds of question (where is this defined, who uses it, what does it promise, what changes if I change it) and, where anyone counted, how often each occurs.
2. **What operations do existing systems offer for those questions**, and what does each return: a position, a line, a signature, a body, a file?
3. **Where a query can be composed** (a language over code, or code written against an interface), what does composing save over fixed calls, in round trips or in tokens? Measured, or only claimed?
4. **What does a system show of a definition so that its body need not be opened?** This is the "card" of ADR-0020.
5. **When the unit of change is a definition and not a region of a file**, what goes wrong and what stops going wrong? Evidence from systems that work that way.
6. **How do such systems bound the size of an answer**, and what do they do when the honest answer is too large?
7. **What did not work**: surfaces that were built for agents and abandoned or measured as no better than reading files.

## What to deliver

1. **`docs/research/annexes/J-Prior-work-for-a-code-first-surface.md`**, in the form of the other annexes: one section per question; every statement tagged VERIFIED (fetched, with its URL), MEASURED or INFERRED; a "Not verified" section; the list of sources. Paraphrase; at most one short quotation per source.
2. **In that annex, a table of operations**: one row per operation found (for instance "who refers to this definition"), one column per system that has it, what it returns, and any measurement of its effect.
3. **Its last section, "What this leaves the creator to decide"**: two or three shapes the interface could take, each with what it has been shown to save, what it costs to build over a tree and a table of names, and what in TRAMA makes it more exact than the same thing over an existing language. No recommendation dressed as a finding: where the evidence does not choose, say so.
4. **ADR-0020**: under "Open", the item on prior work replaced by a pointer to the annex. Nothing else in the record changes; the design is the creator's.
5. **`ACKNOWLEDGEMENTS.md`** for any source a later decision will rest on; a row for the annex in `docs/research/00-README.md`.

## Where to look

Candidates from general knowledge, each to be confirmed at its own documentation before it is cited. The list is a start and not a boundary.

| Family | What to look for |
|---|---|
| Language servers | The protocol's requests for symbols, definitions, references, hover and call hierarchy; tool servers that expose them to agents, and any measurement of agents with and without them |
| Query languages over code | Languages for asking questions of a codebase as data; pattern languages over syntax trees; indexes built for code search at large companies |
| Code browsed by definition | The Smalltalk family's browsers and senders/implementors; a language whose codebase is a store of definitions addressed by hash, and its command line |
| Interfaces built for agents | Published agent interfaces with ablations; repository maps; the search and read tools coding agents ship with, where documented |
| Languages read in [annex L](../research/annexes/L-Rattle-and-the-two-Bloods.md) | Rattle's open goals, with the facts that may be used and the text to paste, and its check of some functions only; the store by definition of anomalyco's Blood, if its source is out by then |
| Code as the query | Code Modes, already in annex B: only what bears on reading a program, not on calling external tools |

## Choices made here, and why

- **Questions before sources.** A survey organised by system ends as a list of features. Organised by the open questions of the record, every paragraph either answers one or is cut.
- **A limit of twenty sources read at the source**, and the annex says which were set aside unread. The creator asked for a short study; an open-ended one delays stage 1, and the first design will be corrected by use more than by a twenty-first paper.
- **Measurements over descriptions.** For each operation the study looks first for a number: round trips, tokens, success with and without. A system that only describes itself is recorded in one line.
- **What failed is asked for by name.** Surveys collect what was published, and what was published is what worked. Question 7 is there because a surface that others built and dropped is the cheapest lesson available.
- **The study ends in alternatives, not in a design.** The record reserves the design for the creator, and the interface depends on things this study does not settle: the result of T-007, and what the tree and the pass over names can answer cheaply.

## Out of scope

- Designing the interface, naming its functions, writing any code.
- Tools for calling external services, approval, sandboxes: the host, a separate project.
- Edit formats over files: annex G has them, and ADR-0020 decides the unit is a definition.
- How much reading costs agents today: T-007.

## Steps

1. Read the three documents above. Write the seven questions at the top of the annex, with what annexes B and G already answer under each.
2. For each family, find the primary documentation and any evaluation. Fetch, read, tag.
3. Fill the table of operations as you go; it shows which questions are still empty.
4. Stop at twenty sources or when two families in a row add no new row to the table.
5. Write the last section. Read it against ADR-0020's "Open": each open item is either addressed or said to be untouched.
6. Run the checks: links, section references.

## Done when

- Each of the seven questions has an answer with at least one VERIFIED source, or the words "nothing found" and where it was looked for.
- Every URL in the list of sources was fetched in this session; nothing is cited from memory.
- The table of operations has a column for at least one system from each family.
- The last section can be read alone by someone who has read only ADR-0020.
- `python3 tools/check_repo.py .` and `python3 tools/check_sections.py .` pass.

## Risks

- **A source cannot be fetched** (a paywall, a page that blocks automated readers). Say so under "Not verified" and do not reconstruct it from summaries.
- **The evidence is thin**: most systems describe and few measure. Then the finding is that the design has little to stand on, and the annex says which single measurement of TRAMA's own would settle most (it is probably the one stage 2 already plans: tokens read per change).
- **The study drifts into design.** A sentence that begins "TRAMA should" belongs in the last section or nowhere.

## Report

The pull request says: sources read and sources set aside; which questions found measurements and which only descriptions; the alternatives in two lines each; what the author would want measured before choosing.
