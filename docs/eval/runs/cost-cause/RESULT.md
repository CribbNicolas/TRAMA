# Result: what makes TRAMA's thinking long

Run `cost-cause`, [T-027](../../../tasks/T-027-the-cost-of-writing.md), part 2. Opus 5.5 through Claude Code 2.1.355, the eleven fixed tasks, ten arms, one sample: 110 cells, 121 calls, 101,475 output tokens. The floor and the model were the same at the end as at the start. The base is run `trama-first`, two samples at high effort. MEASURED: `python3 tools/eval/arms.py docs/eval/runs/cost-cause --base docs/eval/runs/trama-first`; TRAMA's answers judged by `tools/evaluator/judge.py`.

| Arm | Right | With a correction | Without thinking | Generated per cell | of it thinking | Seconds | Over its base | Over Python, same variant |
|---|---:|---:|---:|---:|---:|---:|---|---|
| python (base) | 22 of 22 | 0 | 11 of 22 | 595 | 214 | 7 | – | – |
| rust (base) | 22 of 22 | 0 | 6 of 22 | 787 | 288 | 8 | – | 1.31 (1.05 to 1.63) |
| trama (base) | 22 of 22 | 0 | 0 of 22 | 1,427 | 873 | 14 | – | 2.73 (2.01 to 3.70) |
| trama@medium | 11 of 11 | 2 | 2 of 11 | 1,390 | 697 | 14 | 0.76 (0.57 to 1.02) | 2.21 (1.50 to 3.24) |
| python@medium | 11 of 11 | 0 | 7 of 11 | 628 | 240 | 8 | 0.94 (0.82 to 1.07) | – |
| trama@low | 11 of 11 | 3 | 4 of 11 | 818 | 245 | 9 | 0.43 (0.32 to 0.58) | 1.72 (1.29 to 2.29) |
| python@low | 11 of 11 | 0 | 9 of 11 | 395 | 85 | 6 | 0.69 (0.61 to 0.77) | – |
| python@long | 11 of 11 | 0 | 4 of 11 | 577 | 230 | 7 | 0.92 (0.81 to 1.06) | – |
| trama@settled | 11 of 11 | 0 | 1 of 11 | 1,131 | 653 | 11 | 0.72 (0.57 to 0.93) | 1.97 (1.36 to 2.87) |
| trama@checked | 11 of 11 | 3 | 0 of 11 | 1,355 | 741 | 13 | 0.85 (0.69 to 1.05) | 2.32 (1.58 to 3.41) |
| trama@direct | 11 of 11 | 2 | 7 of 11 | 1,127 | 520 | 12 | 0.69 (0.49 to 0.98) | 1.89 (1.15 to 3.08) |
| trama@conversation | 11 of 11 | 1 | 1 of 11 | 1,222 | 643 | 12 | 0.56 (0.40 to 0.80) | 1.78 (1.13 to 2.81) |
| python@conversation | 11 of 11 | 0 | 4 of 11 | 581 | 227 | 8 | 0.86 (0.75 to 0.99) | – |

Right counts the last answer of each cell. "Over" is the ratio of tokens generated, corrections included, with its 95% interval over tasks. One sample per arm: neighbouring arms are not told apart.

## What it says

- **The excess can be cut without losing right answers**: 77 of 77 in TRAMA are right, at every effort. **No arm reaches the target of 1.25 times Python**; the nearest is 1.72, at low effort.
- **Effort is the strongest lever (C1)**, and it narrows the distance to Python: 2.73 at high, 2.21 at medium, 1.72 at low. The intervals overlap.
- **The length of the system text is not a cause (C2)**: Python with a long reference generated 0.92 of its base.
- **Doubts cost (C4)**: a reference that settles the doubts seen, no shorter, gives 0.72, with every first answer accepted. It was partly made to measure for these tasks.
- **Drafting costs (C7)**: told not to draft, 0.69, and 7 of 11 answers with no thinking.
- **Habit counts (C6)**: in one conversation 0.56, against 0.86 in Python. No answer carried laws there. How much is learning and how much the order of the tasks cannot be told.
- **Having a checker (C3)** gives 0.85, an interval that includes no effect.

## When it thinks less, it writes by habit, and TRAMA refuses it

At high effort none of 33 first answers was refused (22 of the base, 11 of `trama@settled`). In the other arms 11 of 66 were:

| First answers | What it wrote | Example |
|---:|---|---|
| 8 | the type of a variable | `var total: Int = 0` |
| 2 | `return` as the value of a `match` arm (one of them also has the row above) | `Some(rest) => return Some(...)` |
| 1 | an escaped quote inside an interpolation | `"{join(a, \"\")}"` |
| 1 | `+` between texts | `a + "\|" + b` |

Each cost a whole second answer. Counting first answers alone, low effort would be 1.52 times Python and `direct` 1.69; that is a bound on what accepting these forms could give, not a measurement of it.

**The type of a variable is the clearest case**: the model writes it by habit, it is not ambiguous, and refusing it buys nothing the checker needs. There is a precedent: a `try` written by habit is accepted and dropped ([ADR-0003](../../../../spec/adr/0003-short-input-elaborated-canonical-text.md)). The same record rejects optional annotations *kept* as written. Accepting them changes the grammar and is the creator's decision.

## Against the expectation

Right about effort (0.43 for 0.50; the ratios to Python, 2.21 and 1.72 for 2.1 and 1.7), `checked` (0.85) and `direct` (0.69 for 0.65). Wrong about: the long reference, which did not cost at all; `settled` and `conversation`, which gave more than expected; and the refusals, which were not foreseen. That C7 would weigh more than effort was wrong: effort weighs more.
