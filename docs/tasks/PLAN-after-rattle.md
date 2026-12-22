# Proposed plan after reading Rattle and the two Bloods

Status: **replaced** by [the review of the whole project](REVIEW-findings.md). The creator decided on it: no place beside Rattle in DIRECTION.md, no rule that laws are total, no T-018, and the checker before the card. T-017 before T-010 stands. It is kept as the record of what was proposed. Evidence: [annex L](../research/annexes/L-Rattle-and-the-two-Bloods.md). Where this page and [the list of tasks](README.md) or [TRAMA-00](../../spec/TRAMA-00-Principles-and-Scope.md) differ, those win.

## The place proposed for TRAMA

> Rattle proves that a program is correct. TRAMA makes it cheap to reach one, and to review it.

Rattle is a level a program may climb to, never a requirement: it is not maintained and runs on one platform.

## For the creator to decide

1. **The sentence above** as TRAMA's position beside Rattle. If yes, it goes into DIRECTION.md, and the row "Trust" there says that laws are tested, not proved.
2. **Laws stay pure and total**, as a rule and not only a candidate idea. It keeps proof possible later. If yes, it goes into ADR-0006, which today allows a law to `fail`: whether a law that fails or panics is still "total" has to be settled there.
3. **T-017 before T-010.** T-017 itself says that on the present tasks TRAMA can tie or lose on the correction loop and cannot win.

## The order of work

1. **[T-017](T-017-a-task-set-where-the-loop-appears.md), up to its gate** of twelve calls.
   - Fewer than nine pass at the first attempt: the set is usable, and Rust is run on it.
   - Nine or more pass: the loop has to be measured on changes inside a repository, so step 3 weighs more.
2. **[T-010](T-010-the-trama-arm.md)**: whether a model can write TRAMA at all from a short reference.
3. **[T-006](T-006-study-prior-work-for-the-tool-surface.md)**, with Rattle's answers and anomalyco's store among its candidates. It needs no other task and can run beside step 1.
4. **The smallest tool surface** ([ADR-0020](../../spec/adr/0020-a-code-first-tool-surface.md)): search, the card, reading a definition; measured before it grows. The same surface could be built over another language, so the test is whether TRAMA's is better.
5. **The checker and the naive translator to Rust**, as stage 1 already says. The three tests of annex L §7 are written with the parts they test.
6. **The bridge to Rattle** (T-018, below).

## T-018, the bridge to Rattle: a line, not yet a task

- **When**: after the naive translator runs programs.
- **Question**: how much of the Rust that TRAMA emits does Rattle's `.rs` dialect accept and prove safe, unchanged?
- **Then**: one law of one small program, stated as a contract and proved by an agent; tokens and attempts recorded.
- **Limit**: one session after Rattle is built. If the output needs rewriting by hand, write down why and stop.

## Not to do

- Proofs, a proof language or a solver inside TRAMA.
- A backend of its own.
- A contest of speed with Rattle or either Blood.
- Any dependency on Rattle in the normal path.

## Where to start next session

1. **Review everything in the project**, asked for by the creator. The reach and the order below are proposed:
   - direction and decisions: DIRECTION.md, TRAMA-00, AGENTS.md and the records, looking for contradictions and for text that is out of date;
   - the specification against the code: TRAMA-01 and TRAMA-02, the prelude, the examples, the Rust crates;
   - the tasks and the evaluation: what is done, what is ready, whether each status is true;
   - the research and the ideas: what is still open and what no longer serves;
   - every check of AGENTS.md, run again.

   It ends in one list: what to fix, what to cut, what the creator has to decide. The held-back tasks stay closed.
2. **Answer the three decisions above**, with that list at hand.
3. **T-017**: it is ready, and the creator has already approved its rule and its gate.
