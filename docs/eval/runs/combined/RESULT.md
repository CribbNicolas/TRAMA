# Result: the changes that helped, together

Run `combined`, [T-027](../../../tasks/T-027-the-cost-of-writing.md), part 3, first trial. Opus 5.5 through Claude Code 2.1.356 (the base was 2.1.355; same model, same floor of 635 tokens). Eleven fixed tasks, two arms, one sample: 22 cells, 26 calls. One cell was thrown away and played again because the machine was busy, after a first answer that had been refused. MEASURED: `python3 tools/eval/arms.py docs/eval/runs/combined --base docs/eval/runs/trama-first docs/eval/runs/cost-cause`; judged by `tools/evaluator/judge.py`.

| Arm | Right | With a correction | Without thinking | Generated per cell | of it thinking | Seconds | Over its base | Over Python, same variant |
|---|---:|---:|---:|---:|---:|---:|---|---|
| python (base) | 22 of 22 | 0 | 11 of 22 | 595 | 214 | 7 | – | – |
| rust (base) | 22 of 22 | 0 | 6 of 22 | 787 | 288 | 8 | – | 1.31 (1.05 to 1.63) |
| trama (base) | 22 of 22 | 0 | 0 of 22 | 1,427 | 873 | 14 | – | 2.73 (2.01 to 3.70) |
| trama@typed | 11 of 11 | 2 | 7 of 11 | 1,128 | 439 | 11 | 0.73 (0.60 to 0.87) | 1.98 (1.50 to 2.62) |
| trama@typed+low | 11 of 11 | 2 | 7 of 11 | 700 | 211 | 8 | 0.42 (0.35 to 0.51) | 1.68 (1.18 to 2.38) |

**The gains do not add up**: 1.98 and 1.68 times Python, where 1.6 and 1.45 were expected. `trama@settled` alone had given 1.97 at high effort, and low effort alone 1.72. All 22 answers are right.

- **Accepting a type on a variable works**: 9 first answers wrote 36 of them and none was refused for it.
- Four first answers were refused all the same: two for `=> return x` in a `match`, two for `+` between texts. On first answers alone the ratios are 1.78 and 1.51.
- Laws nobody asked for came back at high effort: 37 in 11 programs.
