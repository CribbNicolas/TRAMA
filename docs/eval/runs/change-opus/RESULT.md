# Result: a change to an existing program costs 1.31 times as much in Hebra, and neither language breaks anything

For this run and `change-sonnet` together ([expectation](expectation.md); [T-029](../../../tasks/T-029-changes-to-programs.md)). MEASURED by `tools/eval/change.py show change-opus change-sonnet`: 14 pairs, one sample, high effort, no pair missing.

**The rule is not met, by either of its two ways.**

| Hebra over Python (95% interval over tasks) | Opus 5.6 | Sonnet 5.6 | Together | The rule |
|---|---:|---:|---:|---:|
| Read | 1.15 | 1.15 | 1.15 (1.12 to 1.17) | |
| Output | 1.37 | 1.49 | 1.43 (1.31 to 1.55) | |
| **Total** | 1.28 | 1.35 | **1.31 (1.24 to 1.38)** | 0.75 or less |
| Total with Hebra's reference | 1.43 | 1.48 | 1.45 (1.38 to 1.53) | |
| Seconds | 1.30 | 1.41 | 1.35 (1.26 to 1.45) | |

| Of 14 programs | Python | Hebra | The rule |
|---|---:|---:|---:|
| Right at the first attempt | 14 | 14 | |
| **With a hidden input wrong at the end** | **0** | **0** | 3 fewer in Hebra |
| With an input of today broken | 0 | 0 | |

Hebra costs more in each of the 14 pairs. The checker refused nothing, no example failed and no edit failed to apply: there was no loop to make cheaper.

The three runs took 184,161 output tokens, calibrations left out, of the 200,000 or so approved.

## Against the expectation

The total was expected at 1.25 and 1.2, and is 1.28 and 1.35. Two programs of 14 were expected wrong in each language, and none is.

## What it does not say

- The programs have 150 to 380 lines in one file, given whole. Nothing here is about a large repository, where the model must find the place by itself; there the saving would be that of the tool that serves the parts.
- The changes were written so that the text settles every case. Real requests are vaguer, and a language does not settle those.
- One sample. It is enough here: the interval is far from the rule, and no pair points the other way.
- The starting programs were written by Opus 5.6 itself, one for each language, and not translated from each other.
- Hebra is read from a short reference. A model trained on it might think less; the longer text to read, 1.15, would remain.
