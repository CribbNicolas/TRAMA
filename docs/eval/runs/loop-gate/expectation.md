# Expectation: the gate of the set where the loop appears

Written and committed before any call of this run ([T-017](../../../tasks/T-017-a-task-set-where-the-loop-appears.md), "The gate"). The run: the twelve fixed tasks of `loop`, Python, one sample, twelve cells; the model, the effort and the way of calling of `protocol.json`.

**The question**: does a first attempt fail often enough on these tasks for the loop to be measured on them?

## The rule

- A cell fails the gate when it needed at least one correction.
- Nine or more of twelve without a correction: the set cannot show the loop, and it is measured inside a repository instead.
- Eight or fewer: the set is usable. Python and Rust are run with fresh samples, and this sample is not used again.

## What is expected

- **That it stops: ten of twelve without a correction**, give or take one. In [round 4](../../../../research/claude/round-4.md), Opus 5.5 solved five state exercises of this same source at the first attempt but for two cases that the statement had wrong; in run `first`, 44 of 44 cells were solved at once.
- Where a correction is likeliest: `bowling` (the tenth frame and its fill balls), `forth` (a word redefined by itself, numbers that cannot be redefined) and `rest-api` (netting a debt in both directions).
- About 1,500 output tokens per call, 20,000 in all, in sixteen to twenty calls with the calibration's four.

## What is reported apart, and decides nothing

- Cells that pass every example and fail a hidden case. They had no correction, so they show nothing of the loop.
- A task where the statement and the examples leave the answer open, if a correction came from there: it would be a fault of the task and not a difficulty of the program. The gate's count does not change for it; the report says it.

## What twelve cells can say

At a true rate of 0.75 without a correction the gate stops 65% of the time, and at 0.60 23%. It tells "almost always" from "about half", and nothing finer. Half of each task's cases are shown as examples, against three at most in run `first`: more is explained, and more can be corrected.
