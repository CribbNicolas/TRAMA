# Expectation: the functions short programs use most, added to Hebra

Written and committed before any call of this run and of its pair [`library-fixed`](../library-fixed/expectation.md) ([T-027](../../../tasks/T-027-the-cost-of-writing.md), part 3, third trial). The confirmation set, two samples, three arms at each effort: `python`, `trama@hebra-nat`, `trama@hebra-lib`. 132 cells.

| Tokens generated | High effort | Low effort |
|---|---:|---:|
| `hebra-nat` over `python` | 1.18 | 1.25 |
| `hebra-lib` over `python` | 1.10 | 1.15 |
| `hebra-lib` over `hebra-nat` | 0.93 | 0.92 |

- The gain is expected in `rotational-cipher`, and little elsewhere. `word-count` stays dear.
- The names were chosen by counting other programs, but two of these answers had been read by then, and `ord` was missed in one: for that task the gain is an upper bound.
- At least 21 of 22 answers right in every arm, and at most 1 refused.
- A library that gives less than 3% on both sets is not worth its reference for these tasks. It may still be for others, and that is said without a measurement.
