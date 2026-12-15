# Validation of the research rounds

This folder holds a first judgement of each round in [research/claude](../README.md), written by a separate Claude session at the creator's request, before the research moves on to the next round. The reviewer did not take the rounds' conclusions on trust: it reran what could be rerun cheaply, read the cited sources, and searched the repository for each idea before accepting that it is new. It decides nothing; the creator does, through the usual route (TRAMA-00, an ADR, rule 4). It changes nothing outside this folder.

## Criteria

Each idea is judged on four questions, in this order:

1. **Is it new?** Not already in `spec/` (TRAMA-01 §12 above all, the ADRs), `docs/eval`, `docs/tasks`, the habit probes in `docs/research/data/census`, or the conversation the repository grew from. An idea that restates something already there is not a finding, though its data may still be useful to the item it restates.
2. **Does the evidence hold?** The numbers reproduce from the committed scripts and data; a cited source says what the round says it does, at the place it says; the method can support the conclusion (sample size, one model, what the prompt primed).
3. **What is it worth, and when?** Which pillar it moves, how much work it takes, and whether it serves the current stage (0.5 and 1) or a later one.
4. **What would let it advance?** The one check or decision it is waiting for.

Each idea ends with one of three verdicts:

- **Advance**: new, sound, and worth carrying to the next link (a task, the census plan, an ADR, the creator).
- **Refine**: worth keeping, but a claim needs correcting, a check is missing, or it belongs inside an existing item rather than standing alone.
- **Drop**: already in the repository, or the evidence does not hold. Dropping here removes nothing from IDEAS.md; it says where the idea already lives or why it fails.

## Rounds judged

| Round | File | Reproduced | Advance | Refine | Drop |
|---|---|---|---|---|---|
| 1 | [round-1.md](round-1.md) | yes, both scripts; four sources read | 0 | 2 | 3 |
| 2 | [round-2.md](round-2.md) | yes, both scripts | 2 | 1 | 2 |
| 3 | [round-3.md](round-3.md) | yes, end to end; cards identical to the committed ones | 1 | 3 | 0 |
| 4 | [round-4.md](round-4.md) | yes, every count | 2 | 1 | 0 |
| 5 | [round-5.md](round-5.md) | yes, kit and state, three samples each | 2 | 2 | 1 |

## What recurs across rounds

- **Ideas already in the repository.** Six of the 22 ideas judged restate an item that existed before the research: the score per solved task (TRAMA-00), model time without input (docs/eval), the tolerant reader (ADR-0015 and the habit probes), the type on a local binding (TRAMA-01 §12 item 13), the repair count per diagnostic (ADR-0015 decision 1), the state family (T-008). Before calling an idea new, the research should search TRAMA-01 §12, the probes and docs/eval, not only the annexes.
- **One model judging its own kind.** Rounds 2, 4 and 5 use Opus 5.5 subagents, the same model that does the research. Round 5 shows the consequence plainly: the samples often write the same text. Agreement among them is a statement about one model's habits, and round 2's brief also primed several of the forms it then found agreement on.
- **Corrections found here.** Round 1 reports a prefill and decode ratio that compares two different experiments; round 5 counts as "statement silent" an edge that round 4's own statement decides, which lowers one of its kill rates from 96% to 93%. Details in the round files. Neither changes a round's main conclusion.
- **The strongest material** is the most concrete: round 5's mutants of a reference solution before sealing, round 4's three classes of updating function, and round 3's rule against generated declarations that return a mutable borrow.

## Reproducing

Every rerun used the commands in [research/claude](../README.md), "Reproducing", from the repository root, with rustc 1.97.0, Python 3.13 and a clone of `exercism/problem-specifications` at `81954f93`. The few checks this review added are one-line variants of those scripts, described in the round file that uses them; none is committed, because they change nothing the rounds measured.
