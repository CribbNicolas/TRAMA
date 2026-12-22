# Summary of run `first`

- Set: fixed; languages: python, rust; samples: 2.
- Called: 2.1.349 (Claude Code) (claude_code); model claude-opus-5-5 at effort high; models reported: claude-opus-5-5.
- Cells: 44 done, 0 thrown away; calls: 44 kept, 0 thrown away, of which 0 failed (0 with no usage known).
- Output tokens: 30,197 of the ceiling of 150,000.

## Per language

| Measure | python | rust |
|---|---:|---:|
| Attempts to pass the examples, mean | 1.00 | 1.00 |
| What a correction adds (input tokens), mean | – | – |
| Tokens generated per cell, mean | 679.55 | 693.05 |
| Cost per cell, Claude Code's estimate (USD), mean | 0.0189 | 0.0193 |
| Solved | 22 of 22 | 22 of 22 |
| Cells with at least one correction | 0 of 22 | 0 of 22 |
| Cells that never passed the examples, whose attempts are the limit | 0 | 0 |
| Answers with no code | 0 | 0 |
| Added vectors passed, apart from the verdict | 8 of 8 | 8 of 8 |

## Rust over Python

The geometric mean over tasks of the per-task ratio, with its 95% interval (Student's t on the per-task log ratios). A difference above a quarter is acted on only when the interval lies on one side of 1 (T-009, "Reading the result").

| Measure | Tasks | Ratio | 95% interval | Reading |
|---|---:|---:|---|---|
| Attempts to pass the examples | 11 | 1.00 | 1.00 to 1.00 | no difference above a quarter: the interval lies within a quarter of 1 |
| What a correction adds (input tokens) | 0 | – | – | too few tasks |
| Tokens generated per cell | 11 | 1.15 | 0.96 to 1.38 | neither: the interval reaches past a quarter, and does not lie on one side of 1 |
| Cost per cell, Claude Code's estimate (USD) | 11 | 1.08 | 0.97 to 1.20 | no difference above a quarter: the interval lies within a quarter of 1 |
| Solved, share of cells | – | – | – | Python 1.00, Rust 1.00 |

## The run's own noise: sample 1 over sample 2

Reported as a description; it decides nothing (T-009, "The controls").

| Language | Measure | Tasks | Ratio |
|---|---|---:|---:|
| python | generated | 11 | 1.14 |
| python | attempts | 11 | 1.00 |
| rust | generated | 11 | 1.02 |
| rust | attempts | 11 | 1.00 |

## Per task

| Task | python: solved, tokens generated | rust: solved, tokens generated |
|---|---|---|
| alphametics | 2 of 2, 1,572 | 2 of 2, 1,310 |
| armstrong-numbers | 2 of 2, 156 | 2 of 2, 236 |
| bob | 2 of 2, 198 | 2 of 2, 263 |
| camicia | 2 of 2, 2,221 | 2 of 2, 1,904 |
| isogram | 2 of 2, 130 | 2 of 2, 124 |
| pig-latin | 2 of 2, 264 | 2 of 2, 480 |
| save-the-cow | 2 of 2, 1,079 | 2 of 2, 1,095 |
| state-of-tic-tac-toe | 2 of 2, 850 | 2 of 2, 1,046 |
| sublist | 2 of 2, 302 | 2 of 2, 241 |
| sum-of-multiples | 2 of 2, 144 | 2 of 2, 212 |
| yacht | 2 of 2, 558 | 2 of 2, 712 |

## Floor and pilot

- calibration.json: 2.1.349 (Claude Code); usage per call, cost running total; floor 591 then 591; context check clean.
- calibration-rejected.json: 2.1.349 (Claude Code); usage per call, cost running total; floor 601 then 603; context check markers TRAMA.
- calibration-end.json: 2.1.349 (Claude Code); usage per call, cost running total; floor 591 then 591; context check clean.
- The floor is flat: yes.
- Pilot: projected 104,655 output tokens for 44 cells; the run took 30,197 for 44.
