# The ceiling of reading less: the expectation, written before any number

This file belongs to [T-007](../../../tasks/T-007-study-the-ceiling-of-reading-less.md). It is committed before any table of results is computed, and is not edited after. A later correction goes in the annex, saying what changed and why.

## The data

- **Collection**: `nebius/SWE-rebench-leaderboard-trajectories`, config `python_spring2026`, revision `ed7fa382d5a6bbdd1524a0fde184f76fc88982e8`, CC BY 4.0 (VERIFIED, https://huggingface.co/datasets/nebius/SWE-rebench-leaderboard-trajectories). It has 110 Python tasks, created after the models' training data, and five runs per task for most configurations.
- **Two scaffolds, one model, one effort.** `claude-code-cli/claude-opus-4-8/effort-xhigh` (Claude Code, two runs per task) against `swelike-py/claude-opus-4-8-xhigh-tools-2026` (the collection's own generic scaffold, five runs per task). Only the scaffold differs. The creator chose Opus 4.8 as the newest Opus in the collection: there are no public trajectories of Opus 5.5, and the subset with Fable 5 was set aside. The swelike-py run records no `reasoning_effort`; that it ran at xhigh is read from its name alone.
- **How many**: 139 of 220 runs resolved for Claude Code and 311 of 550 for swelike-py. Counted by task, 76 and 74 tasks were resolved at least once, and **67 by both** (MEASURED, `python3 tools/studies/reading/tasks_resolved.py claude-code-cli/claude-opus-4-8/effort-xhigh swelike-py/claude-opus-4-8-xhigh-tools-2026`).
- **The draw**: 50 tasks, by seed `7007`, from the 67 resolved by both. In each drawn task, one resolved run of each scaffold is drawn by the same seed. The draw is paired, so a difference between the agents is not a difference between tasks.
- **Cut results**: the publisher keeps the first and last 32 KB of any tool result over 64 KB and flags the trajectory. A drawn run that has a cut result is replaced by another resolved run of the same task and scaffold, if there is one; Claude Code has only two runs per task, so this will happen to it more often. If no run is left, the task is replaced. How many runs and tasks were replaced is reported.

## What is computed

The definitions are those of T-007, "The question, made exact": *read*, *needed* and the ceiling (one minus needed over read), each in two forms. One counts tokens read once; the other counts token-turns, where a token counts once for every later turn. Beside them goes the share of read tokens by kind: code viewed, search results, command output, and content read again. Tokens are `o200k_base`. Each figure is given per scaffold as a median with its range. Scaffolds are never pooled.

## The rule that turns the result into a recommendation

The figure that decides is the **median ceiling by token-turns**, per scaffold. The thresholds are the creator's:

| Both scaffolds | What it says about stage 1 |
|---|---|
| below 25% | The tool surface is a side matter: even a perfect one would be within the project's noise. Stage 1 is planned around the checker and the loop |
| above 50% | The tool surface is the main work of stage 1, ahead of other surface features |
| otherwise, or the scaffolds fall on different sides | It shares stage 1 with the checker and the loop. The annex says which kinds of reading make the difference |

Whatever comes out, the decision stays the creator's. The rule is what this study will recommend.

## What I expect

- **Read is large and needed is small.** A change in these tasks usually edits one to three definitions. An agent typically opens whole files or long windows, searches more than once, and runs tests several times.
- **Ceiling by tokens read once**: about 80% for both scaffolds, with a median between 65% and 90%.
- **Ceiling by token-turns**: higher than by tokens, about 85%. Reading happens mostly early, and the early turns are re-sent the most.
- **Under the rule above, then: the surface is the main work.** That would agree with the direction of the project, and the bias that comes with it is the one to watch for.
- **Shares of read**: code viewed is the largest kind, at 45% to 65%; command output, mostly tests, comes next at 20% to 35%; search results take 10% to 20%; and 10% to 25% of what is read is content read again.
- **Between the scaffolds**: Claude Code reads more in total, because its file tool returns long spans by default. Its ceiling is no more than 10 points above swelike-py's.
- **What would surprise me**: a ceiling below 50% for either scaffold, or command output above code viewed. The first would mean most of what is read is the edited code itself. The second would mean a language surface can touch less than half of the reading.

## Why it is a ceiling, said before the result

"Needed" knows the final change in advance, which no agent does. An agent must look before it knows where to look. The number bounds what any surface could save on this one part of the cost, for Python repositories and tasks of this kind. It is not an estimate of what TRAMA will save.
