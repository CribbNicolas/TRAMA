# T-026: Changes inside a repository

| | |
|---|---|
| Stage | 1; the Python and Rust sides need nothing of stage 1 and can be built now |
| Depends on | T-009 (the runner), T-017 (done: its gate says why this task exists). The TRAMA side waits for T-021 and T-024 |
| Needs the creator | three answers: "What the creator decides" |
| Size | large: one session for the application and its tests, one for the changes, one for the box with tools, a short one for the gate |

## Why

The project's leading claim is about the correction loop and about reading inside a repository ([DIRECTION.md](../../DIRECTION.md)). Two sets of public exercises could not show it: 44 of 44 cells in run `first` and 12 of 12 in run `loop-gate` were right at the first attempt (MEASURED, [docs/eval](../eval/README.md)). A ruler on which every language needs no correction can show TRAMA losing or tying, and nothing else.

What is left is the place the claim is about: a program that already exists, whose parts the model has not seen, and a change to it.

**This is not the strict plan.** The real application of stage 2 comes later, with its arms and its decision rule. This is a coarse test: one model, one small application, differences above a quarter.

## The traps, and what is done about each

| Trap | What is done |
|---|---|
| An application shaped to suit TRAMA | It is written in Python first, from a specification in prose, by a session that opens no file of `spec/`, no example and no skill of TRAMA. Its domain is not that of the canonical examples (a shop) |
| Changes chosen because TRAMA does them well | The kinds and how many of each are fixed below, before the application exists. All the changes and their tests are committed before any call, and before any of this is written in TRAMA |
| Changes kept because Python fails them | No change enters or leaves for how it did. The outcome decides on the whole set only |
| Tests that favour a way of writing | One entry takes a list of commands and gives a list of results, as JSON. Every test is such a list, the same file for every language |
| A port that is worse than the original | The Rust side is a port written to be idiomatic Rust, and it passes the same tests. A review by an agent that has read neither TRAMA nor the results says where it is not idiomatic |
| Tuning to the set | Half of the changes are held back, written by the session that writes the application and not read by one that works on the language |
| The model knows the program | The application is new, so it cannot have seen it. The repository is public, though: the held-back changes and their tests stay outside it, with their SHA-256 inside |

## The application

A booking service for shared rooms and equipment: users, resources, reservations with their states, waiting lists, quotas and charges.

- **Why this one**: records, states that change step by step, several kinds of failure, integer arithmetic and rules that touch one another; nothing that needs a library. It is an ordinary program, and not one anybody would choose to show a language off.
- **Size**: 1,500 to 2,500 lines of Python in ten to fifteen modules. Large enough that reading all of it is a waste, small enough to be written and reviewed in a session.
- **Closed**: no clock, no randomness, no input or output, no concurrency. Time is an integer that arrives with each command.
- **Its own tests**, about sixty lists of commands, are in the repository and the model can run them.

## The changes

Twenty-four, of six kinds, four of each; two of each kind are fixed and two held back.

| Kind | Example of the kind |
|---|---|
| A rule added in one place | a new condition on a reservation |
| A rule that touches several modules | a charge that depends on the quota and on the waiting list |
| A signature with many callers changed | a function that now needs one more value |
| A new state or a new kind of failure | every place that handles the states has to handle it |
| A fault repaired from a report | the report says what a user saw, not where the fault is |
| Something that exists, used again | the function is there, and the statement does not say so |

Each change has a statement in prose that names no file, a few visible tests, and hidden tests of two sorts: of what changed, and of what must not have. A reference solution exists in Python before the gate, and in Rust before the Rust run.

## How a cell is played

- The model works as an agent with **one tool, a shell inside the box** (`tools/eval/box.py`: no network, nothing of the machine), where the repository is. The same tool and the same text in every language; only the names and the command that builds and tests differ.
- **To be checked first**: that Claude Code can be given that tool and nothing else in its safe mode, and that the usage of every turn can be read. If it cannot, this task stops and says so before the application is written.
- The cell ends when the model says it is done, or at a limit of turns and tokens fixed after the pilot. Then the hidden tests are run once. Their result is never shown.

## What is measured

| Measure | What it is for |
|---|---|
| Solved | the hidden tests, both sorts; reported first |
| **Corrections**: the builds or tests that failed after the first edit, each followed by another edit | the loop |
| **What each correction added to the context** | the loop |
| **Tokens read before the first edit**, and over the whole cell | reading less ([annex K](../research/annexes/K-The-ceiling-of-reading-less.md)) |
| Tokens generated, turns | the pillars |
| Changes that pass every visible test and break a hidden one | wrong and running |

## The gate

Python alone, one sample of the twelve fixed changes, with its expectation committed first. **A cell fails when it needed at least one correction or fails a hidden test.** The second is counted here, and was not in T-017, because here the model decides when to stop and what to run.

- **Four or more of twelve fail**: the set shows the loop. The Rust side is written, and both are run with fresh samples; the gate's own is not used again.
- **Three or fewer**: the loop does not appear here either. Reading is still measured, since every cell reads. The creator then decides whether the project goes on claiming the loop, with three measurements against it.

The threshold is the one of T-017 seen from the other side.

## What the creator decides

1. **The application and its domain**, as above.
2. **The gate**: its threshold, what counts as failing, and that three or fewer brings the leading claim itself back to the table.
3. **The model as an agent with a shell in the box**, and not as the single call of the runs so far. It is what the claim is about, and it costs more: a pilot of two changes gives the cost, and the ceiling is fixed with that figure before the rest is run.

## What to deliver

1. The check of the tool, with what was seen.
2. The specification of the application in prose, then the application and its tests in Python.
3. The twenty-four changes with their tests and Python solutions, committed; the held-back ones by their hashes.
4. The runner's new kind of cell, tested with recorded answers.
5. The pilot, the gate and a section in docs/eval.
6. If the gate passes: the Rust side and its run.

## Out of scope

- TRAMA on this set. When it runs, the application is translated by a rule written before, and these same changes are asked.
- Speed, and tasks seeded for overflow or aliasing: they belong to the strict plan.
- Any tool that helps one language read its code. The tool surface of TRAMA is compared here later, and then every language gets the best it has.

## Risks

- **One application is one sample of a repository.** A result says something of this program and suggests something of others.
- **We wrote it.** The precautions above make a bias visible and do not remove it. A public repository would remove it, and would not give the same change in three languages.
- **The gate may fail for the reason T-017 did**: the model is good. That is a finding, and an early one.
