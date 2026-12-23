# T-032: The same agent, with and without the list of cases

| | |
|---|---|
| Stage | 0.5 |
| Depends on | [T-031](T-031-the-case-nobody-thought-of.md) |
| Needs the creator | nothing more: he agreed to the rule below and to 400,000 output tokens for this run, before any call |
| Size | the runner and its checks, then two to three hours of the machine |

## Why

T-031 finds that a list of cases made before the code holds most of what agents miss. Naming is not mending. This is the first measurement of whether the way of working changes the result.

## What is done

Five tasks of T-030 where strong agents seldom finish, so that there is room to improve: perry-3982, gleam-5798, lisette-657, ironclaw-3694, vize-774. Each is played once in each arm by Opus 5.6 at high effort, from the code before the change, in a container with no network. The agent finds its own way: it is not told which files matter, and it does not get T-031's lists.

- **Plain**: the issue, and the order to finish it and check the work.
- **Cases**: the same, and three steps. Before any code, write at most 15 cases, each an input and its result, of what is asked and of what has to stay, marked asked for or assumed. Turn each into a test. Finish only when each one passes; a case may be dropped only with a reason, and never as a known failure.

Both arms are scored as in T-030: the tests of the project's own change, with those that pass without network and fail without the change, and no test broken. The order of the arms alternates. Every run is recorded.

## The rule, agreed before any call

The way of working goes on to be built if the arm with cases:

1. finishes at least two tasks more than the plain arm, of the five; and
2. writes at most 1.5 times its output tokens over the five.

Output tokens for each task finished are reported beside it, and so are the tests that still fail. If neither arm finishes a task, or both finish the same number, the rule is not met.

## What is expected

Written before any call. Plain: one task of five, gleam-5798. Cases: two of five, with perry-3982. Output 1.4 times. By the rule that is a failure by one task: T-031's lists were made by a model that had only that to do, and three of these five were never finished in the public runs.

## What it costs

MEASURED on the public runs (`tools/studies/rust/loop.mjs`), Claude Code, median of five runs a task:

| Task | Finished | Output tokens | Minutes |
|---|---|---|---|
| perry-3982 | 1 of 5 | 39,683 | 21.6 |
| gleam-5798 | 3 of 5 | 34,935 | 12.6 |
| lisette-657 | 0 of 5 | 17,110 | 8.1 |
| ironclaw-3694 | 0 of 5 | 42,294 | 14.1 |
| vize-774 | 0 of 5 | 49,416 | 16.6 |

That is 183,438 for one arm and about 367,000 for two if the list costs nothing; the arm with cases is likely to cost more. The runner stops at 400,000, and what is not played is said so. Before the run, the scoring was tried on every task with no change (not finished) and with the project's own change (finished), and the runner on a request of one line with a small model (5,858 output tokens, not counted here).

## Risks

- **Five pairs show only a large effect.** A smaller one would be missed, and one lucky pair weighs a fifth.
- **The tasks were chosen because agents fail them**, and T-031's lists held cases of all five: other tasks have less to gain.
- **Some tests may ask for what the issue does not say**; that hurts both arms alike.
- **The fix may be known** to the model; that too helps both.

## Result

MEASURED with `tools/studies/rust/trial.py show`: ten runs, all ended by themselves, 270,423 output tokens.

| Task | Plain | Cases | Output, plain | Output, cases |
|---|---|---|---|---|
| gleam-5798 | finished | finished | 15,339 | 30,421 |
| vize-774 | finished | finished | 44,294 | 46,685 |
| lisette-657 | misses 2 tests | **finished** | 12,857 | 14,388 |
| perry-3982 | misses 1 test | misses 1 test | 15,872 | 35,987 |
| ironclaw-3694 | breaks 2 tests | breaks 2 tests | 23,713 | 30,867 |
| All | 2 of 5 | 3 of 5 | 112,075 | 158,348 |

**The rule is not met**: one task more, and two were asked. Output is 1.41 times (1.5 at most), what Claude Code reports as cost 1.26 times, time about 1.6. Output for each task finished is 0.94 times, which rests on one task and shows nothing.

- **The one gained is the mechanism at work**: in lisette-657 the agent's list holds the block that starts an interpolation, the case that the plain run missed.
- **What the list did not hold stayed broken**, in both arms: messages stored under the old key, in ironclaw-3694. T-031's list missed it as well.
- **Perry-3982 fails in both arms for a choice of the project**: its test wants `sqlite` and `domain`, which Node has built in, still refused, and the issue says the opposite in general. It counts as not finished in both, so the difference is the same.
- **The plain agent does more than expected**: it finishes vize-774, which none of the public runs of Claude Code did, and writes less than they do. The room that a way of working can fill gets smaller with each model.
- One run in each arm: a second round could give two tasks more, or none. It was not played: repeating until the rule is met would not be a test.
