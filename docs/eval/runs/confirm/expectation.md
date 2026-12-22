# Expectation: whether the lighter TRAMA holds on tasks it was not made from

Written and committed before any call of this run ([T-027](../../../tasks/T-027-the-cost-of-writing.md), part 3). The eleven tasks of [SELECTION-confirm.md](../../tasks/SELECTION-confirm.md), one sample, four arms at each of two efforts: 88 cells.

- `python`; `python@direct`, with the same line against drafting that TRAMA is given.
- `trama@light`: run `lean` under another name, the same reference and evaluator, with one type for whole numbers.
- `trama@light-nat`: the same with `Nat` and `Int` apart, as the creator decided them.

| Tokens generated | High effort | Low effort |
|---|---:|---:|
| `trama@light` over `python` | 1.35 | 1.3 |
| `trama@light` over `python@direct` | 1.45 | 1.3 |
| `trama@light-nat` over `trama@light` | 1.1 | 1.05 |

- First answers refused: at most 1 of 11 in `light`, at most 2 of 11 in `light-nat`. Right answers: at least 10 of 11 in every arm.
- **The gain of run `lean` is expected to shrink**, since its changes came from its tasks.

## What is done with each result

- **`light` at 1.25 or less over `python@direct` at either effort**: the changes go to the specification, each by its own way: the variants and the library to the creator as one proposal.
- **Between 1.25 and 1.5**: what is left is looked for in these answers, and these tasks stop being a confirmation.
- **Above 1.5**: the gain was of the eleven tasks, and that is written where 1.20 is quoted.
- **`light-nat` within 5% of `light`**: `Nat` and `Int` stay apart, since joining them buys nothing. Beyond 15%: joining them is proposed to the creator, with what is lost. Between the two, one sample does not decide and both arms are repeated.
