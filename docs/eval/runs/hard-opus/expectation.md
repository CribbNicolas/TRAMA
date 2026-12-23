# Expectation: programs of 150 lines and more, with Hebra and without

Written and committed before any call ([T-028](../../../tasks/T-028-errors-and-iterations.md), part 3). It covers `hard-opus` (two samples), `hard-sonnet` and `hard-haiku` (one each): the seven tasks of [`hard-make`](../hard-make/RESULT.md), `python` and `trama@hebra-lib`, high effort, 60 hidden inputs for each task. Each run has its ceiling of 150,000 output tokens.

| | Opus 5.6 | Sonnet 5.6 | Haiku 5.5 |
|---|---:|---:|---:|
| Python, right at the end | 14 of 14 | 6 of 7 | 4 of 7 |
| Hebra, right at the end | 13 of 14 | 5 of 7 | 2 of 7 |
| Hebra, accepted at the first attempt | 9 of 14 | 3 of 7 | 1 of 7 |
| Tokens generated, Hebra over Python | 1.3 | 1.6 | 2.5 |

- Programs ten times longer give more places to be refused, and the reference was written for short ones. A longer text also has more declared records and types, which Hebra asks for and Python does not.
- **What would favour the language**: in Sonnet or Haiku, fewer wrong answers that run in Hebra than in Python.
- `plan` and `tool`, reserved by TRAMA and with no use in Hebra, are names from here on: a field of `phone-billing` is called `plan`, and one answer of `sonnet-fixed` had been refused for it. The model is not told.
- The tasks were made by Opus 5.6 in Python, which may suit Python.
