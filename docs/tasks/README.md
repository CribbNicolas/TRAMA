# Tasks

The work of stages 0.5 and 1, cut into pieces that one session can finish and one person can review. Each task is a file here, written to be read cold: a session that has read [AGENTS.md](../../AGENTS.md) and [DIRECTION.md](../../DIRECTION.md) and then one task file should need nothing else to start.

The list below is the order proposed and is the creator's to change. [The review of the whole project](REVIEW-findings.md) says what was found and the order that follows from it. Where it and [TRAMA-00](../../spec/TRAMA-00-Principles-and-Scope.md) differ, TRAMA-00 wins.

## The list

A task without a link has its line here and no file yet; its file is written before anyone starts it.

| # | Task | Stage | Depends on | Status |
|---|---|---|---|---|
| T-001 | [The checks in continuous integration](T-001-checks-in-continuous-integration.md) | 0 | — | done |
| T-002 | [The Rust workspace and the lexer](T-002-rust-workspace-and-lexer.md), compared token by token with the reference | 1 | T-001 | done |
| T-003 | [The tree and the parser](T-003-tree-and-parser.md), agreeing with `tools/check_examples.py` on every sample, probe and mutant, and a printer that proves the tree lost nothing | 1 | T-002 | done |
| T-004 | [The prelude as one data file](T-004-the-prelude-as-one-data-file.md), from which the block in TRAMA-02 and the skill are generated | 0.5 | T-001 | done |
| T-005 | [The pass over names](T-005-the-pass-over-names.md): scopes, every name resolved against the prelude, the first fixes; it runs over every canonical program, and over every sample for a binding without `let` | 1 | T-003, T-004 | done |
| T-006 | [Study: prior work for a code-first tool surface](T-006-study-prior-work-for-the-tool-surface.md) ([ADR-0020](../../spec/adr/0020-a-code-first-tool-surface.md)) | 0.5 | T-027 | waits: the language has to show its worth first (the creator) |
| T-028 | [Errors and iterations](T-028-errors-and-iterations.md): programs that grow, where Python fails; what the failures are; what Hebra would remove | 0.5 | T-027 (done) | done as far as writing from nothing goes: with three models and seven long tasks, no error that Hebra avoids |
| T-029 | [Changes to programs that exist](T-029-changes-to-programs.md): what a change costs to read, write and correct, and what it breaks, in Python and in Hebra | 0.5 | T-028 | played: the rule is not met (1.31 times Python, nothing broken in either); the creator decides what follows |
| T-030 | [Would a report of behaviour have shown the failure?](T-030-what-a-report-would-show.md): 232 failed runs of agents in Rust, their tests run again and each failure classed | 0.5 | T-029 | done: the rule is met (54%, a third asked), but it hangs on two tasks |
| T-031 | [Does a list of cases hold the one that was missed?](T-031-the-case-nobody-thought-of.md): the list made from the issue and the old code alone, against the failures of T-030 | 0.5 | T-030 | done: the rule is met (75% caught, 3% of the cases wrong); whether an agent mends more with the list is not measured |
| T-032 | [The same agent, with and without the list of cases](T-032-the-same-agent-with-and-without-the-list.md): five tasks that agents seldom finish, one run in each arm | 0.5 | T-031 | done: the rule is not met (3 of 5 against 2 of 5, two more asked; 1.41 times the output) |
| T-007 | [Study: the ceiling of what reading less can save](T-007-study-the-ceiling-of-reading-less.md), from public agent trajectories | 0.5 | T-001 | done |
| T-008 | [The task set of the coarse tests](T-008-the-task-set.md): eleven fixed tasks from outside the project and nine held back, solved in Python and Rust | 0.5 | T-001; a yes from the creator to the source | done |
| T-009 | [The runner, and the first run of the yardsticks](T-009-runner-and-yardsticks.md): Opus 5.5 at high effort, called through Claude Code under the creator's plan; Python and Rust on the fixed set, two samples; every call recorded, the expectation written first | 0.5 | T-008; T-016 part B before its first run (done) | done: run `first`, Claude Code 2.1.349 ([docs/eval](../eval/README.md), "The first run of the yardsticks") |
| T-010 | [The TRAMA arm of the coarse tests](T-010-the-trama-arm.md): a reference for a session without tools; first attempts judged by the parser, the names reached for, the check of meaning | 0.5 | T-009, T-012, T-004; the held-back set's surviving mutants resolved first | in progress: the fixed set is run, 22 of 22 first attempts parse at 2.7 times the tokens of Python; the held-back part waits for its surviving mutants, and the check of meaning is not built |
| T-011 | [The spellings: constructs, candidates, and the two screens that need no model](T-011-spellings-candidates-and-first-two-screens.md) | 0.5 | T-001; better after T-010 | ready |
| T-012 | [The decided syntax, in the grammar, in one change](T-012-the-decided-syntax.md): `let` and `var`, the return type, no `try` marks, `x.f(a)`, with T-016's part A. It comes before T-010 | 0.5 | T-001 | done |
| T-013 | [Reconcile TRAMA-01 with the reference](T-013-reconcile-the-grammar-and-the-reference.md) (TRAMA-01 §12, item 15): the twenty points `crates/core/REFERENCE.md` records, in one change | 1 | T-002, T-003, T-012, all merged; the creator has answered | done |
| T-014 | The spellings, the reading test: a model is shown programs in each surviving spelling and translates them; the translations are run | 0.5 | T-011, T-009 | to write |
| T-015 | The spellings, the writing test for the finalists, token counts as the model reports them, and the grammar proposed as one change | 0.5 | T-014; the creator decides each construct | to write |
| T-016 | [What the research rounds change](T-016-what-the-research-rounds-change.md): the proposals of `research/claude` that fit the project, each carried to the one place where it takes effect, without editing a task that is in progress | 0.5 and 1 | nothing to start | in progress: parts A and B are done, and of C the rows for `sort_desc`, `uniq` and `divmod`; the rest of C, D and E remain |
| T-017 | [A task set where the correction loop appears](T-017-a-task-set-where-the-loop-appears.md): larger tasks from the same source, chosen by a property fixed before any call, with a gate of twelve calls that stops the task if the loop still does not appear | 0.5 | T-008, T-009; a yes from the creator to the rule and the gate | done: the gate stopped it, 12 of 12 at the first attempt |
| T-019 | Failures as inferred tags, carried into TRAMA-01, TRAMA-02 §4, the skill, the prelude and the examples in one change | 1 | the creator's decision (made) | to write |
| T-020 | The rest of the semantics a checker needs: the open rules of [the review](REVIEW-findings.md), each with its cases | 1 | T-019; the creator decides each | to write |
| T-021 | The checker of types, effects and failures | 1 | T-005, T-019, T-020 | to write |
| T-022 | What an answer looks like: every diagnostic at once, its size limit, which fixes are applied unasked | 1 | T-006 | to write |
| T-023 | The smallest tool surface: search, the card, reading a definition | 1 | T-006, T-021, T-022 | to write |
| T-024 | The naive translator to Rust, with the prelude, and failures at run time in TRAMA's terms | 1 | T-021 | to write |
| T-025 | A TRAMA arm that runs its programs, on the coarse tests | 1 | T-024 | to write |
| T-026 | Tasks that change a repository, where the loop is measured: Python and Rust first, TRAMA when it runs | 1 | T-017 (done); the creator decides the source of the tasks | to write, next |
| T-027 | [The cost of writing TRAMA](T-027-the-cost-of-writing.md): a judge that runs the answers, the reading that must be saved to pay for it, the cause, and changes tried one at a time | 0.5 | T-010 | done: Hebra, the lighter language, at 1.28 and 1.22 times Python; errors and iterations come next |

Statuses: **to write** (a line here, no file), **ready** (the file is complete and nothing blocks it), **needs the creator** (a decision is asked for in the file), **in progress**, **done**. A status changes in the same pull request as the work.

## Two tracks

The tasks fall into two tracks that do not wait for each other. **Building** (T-002 to T-005, T-013) makes the pieces of stage 1 and is checked against the reference parser. **Measuring** (T-006 to T-012, T-014, T-015) is stage 0.5: it needs almost nothing built and it decides the grammar the builders will have to follow. If only one session works at a time, measuring comes first once T-001 is in: what it finds changes the grammar, and the less is built on the old one the less is redone. T-002 is cut so that little of it depends on a spelling.

The numbers are names, not an order. An order that works with one session at a time: T-001, T-007, T-008, T-012 together with T-016's part A, T-016's part B, T-002, T-009, T-003, T-017, then T-026 with T-006 beside it, T-019 to T-021, T-010, and the rest. Part B (the mutants and any added vectors) comes before T-009, because the vectors must not change after the yardsticks are measured against them. T-007 is early because its answer says how much of stage 1 belongs to the tool surface; T-006 can run beside anything.

## What a task file contains

Every file has these parts, in this order, so that a reader knows where to look:

1. **A header**: stage, what it depends on, what it needs from the creator, the size expected.
2. **Why**: which pillar or decision it serves and what would be worse without it.
3. **Read first**: the few documents the task rests on, and nothing else.
4. **What exists today**: the facts the task starts from, each one checked when the file was written, with the command that checked it.
5. **What to deliver**: the files and behaviour that exist at the end.
6. **Choices made here, and why**: what the task settles so that the session does not have to, each with its reason and what was set aside.
7. **Out of scope**: what a session will be tempted to do and should leave.
8. **Steps**: an order that works. A session may change it and says so.
9. **Done when**: checks anyone can run. A task is not done because its author says so.
10. **Risks**: what may go wrong and what to do then.
11. **Report**: what the pull request says at the end.

## Rules for whoever does a task

- One task, one branch, one pull request. `main` changes only by pull request.
- The rules of [AGENTS.md](../../AGENTS.md) hold: the specification first, every example parses, evidence tagged, say what you ran.
- A task settles its own choices and nothing else. If doing it shows that a decision of TRAMA-00 or an accepted record is wrong, stop and write that down for the creator; do not work around it.
- If a fact under "What exists today" is no longer true, correct the file before building on it.
- What a task finds and does not fix goes to [docs/review/IDEAS.md](../review/IDEAS.md) or becomes a line in the list above.
