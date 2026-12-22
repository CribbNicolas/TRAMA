# Result: Hebra with its library, and the close of the first stage

Runs `library` and [`library-fixed`](../library-fixed/expectation.md), [T-027](../../../tasks/T-027-the-cost-of-writing.md), part 3, third trial. Opus 5.5 through Claude Code 2.1.356, two samples: 132 cells on the confirmation set and 66 on the eleven fixed tasks. MEASURED: `tools/eval/arms.py` on each run, `tools/studies/library/both_sets.py` for both.

## Both sets together

| Hebra, two samples | Tokens generated | Seconds | Dearer than twice Python in |
|---|---|---|---|
| over Python, 22 tasks, high effort | 1.28 (1.06 to 1.55) | 1.16 (1.02 to 1.32) | dominoes, largest-series-product, word-count |
| over Python, 22 tasks, low effort | 1.22 (1.05 to 1.40) | 1.08 (1.01 to 1.14) | word-count |
| over Rust, the 11 fixed tasks, high effort | 0.99 (0.78 to 1.26) | 1.03 (0.86 to 1.23) | |

All 132 answers of Hebra are right, 88 with the library. Three of those 88 were refused at first: two for `.== "X"`, a shorthand that does not exist, and one for `Set(...)`, which has no way to be built.

## The confirmation set

| Arm | Right | With a correction | Without thinking | Generated per cell | of it thinking | Seconds | Over its base | Over Python, same variant |
|---|---:|---:|---:|---:|---:|---:|---|---|
| python | 22 of 22 | 0 | 17 of 22 | 263 | 10 | 4 | – | – |
| trama@hebra-nat | 22 of 22 | 0 | 17 of 22 | 418 | 119 | 6 | – | 1.34 (0.89 to 2.00) |
| trama@hebra-lib | 22 of 22 | 0 | 17 of 22 | 388 | 110 | 5 | – | 1.26 (0.87 to 1.82) |
| python@low | 22 of 22 | 0 | 22 of 22 | 215 | 0 | 4 | – | – |
| trama@hebra-nat+low | 22 of 22 | 0 | 19 of 22 | 281 | 22 | 4 | – | 1.28 (0.96 to 1.71) |
| trama@hebra-lib+low | 22 of 22 | 0 | 22 of 22 | 238 | 0 | 4 | – | 1.12 (0.85 to 1.48) |

Over `hebra-nat`, the library gives 0.94 (0.78 to 1.14) at high effort and 0.87 (0.76 to 1.00) at low.

## The fixed set

| Arm | Right | With a correction | Without thinking | Generated per cell | of it thinking | Seconds | Over its base | Over Python, same variant |
|---|---:|---:|---:|---:|---:|---:|---|---|
| python (base) | 22 of 22 | 0 | 11 of 22 | 595 | 214 | 7 | – | – |
| rust (base) | 22 of 22 | 0 | 6 of 22 | 787 | 288 | 8 | – | 1.31 (1.05 to 1.63) |
| trama (base) | 22 of 22 | 0 | 0 of 22 | 1,427 | 873 | 14 | – | 2.73 (2.01 to 3.70) |
| trama@hebra-lib | 22 of 22 | 1 | 14 of 22 | 868 | 400 | 9 | 0.48 (0.35 to 0.64) | 1.30 (1.07 to 1.57) |
| python@low | 22 of 22 | 0 | 18 of 22 | 391 | 84 | 5 | 0.68 (0.61 to 0.76) | – |
| trama@hebra-lib+low | 22 of 22 | 2 | 16 of 22 | 496 | 90 | 6 | 0.33 (0.25 to 0.43) | 1.32 (1.16 to 1.50) |

## What it says

- **The target of 1.25 is met at low effort (1.22) and missed by little at high (1.28).** TRAMA generated 2.73 times Python on the fixed tasks before any change.
- **Second samples were dearer than the first.** With one sample `hebra-nat` gave 1.18 on the confirmation set, and with two others 1.34; the figures of [`confirm`](../confirm/RESULT.md) and [`lean`](../lean/RESULT.md) were lucky, and these replace them.
- **Whether `Nat` and `Int` apart cost something is less clear than `confirm` said**: on the fixed tasks this arm, with them apart, generates 1.08 (0.88 to 1.32) times what `lean` did with one type and one sample. They stay apart by the rule written before that run.
- **Hebra costs what Rust costs** on the tasks where Rust was measured, at high effort only.
- **Against the expectation**: the library gave about what was expected over `hebra-nat`; the ratios to Python, 1.10 and 1.2 expected at high effort, came out at 1.26 and 1.30.

## What is left

- `word-count`: 3.4 times Python, which has regular expressions. `dominoes`, `largest-series-product` and `alphametics` at high effort, where Hebra thinks and Python thinks less or not at all.
- Sets that can be built. `.== x` as an argument was refused in three answers over all the runs.
