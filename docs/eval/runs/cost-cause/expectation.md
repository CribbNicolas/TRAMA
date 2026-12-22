# Expectation: what makes TRAMA's thinking long

Written and committed before any call of this run ([T-027](../../../tasks/T-027-the-cost-of-writing.md), part 2). Ten arms, the eleven fixed tasks, one sample: 110 cells. Base: run `trama-first`, two samples of TRAMA and Python at high effort. Five summaries of the model's thinking were read before writing this, and are why two arms are as they are.

| Arm | Tokens generated, over its base | Why |
|---|---:|---|
| `trama@medium` | 0.70 | thinking is most of the cost and effort governs it |
| `python@medium` | 0.90 | half of its answers have no thinking to lose |
| `trama@low` | 0.50 | |
| `python@low` | 0.80 | |
| `python@long` | 1.10 | the length alone matters little |
| `trama@settled` | 0.85 | fewer doubts, the same draft |
| `trama@checked` | 0.85 | |
| `trama@direct` | 0.65 | the draft is most of the thinking |
| `trama@conversation` | 0.80 | |
| `python@conversation` | 0.95 | |

- **TRAMA over Python at the same effort**: 2.1 at medium and 1.7 at low, against 2.73 at high. The target of 1.25 is not reached by any arm.
- **Right answers**: at least 10 of 11 in every arm; if one falls below, it is `trama@low` or `trama@direct`.
- **The cause I expect to weigh most is C7**, the program written twice, and after it effort.

## What each result would say

- `python@long` at 1.3 or more: the long system text is a cause by itself, and a shorter reference comes first.
- `trama@direct` near `trama@low` with every answer right: the draft is waste, and an instruction removes it.
- `trama@settled` no lower than 0.95: the doubts are seen in the summaries and do not cost.
- Every arm of TRAMA above 0.9: none of these is the cause, and what is left is C5, the decisions the language asks for.

An arm that loses more than one right answer has not saved anything, whatever its tokens. One sample shows about 15%; what is acted on is repeated.
