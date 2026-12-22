# T-027: The cost of writing TRAMA: measure it better, then bring it down

| | |
|---|---|
| Stage | 0.5 |
| Depends on | T-010 (the fixed set is run) |
| Needs the creator | a yes before each batch of calls to a model; the reading of each result. He asked for this work and approved its plan |
| Size | large: part 1 one session, part 2 one, part 3 one per change |

## Why

In run `trama-first` TRAMA generated 2.73 times the tokens of Python, and 79% of the excess was thinking ([docs/eval](../eval/README.md), "The first time a model writes TRAMA"). Fewer tokens is the second pillar. **The target of this task is 1.25 times Python in tokens generated on the fixed set, without losing correct programs.** A quarter is what the project acts on, and it is a target of this task, not a threshold of the project.

## Part 1: measure better, with no model (done)

1. **A judge that runs TRAMA** (`tools/evaluator`): the types by TRAMA-02 §3, then every case of the task. It is an instrument, like the evaluator the census plans; it is not the checker nor the engine of the language, and nothing is built on it.
   - `judge.py RUN` gives a verdict for each answer: solved, wrong, ill typed or unsupported.
   - Where the specification is open it takes what `spec/cases` proposes, marked CHOICE in the code. A result that depends on one says so.
   - It does not cover tools, plans, Json, times, maps with floats as keys, or the rule that a pipeline of `map` and `filter` runs element by element, which shows only when two stages could stop the program.
   - `test_evaluator.py`: the laws of `spec/cases` that the prelude can express, 31 programs with the diagnostic they deserve or none, 18 with their value, panic or failure, and 226 copies of the answers of `trama-first` broken in one place, of which 200 are caught (MEASURED). At least 80% must be.
2. **The break-even** (`tools/studies/reading/breakeven.mjs`): how much of its reading TRAMA must make unnecessary, on the 100 runs of annex K, to pay for what writing it costs.
3. **Where the tokens go** (`tools/measure_run.mjs`): thinking, program and laws, apart.

### What part 1 found

MEASURED by the three scripts, on run `trama-first` and the trajectories of [annex K](../research/annexes/K-The-ceiling-of-reading-less.md).

- **The 22 answers are right**: the types hold and every case passes, the added ones included. Of their 83 laws, the 80 without parameters hold.
- **Two of the workarounds are unnecessary by the rules as they are.** With `to_int(0)` written `0`, and a list started with `[]` instead of `take(xs, 0)`, the five answers that had them still type and still pass. TRAMA-02 §3 gives a literal and an empty list the type the rest of the body needs. **The reference does not say so.** That is a fault of the reference, and needs no decision. Converting a count (`to_int(len(xs))`) is needed, since `Nat` does not become `Int` by itself.
- **The break-even**, per change, at the prices of Opus 5.5:

| Reading that TRAMA must save, median (quartiles) | Claude Code | Generic scaffold |
|---|---|---|
| Today, if only the code written costs more | 45% (32% to 58%) | 27% (19% to 35%) |
| At 1.25, the same | 24% (17% to 29%) | 18% (13% to 24%) |
| Today, if everything generated costs more | 337%: impossible | 172%: impossible |
| At 1.25, the same | 75% (61% to 101%) | 43% (32% to 56%) |
| The ceiling of annex K, which no real surface reaches | 89% | 93% |

- **The reference alone takes 16% to 18% of the reading** at the median, in both. A shorter one, or one served in parts, is worth as much as a change of syntax.
- **Reading was 17% and 28% of what those runs cost; output, 33% and 26%** (medians). So an ideal surface that removed all unnecessary reading would have saved at most about a sixth to a quarter of the cost directly. What the agent generates weighs as much as what it reads. The rest is what every call carries: instructions, tools, and the agent's own past text. This bears on "the gain is in the input" (DIRECTION.md): it holds for tokens, where reading is sent again at every step, and much less for cost.

**What the break-even assumes.** That the excess found on small tasks holds, token for token, inside a repository; that is INFERRED and may be wrong in either direction. The first line spreads the excess over the code written, the third over everything the agent generates, and the truth is expected between them. It leaves out fewer failures and fewer steps, which TRAMA claims and nothing has measured. The trajectories are of Opus 4.8 at extra high effort.

## Part 2: find the cause (needs a yes: about 130 calls, up to 120,000 output tokens)

The expectation of each is committed before its first call.

- **The reference or the language?** Python with a reference text of the same length, on the fixed set.
- **The effort?** The three languages at low effort, against the high effort already measured.
- **The habit?** The eleven tasks one after another in one conversation, in TRAMA and in Python: does the thinking fall as the conversation goes on?
- **What is thought about?** Whether Claude Code can show the thinking; if it can, a count of what it goes to.

## Part 3: try changes, one at a time (needs a yes: about 22 calls and up to 31,000 output tokens each)

- **A**: the reference asks for a law only when the task does.
- **B**: the reference says that a literal and an empty list take their type from their use.
- **C**: two complete programs in the reference, in place of part of its explanation.

A change is kept when it lowers the total by at least 10% and loses no correct program. The samples of `trama-first` put the noise of such a comparison near 10% at two samples. Those kept are joined and confirmed on the twelve tasks of T-017, which are not used for choosing.

## What follows from each result

- **The cost falls with habit or with less effort**: it is a cost of starting. That way of working is fixed and T-026 goes on.
- **The unfamiliar syntax is what costs**: bring it nearer to Python or Rust, construct by construct, by measurement (T-011).
- **It stays above 1.25**: writing costs more and that is accepted; the break-even becomes the condition T-026 has to meet.
- **It cannot be paid even so**: the foundations are reviewed with the creator, by the stopping rule of TRAMA-00.
- **Two rounds of changes at most.** After them the decision is made with what was measured.

## Out of scope

- Any change to the grammar or to the meaning of the language.
- Using the evaluator to run programs for anyone but the measurements.
