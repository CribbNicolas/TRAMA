# T-031: Does a list of cases hold the one that was missed?

| | |
|---|---|
| Stage | 0.5 |
| Depends on | [T-030](T-030-what-a-report-would-show.md) |
| Needs the creator | he asked for it; what follows from the result is his |
| Size | one session; no model writes code |

## Why

T-030 finds that a case nobody thought of is the failure spread over the most projects, and that much of what a change breaks shows only when somebody supplies the input. The other half of the idea of [annex N](../research/annexes/N-Helping-agents-write-Rust.md) is to agree on the cases before writing. Before it is built: asked for that list, does a model name the case that later failed?

## What is done

The tasks of T-030 with at least one run in A, B1 or B2. For each, `tools/studies/rust/cases.py list` makes one call to Opus 5.6, with no tools: the issue, and the code as it was before the change. It asks for at most 15 cases, each an input and the result expected, both of what is asked and of what has to stay as it is. It is not told that anything failed. The words of the request for the list are general: they name no kind of case that these tasks happen to miss.

Then two judges, apart, each one call for a task, get the list, the project's change with its tests, and each failed change with its failing case. They say, for each failed change, which case of the list would have failed on it for that same reason, or none; and for each case of the list, whether the project's change contradicts it. A case too vague to be written as a test catches nothing. Where the judges differ, the change is not caught and the case is contradicted.

## The rule, written before any call

The list goes on to be built if all three hold:

1. it catches at least half of the failures in A, B1 and B2, weighted as in T-030;
2. in at least half of the tasks it catches at least half of their failures, so that no two tasks decide it;
3. at most 15% of its cases are contradicted by the project's change: a wrong case agreed beforehand makes a wrong program.

At most 120,000 output tokens; the script stops there.

## What is expected

Caught: B1 90%, A 40%, B2 45%; 55% in all, in six tasks of ten. Contradicted: 8%. By the rule, a pass with little to spare.

## Risks

- **A ceiling.** The model is given the files that the project's change touches, cut to 200 lines around it when a file is over 60,000 characters. An agent has to find them. Naming a case is also not the same as mending it.
- **One list for each task**: how much it varies from call to call is not measured.
- **The fix may be known.** The projects' changes are from 2026 and may be in what the model was trained on.
- **The author of the request for the list had seen the failures**, though not used them in it.
- **The judges are the same model** as the one that writes the list.
