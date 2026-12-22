# Result: the repairs make every long program accepted, and save little

Runs `long-opus` and `long-sonnet`, [T-028](../../../tasks/T-028-errors-and-iterations.md), part 3, against the [expectation](expectation.md). MEASURED: `tools/eval/arms.py` with the runs of [`hard-opus-one`](../hard-opus-one/RESULT.md) and `hard-sonnet` as the base. One sample.

## Opus 5.6

| Arm | Right | With a correction | Without thinking | Generated per cell | of it thinking | Seconds | Over its base | Over Python, same variant |
|---|---:|---:|---:|---:|---:|---:|---|---|
| python (base) | 7 of 7 | 0 | 0 of 7 | 3,428 | 854 | 25 | – | – |
| trama@hebra-lib (base) | 7 of 7 | 1 | 0 of 7 | 5,488 | 1,945 | 41 | – | 1.60 (1.36 to 1.89) |
| trama@hebra-long | 7 of 7 | 0 | 0 of 7 | 5,412 | 2,215 | 41 | – | 1.58 (1.44 to 1.72) |

## Sonnet 5.6

| Arm | Right | With a correction | Without thinking | Generated per cell | of it thinking | Seconds | Over its base | Over Python, same variant |
|---|---:|---:|---:|---:|---:|---:|---|---|
| python (base) | 7 of 7 | 0 | 0 of 7 | 3,930 | 1,474 | 23 | – | – |
| trama@hebra-lib (base) | 7 of 7 | 0 | 0 of 7 | 5,482 | 2,589 | 32 | – | 1.42 (1.31 to 1.53) |
| trama@hebra-long | 7 of 7 | 0 | 0 of 7 | 5,167 | 2,275 | 30 | – | 1.33 (1.16 to 1.54) |

- **14 of 14 programs accepted at the first attempt, and right.** 13 were expected.
- **Over `hebra-lib`: 0.98 (0.80 to 1.22) in Opus 5.6 and 0.94 (0.86 to 1.02) in Sonnet 5.6**, near the 0.95 expected and not to be told from nothing with one sample.
- **Over Python: 1.58 (1.44 to 1.72) and 1.33 (1.16 to 1.54).** The repairs are kept because they remove a silent wrong result and the refusal of right programs, and not for the tokens.

So more names in the library and shorter spellings do not close the distance on long programs. Between 41% and 44% of what is generated is thinking, against 25% to 38% in Python.
