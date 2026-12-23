# T-028: Errors and iterations: programs that grow

| | |
|---|---|
| Stage | 0.5 |
| Depends on | T-027 (closed) |
| Needs the creator | he asked for a long stage on errors and iterations, after which the cost of writing is taken up again. A yes before anything in the language changes because of it |
| Size | large: the gate one session, the reading of the failures one, what Hebra needs to write such programs several |

## Why

The second half of what the language has to show ([T-027](T-027-the-cost-of-writing.md)) is fewer errors and fewer iterations. None of our tasks can show it: Python is right at the first attempt in all of them. Function-sized tasks are too easy for a good model.

VERIFIED ([SlopCodeBench, arXiv 2603.24755](https://arxiv.org/html/2603.24755)): where an agent extends its own program as the requirements grow, and sees no tests, no agent of 15 solves a problem whole, and the best passes every test, old and new, in 14.8% of 196 checkpoints. Its statements describe a command line, its data and its output, and name no language; the paper ran Python only.

So the place is a program that grows. It also comes near what T-026 wanted (changes to a program that exists) with statements and tests that we did not write.

## The problems

Three of the 36, chosen by reading statements and the shape of the tests, before any call:

| Problem | Checkpoints | Input | Why |
|---|---:|---|---|
| `etl_pipeline` | 5 | JSON on standard input | no file, no clock, no library |
| `log_query` | 5 | one file of JSON lines and a query | one file read, then pure |
| `circuit_eval` | 8 | one text file of circuits | one file read, then pure |

Left out: those with servers, databases, a clock, folders, Parquet or YAML, which would measure libraries. The three are parsers and evaluators, a kind of program in which typed languages with `match` are known to do well: a result here is about that kind, and is said so.

**The data stay out of the repository.** Its authors mark it with a canary and ask that it stay out of training corpora. The statements go to the model with the canary; statements, tests, programs and names of tests stay outside this repository, which holds counts, tokens and hashes.

## Part 1: does Python fail here, and of what? (the gate)

`tools/eval/evolve.py`: one call per checkpoint, no tools; the model gets its last program and the new statement, and gives the whole new program. The hidden tests, new and old, run in a box. One sample, Python, high effort: 18 calls. The reference solutions pass every test (MEASURED, `evolve.py reference`: 164, 336 and 566 tests at the last checkpoint).

Then every failure is read, tests that fail for one cause are joined, and each cause gets one class:

| Class | What would have stopped it |
|---|---|
| A | nothing in a language: the statement does not say it, or says it two ways |
| B | a checker, before running: a type, a missing case, a value that may be absent, a failure not handled |
| C | an example of the statement, or a law, run by the model's tools |
| D | none of these: the rule was misread or forgotten |

Two readers classify apart, without being told which class the project would like. Where they differ, the class less favourable to the language is kept.

**Result**: [run `evolve-gate`](../eval/runs/evolve-gate/RESULT.md). It stopped at the ceiling after 9 of 18 checkpoints. Three tests fail of 463, all of class A: the statement does not settle them.

## Part 2: three models, with the language and without (asked for by the creator)

Haiku 5.5, Sonnet 5.6 and Opus 5.6, Python and Hebra, on the 22 small tasks: runs `models-*`, [expectation](../eval/runs/models-haiku-fixed/expectation.md). The language is for the models to come, so what matters is the trend from the smaller to the larger, and not whether the smallest does well.

## Part 3: harder problems for Opus

Opus 5.6 is the reference from here on, since Opus 5.5 is no longer the latest. The problems must be ones that Python gets wrong and that Hebra can be judged on. The programs of part 1 did not show errors; `circuit_eval`, the longest, is still to be played, with answers that give only what changes.

**How the harder tasks are made** (`tools/eval/hard.py`). Public contests test algorithms, which no language writes for the model, and it has probably seen them. So new tasks are made, hard for having 12 to 18 rules that touch each other. The twelve subjects are a list fixed before any call; the author, two solvers who work blind and an arbiter are calls with no knowledge of this project; a task stays when the three programs agree on 300 inputs or the statement settles who is wrong, and never for how anybody did. How often a solver is wrong on a statement that settles the case is the first measure of errors for Opus 5.6.

**Results so far.** Part 2: [Hebra costs 2.63, 1.34 and 1.03 times Python](../eval/runs/models-opus-fixed/RESULT.md) from Haiku 5.5 to Opus 5.6, and no model does better in it than in Python. Part 3: [Opus 5.6 is not wrong once](../eval/runs/hard-make/RESULT.md) in 14 blind solutions of tasks with many rules. Played in both languages, [all are right](../eval/runs/hard-opus-one/RESULT.md), and Hebra costs 1.60 times Python in Opus 5.6 and 1.42 in Sonnet 5.6: the tie on small tasks does not hold on programs of 150 lines. [Repaired after them](../eval/runs/long-opus/RESULT.md), Hebra has 14 of 14 accepted at first, at 1.58 and 1.33.

**What this leaves.** Writing from nothing shows no errors in Python with a model of today, whatever the length tried. What is left to try is changing a program that exists, which is what T-026 proposes: proposed to the creator, with the seven tasks of `hard` as the programs.

## Risks

- **The model may know the problems.** They are public. It would make every language look better, and Python most.
- **One sample of 18 checkpoints, which depend on each other.** It tells often from seldom, and nothing finer.
