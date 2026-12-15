# Validation of the research rounds

This folder holds a first judgement of each round in [research/claude](../README.md), written by a separate Claude session at the creator's request, before the research moves on to the next round. The reviewer did not take the rounds' conclusions on trust: it reran what could be rerun cheaply, read the cited sources, and searched the repository for each idea before accepting that it is new. It decides nothing; the creator does, through the usual route (TRAMA-00, an ADR, rule 4). It changes nothing outside this folder.

**The next link.** What these judgements advanced is carried into the project by [T-016](../../../docs/tasks/T-016-what-the-research-rounds-change.md): parts A to D place each idea in the task where it takes effect, part F lists the ideas parked for later with when each comes back, and "Not carried, and why" the rest.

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
| 6 | [round-6.md](round-6.md) | yes, all five projects, identical summary | 1 | 3 | 1 |
| 7 | [round-7.md](round-7.md) | yes, all four scripts, identical outputs | 3 | 1 | 1 |
| 8 | [round-8.md](round-8.md) | yes, all six donors and the `trim` scan, identical outputs | 4 | 1 | 0 |
| 9 | [round-9.md](round-9.md) | yes, all donors, refused spellings and the spike, identical outputs | 2 | 3 | 0 |
| 10 | [round-10.md](round-10.md) | yes, all donors, the 2000 `shop.top` cases and the round-4 arms, identical outputs | 4 | 1 | 1 |
| 11 | [round-11.md](round-11.md) | yes, identical output; Hypothesis added as a fifth generator | 3 | 0 | 0 |
| 12 | [round-12.md](round-12.md) | yes, identical outputs for 382 TRAMA and 13,001 standard-library functions | 1 | 2 | 0 |

## What recurs across rounds

- **Ideas already in the repository.** Nine of the 54 ideas judged restate an item that existed before the research: the score per solved task (TRAMA-00), model time without input (docs/eval), the tolerant reader (ADR-0015 and the habit probes), the type on a local binding (TRAMA-01 §12 item 13), the repair count per diagnostic (ADR-0015 decision 1), the state family (T-008), `replace` in stage 1 (review round 1, J2 F5), dropped values caught by T2007 (TRAMA-01 §12 item 14), `sum`'s single overflow check (TRAMA-02 §4.4, ADR-0004). Before calling an idea new, the research should search TRAMA-01 §12, the probes and docs/eval, not only the annexes. Rounds 6 to 12 did, and said at the start that they bring data for open items, not new ideas.
- **One model judging its own kind.** Rounds 2, 4 and 5 use Opus 5.5 subagents, the same model that does the research. Round 5 shows the consequence plainly: the samples often write the same text. Agreement among them is a statement about one model's habits, and round 2's brief also primed several of the forms it then found agreement on.
- **Corrections found here.** Round 1 reports a prefill and decode ratio that compares two different experiments; round 5 counts as "statement silent" an edge that round 4's own statement decides, which lowers one of its kill rates from 96% to 93%. Details in the round files. Round 10 attributes the unstable top-k pattern to the wrong round-4 task and leaves out that arm's own tie-break by key, which its tie cases would miss. Round 12 compares a card with the laws verbatim against the definition alone, where the definition plus its laws is the fair baseline for a reader who needs them. None of these changes a round's main conclusion.
- **Numbers that do not carry over.** Round 6 states its threshold in lines of Python. Lines differ between languages; tokens of the definition carry over to TRAMA, roughly, and are the better unit for anything the reference keeps.
- **The strongest material** is the most concrete: round 5's mutants of a reference solution before sealing, round 4's three classes of updating function, round 3's rule against generated declarations that return a mutable borrow, round 6's measurement that changes land where the lines are, not where the definitions are, round 7's three forms that TRAMA reads silently with another meaning, round 8's runs of the donor columns of `spec/cases`, round 9's finding that Rust's compiler catches the in-place hazards while its library (`take` on an iterator, `sort_by_key`) breaks §4.4 in silence, round 10's count of `shop.top` results that change on ties while every law passes, and round 11's measurement that uniform generation hides every one of those changes from the behaviour comparison, while size-scaled generation finds them all, and round 12's measurement that review's own card cannot hold its 60-to-80-token target on `shop.top` with the laws written out.

## Reproducing

Every rerun used the commands in [research/claude](../README.md), "Reproducing", from the repository root, with rustc 1.97.0, Python 3.13, a clone of `exercism/problem-specifications` at `81954f93`, for round 6 the five projects at the commits in its [data README](../data/round-6/README.md), for round 7 Go, a JDK, the TypeScript compiler, Node and gcc, for rounds 8 to 12 the same toolchains on x86-64 Linux, and for round 11 Hypothesis 6.174.1 in a separate virtual environment. The few checks this review added are short variants of those scripts or plain counts, described in the round file that uses them; none is committed, because they change nothing the rounds measured.
