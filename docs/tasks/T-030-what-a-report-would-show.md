# T-030: Would a report of behaviour have shown the failure?

| | |
|---|---|
| Stage | 0.5 |
| Depends on | T-029; [annex N](../research/annexes/N-Helping-agents-write-Rust.md) |
| Needs the creator | nothing to run it; what follows from the result is his |
| Size | one session; no model writes code |

## Why

Annex N finds that agents of the frontier fail in Rust with code that compiles and with their own tests passing, and proposes a report of what a change did to behaviour. Before anything is built: of those failures, how many would the report have shown?

## What is done

The 625 runs in Rust of annex N §3 have 232 not resolved, in 18 tasks. For each task, up to four are drawn (all when there are four or fewer), by a generator seeded with 3030. `tools/studies/rust/replay.py` puts each patch on the project's own code, takes the test files of the project's own change over it, and runs the tests of the packages those files belong to, in a container with no network. The same is run with the project's change, with the network and without, and with no change; only a test that passes with the project's change both times counts.

Then two readers, apart, each a call to Opus 5.6 with no tools and no knowledge of this project, get the issue as the agent had it, the project's change, the agent's change and the tests that fail, and give each run one class:

| Class | Meaning |
|---|---|
| A | Something that worked before the change is broken, and nobody asked for it |
| B1 | Part of the request is missing or wrong, and the issue itself holds the case that shows it: an example, a value, a rule stated |
| B2 | The same, but the case has to be thought of: the issue does not hold it, though a careful reader would accept that it follows |
| C | The tests ask for what the issue does not say: a name, a text, a format, a choice among several |
| D | Other: the environment, a test that is not steady, no failure found when run again |

Where the readers differ, the class less favourable to the idea is kept, in this order: A, B1, B2, C, D.

## The rule, written before any run or reading

A report over old and new behaviour shows A. With the request written as examples it shows B1 too. **The idea goes on if A and B1 together are at least a third of the runs that are not C or D**, each run weighing as many failures as it stands for in its task. If fewer than ten tasks have a run that is not C or D, the result is not enough to decide and is said so.

A third of failures that a report *could* show is a ceiling: somebody still has to read it and act.

## What is expected

- A: 15%. B1: 20%. B2: 25%. C: 35%. D: 5%. By the rule that is 58%, a pass, and mostly by B1.
- The tasks that nobody resolves are C.
- If B2 leads, what is missing is thinking of the case, and a report of behaviour does not do that by itself.

## Risks

- **The control was mended after a first reading.** The project's change ran at first only with the network, and tests that need it were counted against the agents in two tasks (lisette-491 and -627), which both readers put in D. The control without network was added and those two tasks are run and read again; the rule and the classes did not change.
- **Not the official evaluation.** Its tests are not published for these tasks; they are rebuilt from each project's own change. A run that passes them here is D.
- **Eighteen tasks from a few projects**, most of them compilers, linters and formatters: programs that are mostly pure, which favours the idea.
- **The readers are a model too**, of the same family as some of the agents.
