# Result: long programs are right in both languages, and Hebra costs half as much again

Runs `hard-opus-one` and `hard-sonnet`, [T-028](../../../tasks/T-028-errors-and-iterations.md), part 3, against the [expectation](../hard-opus/expectation.md). Seven tasks of many rules, 64 inputs each, one sample, high effort. MEASURED: `tools/eval/arms.py`, `node tools/measure_run.mjs`.

## Opus 5.6

| Arm | Right | With a correction | Without thinking | Generated per cell | of it thinking | Seconds | Over its base | Over Python, same variant |
|---|---:|---:|---:|---:|---:|---:|---|---|
| python | 7 of 7 | 0 | 0 of 7 | 3,428 | 854 | 25 | – | – |
| trama@hebra-lib | 7 of 7 | 1 | 0 of 7 | 5,488 | 1,945 | 41 | – | 1.60 (1.36 to 1.89) |

## Sonnet 5.6

| Arm | Right | With a correction | Without thinking | Generated per cell | of it thinking | Seconds | Over its base | Over Python, same variant |
|---|---:|---:|---:|---:|---:|---:|---|---|
| python | 7 of 7 | 0 | 0 of 7 | 3,930 | 1,474 | 23 | – | – |
| trama@hebra-lib | 7 of 7 | 0 | 0 of 7 | 5,482 | 2,589 | 32 | – | 1.42 (1.31 to 1.53) |

- **Every answer is right, in both languages and both models**, 28 of 28. No language can be seen to avoid an error where there is none.
- **Hebra can be written at this length from its reference**: 13 of 14 programs accepted at the first attempt, of 137 lines and more in Sonnet, where 12 of 21 were expected over three samples. The one refused was right: the checker asked for a type before the text had given it. With that repaired it passes the 64 inputs.
- **The tie of Opus 5.6 on small tasks (1.03) does not hold here: 1.60 (1.36 to 1.89).** Sonnet 5.6 is at 1.42 (1.31 to 1.53). So the smaller model is not dearer than the larger here, and the trend seen on small tasks is not seen on these.
- **Both parts cost more.** Opus thinks 13,335 tokens against 5,976 and writes program texts of 15,357 against 12,572 (o200k_base). Hebra has fewer lines and more tokens.

## What was not run

Opus with two samples (`hard-opus`): its projection was 171,410 output tokens. Haiku: 30,545 output tokens for its first answer, in Python, and the runner stopped before the second.

## What the programs showed

| Seen | What is done in `hebra-long` |
|---|---|
| A field read before the text says of what: a right program refused | read at the end of the function, `with` too |
| `out = push(out, x)`, 29 times in the first eight programs | `out += [x]` is taught, `+` joins lists |
| Lists kept beside a map to go through it or take from it | `keys`, `values`, `remove` |
| `x // 2` is `x` and a comment: a wrong result with no word said. In no answer of 459, and found by trying | refused, with what to write |
| `ord(c) - 48` takes a letter for a digit: the two wrong answers of Haiku | one line of the reference points to `parse_nat` |

With these rules every saved answer in `hebra-lib` that was right is still right.
