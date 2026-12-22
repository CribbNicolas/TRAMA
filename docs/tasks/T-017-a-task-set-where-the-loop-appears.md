# T-017: A task set where the correction loop appears

| | |
|---|---|
| Stage | 0.5 |
| Depends on | T-008 and T-009, both done |
| Needs the creator | nothing more: he said yes to the rule of selection and to the gate (see "The gate") |
| Size | medium: one session to extend the driver and choose the tasks, a short one for the gate |

## Why

The first run of T-009 solved all 44 cells at the first attempt, 22 of 22 in each language (`docs/eval/runs/first`, MEASURED). So it measured tokens generated and nothing of what leads the project: how many attempts a solution takes and what each correction adds to the context. On these tasks that loop does not occur for Python or Rust at all.

This has a consequence for T-010 that should be seen before it is run. TRAMA is a language the model has never read, so it will need corrections; the yardsticks need none. On this set TRAMA can tie or lose on the loop and cannot win, whatever its merits. The set is a ruler for tokens on a first attempt and for nothing else.

To measure the loop, the tasks have to be ones where a first attempt fails in the languages the model knows. This task tries to build such a set from the same source, by a rule that cannot favour TRAMA, and it stops early and says so if the source cannot give one.

## Read first

- `docs/eval/runs/first/SUMMARY.md` and the section of [docs/eval/README.md](../eval/README.md) that reports it.
- [docs/eval/tasks/SELECTION.md](../eval/tasks/SELECTION.md): the rule of T-008, the walk, and why exercises were passed over.
- T-008 and T-009, for the task format, the driver and the runner.

## What exists today

- Twenty tasks in two sets, all asking for one function compared by one result. Every one was solved at the first attempt in both languages in the fixed set's run.
- In the source at the pinned commit `81954f9` (MEASURED on a clone): 35 exercises that are not deprecated ask for more than one function, 31 of them with at least eight cases. T-008's rule left all of them out.
- Also left out by T-008, with the reason "no result of its own": the exercises written as a list of operations over a structure (`circular-buffer`, `split-second-stopwatch` and their like), where the checks sit inside the operations. They are the tasks with state.
- The driver calls one function per task and compares one result. The runner, the box, the calibration and the summary with its interval are built and tested.
- A call costs about 700 output tokens on these tasks; the first run used 30,197 of a ceiling of 150,000.

## The trap, and the rule that avoids it

The obvious way to get tasks where a first attempt fails is to run tasks in Python and keep the ones that fail. That selects on the outcome: it keeps exactly the tasks Python happens to stumble on, and any other language looks better on them by construction. A set chosen that way would show TRAMA winning and would be worth nothing.

So tasks are chosen by a property that is fixed before any model is called, and the outcome is used for one thing only: to decide whether the **whole set** is usable.

1. **Candidates**: every exercise of the source that is not deprecated, has at least eight cases, and is in neither set of T-008. That includes the exercises with several functions and those written as lists of operations.
2. **Order**: by the length, in tokens, of the example solution in the source's own Python track at a pinned commit, longest first. That solution was written by others, before this project, and its length is a fact about the exercise.
3. **Walk** the order from the top. An exercise is passed over, with its reason, only for what T-008's rule already excludes (randomness, the clock, input and output, concurrency, data the neutral types cannot hold) or because its cases cannot be compared mechanically even with the extended driver.
4. **Take twenty-four.** Odd ranks go to a fixed set, even ranks to a held-back set, so that both have the same spread of sizes. If the list ends first, the sets are smaller and the selection file says so.
5. Nothing is added or removed by hand, and no model is called until the twenty-four are fixed and committed.

## The gate

One sample of Python on the twelve fixed tasks, through the runner of T-009: twelve cells, written with its expectation first.

**A cell fails the gate when it needed at least one correction**, decided by the creator. The loop ends when the visible examples pass; a program that then fails the hidden vectors had no correction, so it shows nothing of the loop. Such cells are counted and reported apart.

- If **nine or more** of the twelve pass at the first attempt, the source cannot show the loop at this size either. The task stops there. Its report says that function-sized tasks from a public source do not exercise the loop for a frontier model, and that the loop has to be measured where the project's thesis actually places it: changes inside a repository, in stage 1.
- Otherwise the set is usable. Python and Rust are run on it with two fresh samples each, as in T-009, and the summary reports attempts and what a correction adds, with intervals.

**The gate's sample is not used again.** The set is kept only when that sample did badly, so counting it as Python's baseline would favour every other language.

**What twelve calls can tell**: at a true first-attempt rate of 0.60 the gate stops 23% of the time, at 0.75 it stops 65%, at 0.85 91% (binomial, nine or more of twelve). It tells "almost always passes" from "about half", and nothing finer.

The gate uses the outcome of the whole set and of no single task. No task enters or leaves because of how it did.

**Answered by the creator:** yes to the rule of selection (candidates ordered by the length of the example solution of the source's Python track, longest first) and to the gate, nine or more of twelve at the first attempt to stop.

## What to deliver

1. **`docs/eval/tasks/SELECTION-loop.md`**: the rule above, the commit of the source and of its Python track, the whole order with lengths, and each exercise taken or passed over with its reason.
2. **The task format extended**, in `task.schema.json`, `render.py` and `drive.py`, for Python and Rust:
   - several functions in one task, each vector naming the one it calls;
   - a task as a list of operations on one value, each step with its expected result or failure, compared step by step.
   The twenty existing tasks keep validating and solving unchanged.
3. **Up to twenty-four task files**, under `docs/eval/tasks/loop/fixed` and `docs/eval/tasks/loop/held-back`, with reference solutions in both languages and the checks of T-008: `--solve`, `--break`, and the mutants of T-016.
4. **The gate's run**, in `docs/eval/runs/<run id>/`, with `expectation.md` committed first.
5. **If the gate passes**: the Rust run and a section in docs/eval with the loop's measures.
6. **If it does not**: that section says so, and one line in [the list](README.md) names where the loop will be measured instead.
7. **In T-010's file**, one sentence either way: which set its loop measures are read on, or that none of its sets can show the loop.

## Choices made here, and why

- **Length of someone else's solution as the property.** It is known before any call, it was not written by this project, and longer programs are where a first attempt is more likely to miss something. Number of functions or of cases would do as well and correlate with it; length is one number.
- **The same source.** A new source needs its own check of licences, formats and neutrality, and the instrument is already built for this one. If the gate fails, the finding is about function-sized public tasks in general, not about this source.
- **The gate is run in Python alone, once.** It is the cheapest possible question: twelve calls. Running everything first and discovering afterwards that nothing failed is what T-009 already did.
- **Nine of twelve as the threshold.** Below that, at least four tasks have a loop to measure, which is the least that gives a median. It is a proposal; the creator may move it before the gate is run, and not after.
- **Held-back tasks from the start.** A set built to show the loop is exactly the set the language will be tuned against.
- **Tasks with state come in.** They are where T-016 found that the form ADR-0019 waits for can be seen, and they are longer. Extending the driver for them serves both questions.
- **Stopping is a result.** If frontier models solve every function-sized task at once, then the project's own claim, that the gain is in the loop and in repositories, cannot be tested on such tasks by anyone. Knowing that early redirects the measuring to stage 1 at the cost of twelve calls.

## Out of scope

- TRAMA on this set: T-010 or after, once the set is known to be usable.
- Making tasks harder by changing them: altered statements, removed examples, lower effort. Each would be the project manufacturing the difficulty it wants to find.
- Tasks inside a repository: stage 1.
- Reading the held-back half.

## Steps

1. Get the creator's yes to the rule and the gate. Done: see "The gate".
2. Clone the source and its Python track at pinned commits, outside the repository. Read the track's licence at its file.
3. Compute the order; commit it as the first column of `SELECTION-loop.md` before reading any exercise.
4. Extend the schema, the renderer and the driver, with tests, on two or three exercises from the top of the order.
5. Walk the order and write the tasks and their solutions; run `--solve`, `--break` and the mutants.
6. Write the expectation for the gate and commit it. It cites [round 4](../../research/claude/round-4.md): on five state exercises of this source, every first attempt of Opus 5.5 in Python passed all cases but two that the statement had wrong, which makes a stop the likelier outcome. Run the twelve cells on the creator's machine.
7. By the gate: stop and report, or run Rust and summarise.

## Done when

- `SELECTION-loop.md` can be reproduced from the two pinned commits, and no task's place in it depends on a model's answer.
- `python3 tools/eval/check_tasks.py . --solve --break` covers the old and the new tasks and passes in CI.
- The gate's run has its expectation in an older commit than its first call.
- docs/eval states the outcome of the gate in one sentence, and what follows from it.
- T-010's file says which set its loop measures are read on.

## Risks

- **The longest exercises are long because they are tedious, not because they are hard**, and still pass at once. The gate is there for that.
- **The driver's extension changes a verdict on an existing task.** The 312-program comparison of T-009's review is rerun before and after.
- **The Python track's example solutions are missing or generated for some exercises.** Use another measure fixed before any call (the count of cases), say which exercises it applied to, and keep the order otherwise.
- **The gate passes narrowly**, with four or five failing tasks. Then the loop is measured on very few tasks; the report gives the interval and says what it can and cannot support, as T-009's does.

## Report

**Built, before any call:**

- The order, committed before any exercise was read, and the walk: twelve fixed, twelve held back ([SELECTION-loop.md](../eval/tasks/SELECTION-loop.md)).
- The format with several functions or with operations on one value (`tools/eval/shapes.py`, `loop.schema.json`), in Python. The twenty tasks of T-008 give the same prompts and reporters as before, byte for byte.
- The twelve fixed tasks with their Python solutions; `check_tasks.py . --solve --break` covers them.
- A rehearsal of the whole set with recorded answers. It showed that a busy machine makes a correct program count as crashed, and the runner now stops when other work holds the machine.

**The gate, run `loop-gate`: the set stops here.** Twelve of twelve cells passed at the first attempt, and every hidden case with them (MEASURED; [docs/eval](../eval/README.md), "The gate of the longer tasks"). Function-sized tasks from a public source do not exercise the loop for a frontier model.

**Not built, by the rule of the gate**: the Rust side, the held-back tasks and the mutants for this form. The twelve tasks, their format and their solutions stay: they are tasks with state that a later arm can use to check correctness. Where the loop is measured instead: T-026 of [the list](README.md).
