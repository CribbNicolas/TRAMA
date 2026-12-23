# Result: the handicap of Hebra shrinks as the model grows

[T-028](../../../tasks/T-028-errors-and-iterations.md), part 2, against its [expectation](../models-haiku-fixed/expectation.md). Claude Code 2.1.356, high effort, two samples. MEASURED: `python3 tools/studies/library/models.py`, `tools/evaluator/judge.py` for Hebra's answers. Opus 5.5 is that of runs `library` and `library-fixed`, with the same tasks and reference.

| Model | Tasks | Tokens, Hebra over Python | Seconds | Python, tokens for a task | Hebra, tokens for a task |
|---|---|---|---|---:|---:|
| Haiku 5.5 | 11 new | 2.63 (1.76 to 3.91) | 1.50 (1.19 to 1.90) | 1,053 | 2,391 |
| Sonnet 5.6 | 11 new | 1.34 (1.00 to 1.81) | 1.22 (0.93 to 1.60) | 403 | 574 |
| Sonnet 5.6 | 11 first | 1.33 (1.04 to 1.70) | 1.21 (1.04 to 1.42) | 787 | 978 |
| Sonnet 5.6 | all 22 | 1.34 (1.12 to 1.59) | 1.22 (1.06 to 1.41) | 595 | 776 |
| Opus 5.5 | 11 new | 1.26 (0.87 to 1.82) | 1.10 (0.85 to 1.43) | 263 | 388 |
| Opus 5.5 | 11 first | 1.30 (1.07 to 1.57) | 1.22 (1.07 to 1.38) | 595 | 868 |
| Opus 5.5 | all 22 | 1.28 (1.06 to 1.55) | 1.16 (1.02 to 1.32) | 429 | 628 |
| Opus 5.6 | 11 new | 0.94 (0.69 to 1.27) | 1.01 (0.86 to 1.19) | 284 | 282 |
| Opus 5.6 | 11 first | 1.13 (0.77 to 1.65) | 1.20 (0.78 to 1.84) | 590 | 682 |
| Opus 5.6 | all 22 | 1.03 (0.82 to 1.29) | 1.10 (0.89 to 1.36) | 437 | 482 |

| Right at the end | Python | Hebra | Hebra, refused at first |
|---|---:|---:|---:|
| Haiku 5.5, 11 new tasks | 22 of 22 | 20 of 22 | 1 of 22 |
| Sonnet 5.6 | 44 of 44 | 44 of 44 | 3 of 44 |
| Opus 5.6 | 44 of 44 | 44 of 44 | 1 of 44 |

- **The trend is the one the project needs**: 2.63 for Haiku 5.5, 1.34 for Sonnet 5.6, 1.03 for Opus 5.6, and 1.28 for Opus 5.5 before it. For the latest model Hebra costs what Python costs; the interval, 0.82 to 1.29, does not show that it costs less.
- **What shrinks is the thinking**, which is nearly gone in Opus 5.6: 35 of its 44 answers in Hebra have none, and 31 of 44 in Python.
- **Quality is not shown to be better in any model.** Python is right in every answer of these runs, and Hebra in all but two.
- **The language is part of the cause of those two**, both of Haiku in `largest-series-product`. It turned a letter into a number with `ord(c) - 48`, which accepts any letter; Python's usual `int(c)` fails on one. Hebra has `parse_int`, which fails too, and did not lead the model to it. `ord` came in with the last library.

## Against the expectation

Sonnet and Opus did better than expected in cost (1.4 and 1.2) and in answers accepted at first. Haiku cost more than expected (2.0) and was right more often. Three models of one family are few points, and they differ in more than power.

## What was not run

Haiku on the eleven first tasks with two samples: its projection passed the ceiling. It was played with one sample in `models-haiku-fixed-one`, and that run too stopped at its ceiling, after seven tasks of eleven (all in the order of the names, so none was chosen):

| Arm | Right | With a correction | Without thinking | Generated per cell | of it thinking | Seconds | Over its base | Over Python, same variant |
|---|---:|---:|---:|---:|---:|---:|---|---|
| python | 6 of 7 | 0 | 0 of 7 | 4,680 | 4,185 | 22 | – | – |
| trama@hebra-lib | 6 of 7 | 1 | 0 of 7 | 5,878 | 5,426 | 26 | – | 1.85 (1.11 to 3.09) |

Both wrong answers are in `save-the-cow`, one in each language, and both pass the examples: here Haiku is wrong in Python as well.
