# Summary of run `trama-first`

- Set: fixed; languages: python, rust, trama; samples: 2.
- Called: 2.1.355 (Claude Code) (claude_code); model claude-opus-5-5 at effort high; models reported: claude-opus-5-5.
- Cells: 66 done, 0 thrown away; calls: 66 kept, 0 thrown away, of which 0 failed (0 with no usage known).
- Output tokens: 61,809 of the ceiling of 150,000.

## Per language

| Measure | python | rust | trama |
|---|---:|---:|---:|
| Attempts to pass the examples, mean | 1.00 | 1.00 | 1.00 |
| What a correction adds (input tokens), mean | – | – | – |
| Tokens generated per cell, mean | 594.91 | 787.27 | 1,427.32 |
| Cost per cell, Claude Code's estimate (USD), mean | 0.0174 | 0.0214 | 0.0356 |
| Solved | 22 of 22 | 22 of 22 | not judged |
| Cells with at least one correction | 0 of 22 | 0 of 22 | 0 of 22 |
| Cells that never passed the examples, whose attempts are the limit | 0 | 0 | 0 |
| Answers with no code | 0 | 0 | 0 |
| Added vectors passed, apart from the verdict | 8 of 8 | 8 of 8 | 0 of 0 |

## TRAMA: judged by the parser alone

Nothing executes TRAMA: an answer that parses may still be wrong, and none is called solved.

- First attempts that parse: 22 of 22; sample 1: 11 of 11; sample 2: 11 of 11.
- First attempts that parse and use no name that nothing defines: 22 of 22.
- Return types are 2.6% of the characters of the first programs; refused for lack of one (T1016): 0 answers.
- What the reference costs to carry: 3,311 more input tokens in a first call than Python's, mean.

Tokens generated on the first attempt, the geometric mean over tasks of the per-task ratio:

| Ratio | Answers counted | Tasks | Ratio | 95% interval | Reading |
|---|---|---:|---:|---|---|
| TRAMA over Python | all | 11 | 2.73 | 2.01 to 3.70 | a difference above a quarter, with the interval on one side of 1 |
| TRAMA over Python | parse, with no unknown name | 11 | 2.73 | 2.01 to 3.70 | a difference above a quarter, with the interval on one side of 1 |
| TRAMA over Rust | all | 11 | 2.08 | 1.60 to 2.71 | a difference above a quarter, with the interval on one side of 1 |
| TRAMA over Rust | parse, with no unknown name | 11 | 2.08 | 1.60 to 2.71 | a difference above a quarter, with the interval on one side of 1 |

### Where answers broke, every attempt

No answer was rejected.

### Names reached for, every attempt that parses

None.

## Rust over Python

The geometric mean over tasks of the per-task ratio, with its 95% interval (Student's t on the per-task log ratios). A difference above a quarter is acted on only when the interval lies on one side of 1 (T-009, "Reading the result").

| Measure | Tasks | Ratio | 95% interval | Reading |
|---|---:|---:|---|---|
| Attempts to pass the examples | 11 | 1.00 | 1.00 to 1.00 | no difference above a quarter: the interval lies within a quarter of 1 |
| What a correction adds (input tokens) | 0 | – | – | too few tasks |
| Tokens generated per cell | 11 | 1.31 | 1.05 to 1.63 | a difference above a quarter, with the interval on one side of 1 |
| Cost per cell, Claude Code's estimate (USD) | 11 | 1.19 | 1.05 to 1.35 | neither: the interval reaches past a quarter, and does not lie on one side of 1 |
| Solved, share of cells | – | – | – | Python 1.00, Rust 1.00 |

## The run's own noise: sample 1 over sample 2

Reported as a description; it decides nothing (T-009, "The controls").

| Language | Measure | Tasks | Ratio |
|---|---|---:|---:|
| python | generated | 11 | 1.10 |
| python | attempts | 11 | 1.00 |
| rust | generated | 11 | 1.02 |
| rust | attempts | 11 | 1.00 |
| trama | generated | 11 | 1.13 |
| trama | attempts | 11 | 1.00 |

## Per task

| Task | python: solved, tokens generated | rust: solved, tokens generated | trama: solved, tokens generated |
|---|---|---|---|
| alphametics | 2 of 2, 1,376 | 2 of 2, 1,402 | not judged, 3,402 |
| armstrong-numbers | 2 of 2, 122 | 2 of 2, 240 | not judged, 895 |
| bob | 2 of 2, 278 | 2 of 2, 262 | not judged, 644 |
| camicia | 2 of 2, 1,708 | 2 of 2, 2,426 | not judged, 3,714 |
| isogram | 2 of 2, 118 | 2 of 2, 124 | not judged, 350 |
| pig-latin | 2 of 2, 289 | 2 of 2, 704 | not judged, 1,358 |
| save-the-cow | 2 of 2, 946 | 2 of 2, 1,298 | not judged, 1,777 |
| state-of-tic-tac-toe | 2 of 2, 662 | 2 of 2, 1,054 | not judged, 982 |
| sublist | 2 of 2, 300 | 2 of 2, 246 | not judged, 614 |
| sum-of-multiples | 2 of 2, 160 | 2 of 2, 211 | not judged, 578 |
| yacht | 2 of 2, 585 | 2 of 2, 694 | not judged, 1,387 |

## Floor and pilot

- calibration.json: 2.1.355 (Claude Code); usage per call, cost running total; floor 635 then 635; context check clean.
- calibration-end.json: 2.1.355 (Claude Code); usage per call, cost running total; floor 635 then 635; context check clean.
- The floor is flat: yes.
- Pilot: projected 93,765 output tokens for 66 cells; the run took 61,809 for 66.
