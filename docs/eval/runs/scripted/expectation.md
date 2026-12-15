# Expectation: the scripted run

This run calls no model. The `scripted` provider replays answers made from the reference solutions of the fixed set (`tools/eval/providers/scripted.py`, `make`), so that the runner can be checked on every pull request ([T-009](../../../tasks/T-009-runner-and-yardsticks.md), "The controls").

- **Sample 1** answers with the reference. Every cell is solved in one attempt.
- **Sample 2** answers first with no code, then with the reference broken in one line, then with the reference.
  - A cell whose broken copy fails an example takes three attempts and is solved.
  - A cell whose broken copy passes every example stops at the second attempt and is not solved, because the hidden vectors catch it.
  - Either way the first answer counts as one answer with no code.

`SUMMARY.md` beside this file is what `summarise.py` writes for it. `tools/eval/test_runner.py` plays the run again into a temporary directory and requires the same summary, byte for byte.
