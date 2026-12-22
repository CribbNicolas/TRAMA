# Result: what TRAMA writes that Python does not, taken away

Run `lean`, [T-027](../../../tasks/T-027-the-cost-of-writing.md), part 3, second trial. Opus 5.5 through Claude Code 2.1.356, the eleven fixed tasks, two arms, one sample: 22 cells, 22 calls. MEASURED: `python3 tools/eval/arms.py docs/eval/runs/lean --base docs/eval/runs/trama-first docs/eval/runs/cost-cause`; judged by `tools/evaluator/judge.py`. The text is counted with o200k_base, comments included.

| Arm | Right | With a correction | Without thinking | Generated per cell | of it thinking | Seconds | Over its base | Over Python, same variant |
|---|---:|---:|---:|---:|---:|---:|---|---|
| python (base) | 22 of 22 | 0 | 11 of 22 | 595 | 214 | 7 | – | – |
| rust (base) | 22 of 22 | 0 | 6 of 22 | 787 | 288 | 8 | – | 1.31 (1.05 to 1.63) |
| trama (base) | 22 of 22 | 0 | 0 of 22 | 1,427 | 873 | 14 | – | 2.73 (2.01 to 3.70) |
| trama@lean | 11 of 11 | 0 | 6 of 11 | 836 | 435 | 9 | 0.44 (0.33 to 0.58) | 1.20 (0.92 to 1.57) |
| trama@lean+low | 11 of 11 | 0 | 8 of 11 | 470 | 106 | 6 | 0.31 (0.23 to 0.41) | 1.22 (1.11 to 1.33) |

| | High effort | Low effort |
|---|---:|---:|
| Text of the program over Python's | 0.99 | 1.17 |
| The same in `trama-first` and at low effort in `cost-cause` | 1.61 | 1.25 |
| Generated, over the first trial | 0.61 (0.46 to 0.80) | 0.73 (0.53 to 0.98) |

- **1.20 and 1.22 times Python: at the target of 1.25**, where 1.4 and 1.3 were expected. TRAMA generated 2.73 times Python before any change.
- **Every first answer was accepted, and all 22 are right.** No law was written.
- **The text is as long as Python's at high effort.** What is left there is thinking, in five tasks: `alphametics`, `armstrong-numbers`, `camicia`, `save-the-cow` and `sum-of-multiples`. The other six had none.

## What this does not show yet

- **These are the tasks the changes were made from.** `pow` is in the prelude because of one of them. It is an upper bound until it holds on others.
- **The arms were not told the same.** TRAMA was told not to draft the program while thinking and Python was not. Python with the same line has to be measured before 1.20 is quoted as a comparison of languages.
- **One sample, and wide intervals**: at high effort it goes from 0.92 to 1.57.
- **Six changes at once.** Which of them matter is not known; one type for whole numbers is the one that costs a guarantee, and it has to be measured apart.
- **The language of this run is not the one specified.** It exists in the evaluator only.
