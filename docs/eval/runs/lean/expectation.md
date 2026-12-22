# Expectation: what TRAMA writes that Python does not, taken away

Written and committed before any call of this run ([T-027](../../../tasks/T-027-the-cost-of-writing.md), part 3, second trial), and before the end of run `combined`: 14 of its 22 cells were played, 5 with a refusal, and its ratios had not been computed. Two arms of the eleven fixed tasks, one sample each. Over the first trial they add: laws only when asked for, one type for whole numbers, `pow` and `abs`, `=> return x` as an arm of a `match`, `+` between texts, and a short block on one line.

The reference teaches none of the accepted variants: a type on a variable, `=> return x` and `+` between texts are taken when they come and not mentioned (the creator). The first trial did mention the first.

| Arm | Over Python at the same effort | Text without comments of the program, over Python | First answers refused |
|---|---:|---:|---:|
| `trama@lean` | 1.4 | 1.1 | at most 1 of 11 |
| `trama@lean+low` | 1.3 | 1.1 | at most 1 of 11 |

- Right answers: at least 10 of 11 in each.
- **The target of 1.25 may be reached at low effort and is not expected at high.**
- One type for whole numbers is kept only for a clear gain. This run does not separate it from the rest: if the arm does well, it is tried again with `Nat` and `Int` apart.
- Every change here was found by looking at these same eleven tasks. A gain is an upper bound until it holds on new ones.
