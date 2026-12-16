# Expectation: the first run of the yardsticks

Written and committed before any call of this run ([T-009](../../../tasks/T-009-runner-and-yardsticks.md), "The controls"). The run: the fixed set (11 tasks), Python and Rust, two samples, 44 cells; Opus 5.5 at high effort through Claude Code 2.1.349, as `protocol.json` sets it. The protocol was written with 2.1.348; the calibration of this run is what settles the floor and the way usage is reported for the version called.

## What the published figures predict

- **Tokens generated, Rust over Python: 1.16 to 1.36** (annex A §3.3, the one study of whole trajectories across languages; [docs/eval](../../README.md), "What the evidence predicts"). The creator's pilot found 1.32 on first attempts, on two tasks and one sample.
- **Solved: nearly everything in both languages.** The same study has the proprietary models solving 96% and 98% of small tasks in Rust. These tasks are small and known kinds; 10 or 11 of 11 per language and sample is expected.
- **Attempts:** about one cell in three needs a correction, as the size of the run assumed; Rust a little more often than Python, from its compiler.
- **Output:** about 67,000 tokens in about 59 calls, against a ceiling of 150,000.

## What this size can show

At 44 cells, a true ratio of 1.3 is observed anywhere from **0.90 to 1.88** in 95% of runs. MEASURED: `python3 tools/eval/summarise.py --simulate 1.3 --tasks 11 --samples 2 --seed 1` (20,000 simulated runs, round 13's model of a cell). Only 1% of those runs have an interval that resolves a quarter, and the median number of tasks the spread asks for is 31. [Round 13](../../../../research/claude/round-13.md) gives 0.90 to 1.86, and 0.84 to 1.99 when a correction belongs to the task.

So the expected result is a ratio somewhere in that range, with an interval wider than a quarter either side: **this run measures the instrument more than the languages**, and that is not a finding about Rust or Python.

## What would make the instrument doubted

- A ratio of tokens generated below 0.90 or above 1.88.
- Fewer than 9 of 11 solved in either language and sample, or a task unsolved in every cell of one language when its reference solution passes.
- More than two answers with no code block in a language.
- A ratio between the two samples of one language below 0.8 or above 1.25 on tokens generated.
- A floor at the end different from the floor at the start, or a calibration that fails its context check.

Any of these is looked for first in the setup (the prompts, the box, the feedback, what Claude Code adds) before it is read as a property of either language.
