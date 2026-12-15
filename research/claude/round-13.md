# Round 13: can the first run of T-009 resolve a quarter?

**Question.** T-009's first run is 11 tasks, Python and Rust, two samples: 44 cells. The creator's rule is that only differences of more than a quarter are acted on, and T-009 lets a control decide whether that rule holds at this size: the ratio of sample 1 to sample 2 of each language must fall inside 0.8 to 1.25, or a third sample is run. T-010 reuses the same control for the TRAMA arm. Does the control say what it is meant to say, and can 44 cells resolve a quarter at all?

**New, as far as the repository goes.** docs/eval says that the sizes of the strict plan come from a pilot that gives "the variance between tasks and between runs", and the census protocol tests its analysis on simulated data with a known ratio. Neither is applied to the coarse tests: T-009 puts intervals out of scope ("At this size the rule is the quarter, and the control says whether even that holds") and no document estimates either variance for the 44 cells. Searched for spread, variance, power, 1.25, between samples and against itself in docs, spec, tools and research/claude. Rounds 1 to 12 do not touch the measurement plan.

**Short answer.** No, on both counts. In round 4's own programs by Opus 5.5, two samples of one task in one language differ little (about 9% in length), but the Rust to Python ratio differs a lot from one small task to the next (from 0.81 to 3.97). The control compares samples, so it sees the first kind of spread and not the second, which is the one that blurs the result. Simulated with T-009's own figures, the control's verdict carries no information about whether the run can resolve a quarter, a third sample barely narrows the result, and 11 tasks are about a third of what the spread asks for.

## Method and limits

- **The spread, measured** (`tools/r13_lengths.mjs`, `tools/r13_spread.py`): the o200k tokens of each program in `data/round-4`, which are first attempts by Opus 5.5, three samples per task and language, standard library only. Two sets: the census kit (24 small definitions) and the five state tasks.
  - *Between samples*: the pooled standard deviation of log tokens between the three samples of one task and language.
  - *Task by language*: the standard deviation over tasks of the log ratio of Rust to Python, less what sampling adds. It is how far one task's ratio sits from the average ratio.
- **The run, simulated** (`tools/r13_power.py`, stdlib, seed fixed, 20,000 runs per row): 11 tasks, two languages, two samples, as T-009 sets them. Each cell costs a first attempt of about 1,000 output tokens and, one time in three, a correction of about 1,450, the pilot's figures in T-009. The size of each task varies and cancels in the ratio. On top: the two spreads above, and whether a correction is a coin flipped per cell or a property of the task and language (a task that is hard in Rust is hard in both samples). Both are shown, because nothing in the repository says which is nearer.
  - *Observed ratio*: as T-009's `summarise.py` defines it, the geometric mean over tasks of Rust over Python.
  - *Control*: T-009's, both languages inside 0.8 to 1.25.
  - *Resolves a quarter*: the 95% interval of the ratio, from the spread of the 11 per-task ratios (t with 10 degrees of freedom), is no wider than a quarter on each side.
- **Limits.**
  - Program length is not output tokens. A model's answer adds prose and, in a run, corrections, so these spreads are a floor on what a run will see, not its value.
  - Round 4's kit is the census kit, not T-008's tasks. Both are small definitions, so the kit is the nearer of the two sets; nine of T-008's 11 fixed tasks are of that kind and two are state.
  - The simulation is a model of the run, written from T-009's figures and round 4's spreads. Its numbers say what follows from those, not what the run will give.

## Results

**The spread in round 4's programs** (`data/round-13/spread.tsv`, MEASURED):

| Set | Tasks | Between samples | Task by language | Rust over Python, geometric mean | Lowest and highest task |
|---|---:|---:|---:|---:|---|
| Census kit, small definitions | 24 | 0.09 | 0.41 | 1.63 | 0.81 and 3.97 |
| State tasks | 5 | 0.04 | 0.07 | 1.54 | 1.36 and 1.64 |

On the small tasks, the task-by-language spread is more than four times the spread between samples. With it alone, 11 tasks put the 95% interval of the ratio at about 1.32 times either side, before any sample differs from another.

**The first run, simulated** (`data/round-13/power.tsv`; the four rows nearest round 4, of 16):

| Spreads | Corrections | True ratio | Observed, 95% of runs | Runs above 1.25 | Control passes | Resolves a quarter | Tasks the spread asks for |
|---|---|---:|---|---:|---:|---:|---:|
| small tasks | per cell | 1.0 | 0.69 to 1.43 | 11% | 59% | 1% | about 29 |
| small tasks | per cell | 1.3 | 0.90 to 1.86 | 58% | 60% | 1% | about 29 |
| small tasks | per task | 1.0 | 0.65 to 1.54 | 15% | 100% | 0% | about 41 |
| small tasks | per task | 1.3 | 0.84 to 1.99 | 57% | 100% | 0% | about 41 |

Over all 16 rows: equal languages cross a quarter in 6% to 17% of runs, a true 1.3 in 57% to 62%, and no row resolves a quarter in more than 8% of runs. Among the runs that cannot resolve a quarter, the control passes exactly as often as it does among all runs (the last column of `power.tsv`).

**Spending more cells** (same file, small tasks, equal languages):

| Corrections | 11 tasks, 2 samples (44 cells) | 11 tasks, 3 samples (66) | 20 tasks, 2 samples (80) |
|---|---|---|---|
| per cell | 0.70 to 1.44 | 0.72 to 1.38 | 0.77 to 1.31 |
| per task | 0.65 to 1.53 | 0.65 to 1.53 | 0.73 to 1.37 |

## Findings

**1. The control between samples looks at the wrong spread.** Two samples of one language on one task differ by the run's own noise. The Rust to Python ratio is blurred mostly by how much that ratio changes from one task to another, and the control cannot see that, because it never compares languages. In round 4's small tasks the second spread is more than four times the first. So the control can pass while the result is wide: when corrections belong to the task it passes in 89% to 100% of runs, and those are the widest rows.

**2. Its verdict carries no information about the run.** When corrections are coin flips per cell, the control fails four or five runs in ten whatever the true ratio, and calls for a third sample. In every row it passes as often among runs that cannot resolve a quarter as among all runs. The check that T-009 uses to decide "whether even that holds" does not decide it.

**3. 44 cells cannot apply the creator's rule to Python and Rust.** In the rows nearest round 4, for equal languages the observed ratio lands anywhere from about 0.65 to 1.55, and a true 1.3, the study's figure, is seen above a quarter only about six runs in ten. The calibration T-009 describes, an instrument "that finds something very different is suspect", has little to bite on: a run that shows 1.0, or 1.6, is an ordinary outcome of a true 1.3.

**4. When more is needed, tasks buy it and a third sample does not.** A third sample costs 22 cells and leaves the interval almost where it was. Nine more tasks narrow it clearly in both models of corrections. This is the reverse of T-009's order for cutting the run, "fewer tasks before fewer samples".

**5. A small slip.** T-009 prices the third sample at 24 more cells. With 11 tasks it is 22; 24 was the figure for 12.

## Proposals

These change T-009 and T-010, which are the creator's; nothing here edits them.

1. **Read the result through an interval, and keep the control as a description.** From the same 44 cells, the per-task ratios give an interval with no extra call. The report states it next to the ratio. A difference of more than a quarter is acted on only when the interval lies on one side of 1; when the interval is wider than a quarter either side, the report says that this size does not resolve the rule and how many tasks the spread asks for (about the square of twice the standard deviation of the per-task log ratios, over the logarithm of 1.25). The ratio between samples stays in the report as the run's own noise, but no longer decides a third sample. This reverses one line of T-009's out-of-scope list, so it is the creator's call.
2. **Write the expected range into `expectation.md`.** Before any call, run the analysis on simulated cells with a known ratio, as the census protocol already does, and write down the range a true 1.3 would give at 44 cells. A result inside that range is the instrument working, not a finding.
3. **Spend on tasks before samples, in T-009 and in T-010.** If the first run's spread asks for more, add tasks rather than a third sample, and reverse the cutting order. Tasks are scarce (docs/eval: "tasks are" what binds; T-008 found 20), so this may mean accepting that the first run measures the instrument and not the languages, and saying so in its report.
4. **Correct "24 more cells" to 22 in T-009.**

## Reproducing

```sh
research/claude/tools/r13_power.sh    # from the repository root; needs Python 3 and Node with tools/node_modules
```

It writes `data/round-13/lengths.tsv`, `spread.tsv`, `power.tsv` and `versions.txt`. Two runs gave byte-identical output.
