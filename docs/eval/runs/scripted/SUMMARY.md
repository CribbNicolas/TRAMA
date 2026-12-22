# Summary of run `scripted`

- Set: fixed; languages: python, rust; samples: 2.
- Called: scripted 1 (scripted); model claude-opus-5-5 at effort high; models reported: claude-opus-5-5.
- Cells: 44 done, 0 thrown away; calls: 88 kept, 0 thrown away, of which 0 failed (0 with no usage known).
- Output tokens: 13,636 of the ceiling of 150,000.

## Per language

| Measure | python | rust |
|---|---:|---:|
| Attempts to pass the examples, mean | 2.00 | 2.00 |
| What a correction adds (input tokens), mean | 121.23 | 144.64 |
| Tokens generated per cell, mean | 275.91 | 343.91 |
| Cost per cell, Claude Code's estimate (USD), mean | 0.0040 | 0.0048 |
| Solved | 22 of 22 | 22 of 22 |
| Cells with at least one correction | 11 of 22 | 11 of 22 |
| Cells that never passed the examples, whose attempts are the limit | 0 | 0 |
| Answers with no code | 11 | 11 |
| Added vectors passed, apart from the verdict | 8 of 8 | 8 of 8 |

## Rust over Python

The geometric mean over tasks of the per-task ratio, with its 95% interval (Student's t on the per-task log ratios). A difference above a quarter is acted on only when the interval lies on one side of 1 (T-009, "Reading the result").

| Measure | Tasks | Ratio | 95% interval | Reading |
|---|---:|---:|---|---|
| Attempts to pass the examples | 11 | 1.00 | 1.00 to 1.00 | no difference above a quarter: the interval lies within a quarter of 1 |
| What a correction adds (input tokens) | 11 | 1.13 | 0.98 to 1.30 | neither: the interval reaches past a quarter, and does not lie on one side of 1 |
| Tokens generated per cell | 11 | 1.16 | 0.92 to 1.45 | this size does not resolve a quarter; the spread asks for about 12 tasks |
| Cost per cell, Claude Code's estimate (USD) | 11 | 1.13 | 0.99 to 1.28 | neither: the interval reaches past a quarter, and does not lie on one side of 1 |
| Solved, share of cells | – | – | – | Python 1.00, Rust 1.00 |

## The run's own noise: sample 1 over sample 2

Reported as a description; it decides nothing (T-009, "The controls").

| Language | Measure | Tasks | Ratio |
|---|---|---:|---:|
| python | generated | 11 | 0.48 |
| python | attempts | 11 | 0.33 |
| rust | generated | 11 | 0.48 |
| rust | attempts | 11 | 0.33 |

## Per task

| Task | python: solved, tokens generated | rust: solved, tokens generated |
|---|---|---|
| alphametics | 2 of 2, 567 | 2 of 2, 816 |
| armstrong-numbers | 2 of 2, 74 | 2 of 2, 129 |
| bob | 2 of 2, 177 | 2 of 2, 206 |
| camicia | 2 of 2, 531 | 2 of 2, 724 |
| isogram | 2 of 2, 75 | 2 of 2, 83 |
| pig-latin | 2 of 2, 202 | 2 of 2, 321 |
| save-the-cow | 2 of 2, 384 | 2 of 2, 446 |
| state-of-tic-tac-toe | 2 of 2, 348 | 2 of 2, 446 |
| sublist | 2 of 2, 174 | 2 of 2, 170 |
| sum-of-multiples | 2 of 2, 116 | 2 of 2, 58 |
| yacht | 2 of 2, 388 | 2 of 2, 384 |

## Floor and pilot

- calibration.json: scripted 1; usage per call, cost per call; floor 127 then 127; context check clean.
- calibration-end.json: scripted 1; usage per call, cost per call; floor 127 then 127; context check clean.
- The floor is flat: yes.
- Pilot: projected 14,267 output tokens for 44 cells; the run took 13,636 for 44.
