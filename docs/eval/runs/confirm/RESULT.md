# Result: Hebra holds on tasks it was not made from

Run `confirm`, [T-027](../../../tasks/T-027-the-cost-of-writing.md), part 3. Opus 5.5 through Claude Code 2.1.356, the eleven tasks of [SELECTION-confirm.md](../../tasks/SELECTION-confirm.md), eight arms, one sample: 88 cells, 88 calls, 25,130 output tokens. One cell was played again because the machine was busy. MEASURED: `python3 tools/eval/arms.py docs/eval/runs/confirm`, and with `--against python python@direct`.

| Arm | Right | With a correction | Without thinking | Generated per cell | of it thinking | Seconds | Over its base | Over Python, same variant |
|---|---:|---:|---:|---:|---:|---:|---|---|
| python | 11 of 11 | 0 | 9 of 11 | 271 | 7 | 4 | – | – |
| python@direct | 11 of 11 | 0 | 11 of 11 | 277 | 0 | 5 | – | – |
| trama@hebra | 11 of 11 | 0 | 9 of 11 | 387 | 111 | 5 | – | 1.18 (0.81 to 1.73) |
| trama@hebra-nat | 11 of 11 | 0 | 9 of 11 | 357 | 69 | 5 | – | 1.18 (0.94 to 1.48) |
| python@low | 11 of 11 | 0 | 11 of 11 | 215 | 0 | 4 | – | – |
| python@direct+low | 11 of 11 | 0 | 11 of 11 | 220 | 0 | 4 | – | – |
| trama@hebra+low | 11 of 11 | 0 | 11 of 11 | 260 | 0 | 4 | – | 1.21 (0.88 to 1.67) |
| trama@hebra-nat+low | 11 of 11 | 0 | 10 of 11 | 283 | 20 | 4 | – | 1.26 (0.90 to 1.77) |

| Generated, over | python | python@direct |
|---|---|---|
| trama@hebra | 1.18 (0.81 to 1.73) | 1.15 (0.77 to 1.73) |
| trama@hebra-nat | 1.18 (0.94 to 1.48) | 1.16 (0.87 to 1.53) |
| trama@hebra+low | 1.21 (0.88 to 1.67) | 1.18 (0.92 to 1.52) |
| trama@hebra-nat+low | 1.26 (0.90 to 1.77) | 1.23 (0.93 to 1.63) |

- **The gain holds**: Hebra generates 1.18 times Python at high effort and 1.21 at low, where the tasks it was made from gave 1.20 and 1.22. All 44 answers are right and none was refused.
- **It is not of the line against drafting**: Python given the same line costs the same, and the ratios are 1.15 and 1.18.
- **`Nat` and `Int` stay apart**: joining them saves nothing at high effort (1.00) and 4% at low. By the rule written before the run they are not joined, and no guarantee is lost.
- **Thinking is nearly gone**: 9 of 11 answers of Hebra at high effort had none, as many as in Python.
- **The interval is wide** (0.81 to 1.73) because the tasks differ, not the samples: `word-count` costs 4 times Python, which has a regular expression for it, and `binary-search` 0.9.

**Two more samples were dearer**: [run `library`](../library/RESULT.md) has the figures that stand.

## What is left

It is in few tasks, and it is mostly library: `rotational-cipher` writes an alphabet and a search for want of `ord` and `chr`; `word-count` cuts words by hand. The spelling has little left to give. Over the 66 programs of Hebra in `lean` and `confirm` (o200k_base, by rewriting them): indentation for braces and no `let` 6%, no `let` alone 1.3%.
