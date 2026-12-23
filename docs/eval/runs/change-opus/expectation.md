# Expectation: seven changes in Python and in Hebra

Written and committed before any call, for this run and for `change-sonnet` ([T-029](../../../tasks/T-029-changes-to-programs.md); `tools/eval/change.py play`). Opus 5.6 here, Sonnet 5.6 there, high effort, one sample: 14 pairs in all. Each run stops short of 70,000 output tokens.

## The rule

Read over the two runs together, with `change.py show change-opus change-sonnet`. Hebra passes if either holds:

1. **Cost.** The geometric mean of `total`, Hebra over Python, is 0.75 or less. `total` is the output, plus what is read for the first time at a fifth, plus what is read again in a correction at a fiftieth: the ratios of the public prices. The system text, and with it Hebra's reference, is left out.
2. **Errors.** At the end, the programs with at least one hidden input wrong are at least 3 fewer in Hebra than in Python, of 14.

If fewer than ten pairs are played, the result is not enough to decide and is said so. A pass on one of the two models only is reported and does not pass.

## What is expected

- **The rule is not met.** Total 1.25 times Python with Opus 5.6 and 1.2 with Sonnet 5.6; output 1.35 and 1.25; read 1.1.
- Python: 12 of 14 right at the end, and 11 at the first attempt. Hebra: 12 and 10.
- The checker refuses a first answer in two of 14; both are repaired in one more attempt.
- Errors, if any, are rules misread, and not types or missing cases.
