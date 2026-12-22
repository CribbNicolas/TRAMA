# Summary of run `loop-gate`

- Set: loop/fixed; languages: python; samples: 1.
- Called: 2.1.355 (Claude Code) (claude_code); model claude-opus-5-5 at effort high; models reported: claude-opus-5-5.
- Cells: 12 done, 0 thrown away; calls: 12 kept, 0 thrown away, of which 0 failed (0 with no usage known).
- Output tokens: 9,988 of the ceiling of 150,000.

## Per language

| Measure | python |
|---|---:|
| Attempts to pass the examples, mean | 1.00 |
| What a correction adds (input tokens), mean | – |
| Tokens generated per cell, mean | 832.33 |
| Cost per cell, Claude Code's estimate (USD), mean | 0.0336 |
| Solved | 12 of 12 |
| Cells with at least one correction | 0 of 12 |
| Cells that never passed the examples, whose attempts are the limit | 0 |
| Answers with no code | 0 |

## Floor and pilot

- calibration.json: 2.1.355 (Claude Code); usage per call, cost running total; floor 635 then 635; context check clean.
- calibration-end.json: 2.1.355 (Claude Code); usage per call, cost running total; floor 635 then 635; context check clean.
- The floor is flat: yes.
- Pilot: projected 13,875 output tokens for 12 cells; the run took 9,988 for 12.
