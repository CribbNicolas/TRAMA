# Expectation: tasks of many rules, and how often Opus 5.6 is wrong on them

Written and committed before any call ([T-028](../../../tasks/T-028-errors-and-iterations.md), part 3; `tools/eval/hard.py`). Opus 5.6 at high effort, in every role.

- About 25,000 output tokens for each subject, so the ceiling of 150,000 stops the run at five or six of the twelve. They are taken in the order of the list.
- Half of the statements need an amendment, and four of five subjects are kept.
- **Solvers wrong on a settled statement: 1 in 6.** Below 1 in 20, tasks of this kind do not show errors in Python either, and that is the finding.
- The author shares its model with the solvers, so all three can be wrong in the same way and nothing here would notice.
