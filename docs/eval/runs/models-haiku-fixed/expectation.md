# Expectation: Python and Hebra with three models

Written and committed before any call ([T-028](../../../tasks/T-028-errors-and-iterations.md), part 2). It covers the six runs `models-{haiku,sonnet,opus}-{fixed,confirm}`: Haiku 5.5, Sonnet 5.6 and Opus 5.6 at high effort, on the 22 small tasks, `python` and `trama@hebra-lib`, two samples. 88 cells for each model, at most four attempts each, corrected with the examples that fail. Asked for by the creator, who raised the size of the test and added the two smaller models. Each run keeps the ceiling of 150,000 output tokens.

| | Haiku 5.5 | Sonnet 5.6 | Opus 5.6 |
|---|---:|---:|---:|
| Python, right at the end, of 44 | 42 | 44 | 44 |
| Python, right at the first attempt | 39 | 43 | 44 |
| Hebra, right at the end | 34 | 42 | 44 |
| Hebra, accepted and right at the first attempt | 24 | 38 | 43 |
| Tokens generated, Hebra over Python | 2.0 | 1.4 | 1.2 |

- **A smaller model is expected to do worse in Hebra than in Python**, for it has never seen the language: most failures should be texts refused, not wrong answers.
- **What would favour the language**: fewer wrong answers that run in Hebra than in Python, in any model.
- **What the creator asked to see**: whether the handicap shrinks from Haiku to Sonnet to Opus. If it does, the next models should pay less still. Three models are three points, and differ in more than power.
- Opus 5.6 is compared with Opus 5.5 on the same tasks (runs `library` and `library-fixed`); other tasks for it come in part 3.
