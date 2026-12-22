# T-010: The TRAMA arm of the coarse tests

| | |
|---|---|
| Stage | 0.5 |
| Depends on | T-009 (the runner and the yardsticks' run), T-012 (the decided syntax), T-004 (the prelude as data). The held-back part also needs that set's surviving mutants resolved by a session of their own ([docs/eval/tasks](../eval/tasks/README.md), "Added vectors") |
| Needs the creator | nothing more: the ceiling and the third set are under "The creator's answers"; the model, the machine and the way of calling are those of T-009 |
| Size | medium: one session to build, one to run and report |

## Why

This is the first time a model writes TRAMA under measurement. Stage 0.5 has one hypothesis ([TRAMA-00, "Stages"](../../spec/TRAMA-00-Principles-and-Scope.md)): a model can write the language from a short reference, and some spelling of each construct is clearly better than the others. This task tests the first half, and collects what the second half and the prelude need: where first attempts break, which names models reach for, and what they believe a program means.

It cannot say whether the programs are right. Nothing executes TRAMA, and this task does not pretend otherwise: the judge is the parser, and correctness waits for the translator of stage 1. What it can show is whether something is clearly wrong, which is what the creator asked of the first measurements.

## Read first

- [docs/eval/README.md](../eval/README.md), "How measuring starts" and "What the evidence predicts".
- T-009, whole: the cell, the loop, the measures, the run directory.
- [docs/eval/census/README.md](../eval/census/README.md), items 3 and 7 of "What does not exist yet", and `kit/meaning/items.md`.
- The skill `.agents/skills/trama-syntax/SKILL.md`: the reference a session with tools is given today.

## What exists today

- After T-009: a runner, and a recorded run of Python and Rust on the fixed set, run `first`, through Claude Code 2.1.349 ([docs/eval](../eval/README.md), "The first run of the yardsticks"): 44 of 44 cells solved at the first attempt, so no correction occurred, and the noise between samples measured. The held-back set has not been run in any language; its Python and Rust are run with this task.
- After T-012 and T-004: a grammar with the decided syntax, a reference parser for it, and the prelude as a data file.
- The only reference text for a model is the skill: 3,123 tokens (o200k_base, `node tools/count_tokens.mjs`; 2,849 before T-004 added the results of the prelude's entries to its block), and it speaks of `trama_put`, of handles and of answers from tools that a plain conversation does not have.
- `kit/meaning/items.md`: twelve "what does this return" items written in review against the starting syntax. Three have no answer the specification determines, and the first two test a meaning the creator has since changed (integer `/`).
- The prior, written before any run (docs/eval): in text, TRAMA cost 1.26 times Python on sixteen tasks and 0.80 times Rust, on programs without `let` or return types (about 1.32 and 0.84 with both; recount by a script before writing the expectation); on a language first released in 2024, the best agent with documentation passed 67% of small tasks.

## The first run

The creator put the fixed set first, to have a signal early: 11 tasks, two samples, in Python, Rust and TRAMA in the same sittings (run `trama-first`). **Built for it**: the reference (`docs/eval/reference/trama.md`, 2,325 tokens), the TRAMA side of the runner (`tools/eval/trama.py`), `reached.py`, the summary and their tests.

**Run**: 22 of 22 first attempts parse with no unknown name, at 2.73 times the tokens of Python, most of it thinking (MEASURED; [docs/eval](../eval/README.md), "The first time a model writes TRAMA").

**What it hands on** (counts from a reading of the 22 programs; two samples of one task are not independent):

- **To T-011, constructs where attempts broke**: none.
- **To the prelude, names reached for**: none that is undefined. Two functions were written by hand, each in one task: an absolute value (`alphametics`) and a power (`armstrong-numbers`). Neither reaches the three tasks that the rule asks for.
- **To TRAMA-01 §12 and the checker (T-019 onwards), two workarounds**, both about types that a value does not show:
  - **`Nat` against `Int`**: `to_int(...)` 20 times in 10 answers, 12 of them around a literal, as in `var tricks = to_int(0)`;
  - **the empty list whose element type is not visible**: `take(guesses, 0)` or the like to start a list, instead of `[]`, 4 times in 3 answers.

  Around a literal, and for the empty list, the plain form is right by TRAMA-02 §3 as it stands: the answers rewritten with it still type and pass (MEASURED, T-027). The reference does not say so. Around a count, such as `len(xs)`, the conversion is needed.
- **To the reference**: laws nobody asked for, 83 in 16 answers, a fifth of the text. Whether it should say when to write one is for the next run's expectation, not a change after seeing this one.

**Left for later**: the held-back set, the check of meaning (point 5) and the small third set.

**One thing the reference teaches differently from a decision**: failures are declared types in it, as in the specification of today, and the creator decided that they are inferred tags. The parser accepts both. The file a model starts from declares the type, so it does not bear on what is measured; T-019 brings the texts together.

## What is measured, and what is not

| Measure | How |
|---|---|
| Does the first attempt parse | the reference parser, on the answer as given |
| Attempts until it parses | the loop of T-009, with the parser's message as the feedback; at most four |
| Tokens generated on the first attempt | what Claude Code reports for the call, against the first attempts of Python and Rust in T-009's run: same tasks, same model, same prompts but for the language, **and the same version of Claude Code**: 2.1.349 is gone from the machine, so those first attempts are run again in the same sittings |
| What the reference costs to carry | the input of a first call with the reference minus the input of the same call without it, reported beside every ratio |
| Names reached for | every name called in an answer that is neither in the prelude nor defined in the answer, with the number of answers it appears in |
| Where attempts break | the parser's messages, grouped by the construct being read |
| What models believe a program means | the check of meaning, below |
| What the required return type costs | the first attempts refused with T1016, and the attempts spent until the type is written |

**No comparison of loops.** Neither the sets of T-008 nor the longer tasks of T-017 make a first attempt fail in Python, so none of them can show the loop of one language against another. The attempts counted here are those until a text parses, in TRAMA alone; the loop is compared on T-026.

**Not measured: whether an answer is correct.** No ratio in the report compares "solved" across languages, and tokens are compared on first attempts only, because TRAMA's loop ends when a text parses and the others' when the examples pass.

## What to deliver

1. **`docs/eval/reference/trama.md`**: the reference for a session without tools. The skill's content with everything about tools removed, the decided syntax, and the prelude block generated by `tools/prelude.py`. Not longer than the skill was when this was written, 2,849 tokens (o200k_base, `node tools/count_tokens.mjs`). T-004 took the skill to 3,097 by showing the result of each prelude entry whose result says something the name does not (`find(s, sub) -> Option[Nat]`); this task measures its reference and decides here what to cut, those results among the candidates. It is part of the protocol: a run records its hash.
2. **TRAMA in `tools/eval/render.py`**: the signature of a task from the neutral types, and, for a task that can fail, one failure type given in the prompt, the same for every task.
3. **TRAMA in `tools/eval/drive.py`**: the verdict is `parses` or `rejected`, with the parser's line, column and message. No hidden verdict exists for this language; the driver says `not judged`.
4. **`tools/eval/reached.py`**: from a run directory, the table of names reached for and the table of messages by construct. It calls `trama names --unknown`, which since the review also sees a call written `xs.name()`. The ratio of tokens is given twice: over all answers, and over those that parse with no unknown name, because a rejected answer is a cheap one.
5. **The check of meaning**: `docs/eval/meaning/items.json`, rewritten for the decided syntax and the decided meanings. Each item has a short program, the question, the expected answer **with the sentence of the specification that determines it**, and the answer habit gives. An item whose answer the specification does not determine is left out and listed for the creator. The model is given the reference and the program and asked for the value on the last line of its answer; the score is right, the habitual answer, or something else.
6. **The run**: both sets, two samples, read through an interval as T-009's "Reading the result" says (when the spread asks for more, tasks before samples), and, in the same sittings, **Python and Rust on the held-back set**, which T-009 left for this task. In `docs/eval/runs/<run id>/` with `expectation.md` committed first, with the runner of T-009, through Claude Code under the creator's plan, **launched the same way as T-009's run**, from a session of Claude Code on the creator's machine, so that both sides are measured under the same conditions; the comparison with a plain terminal that T-009's "Risks" asks for waits, by the creator's decision. The calibration of T-009 is run first; if the version of Claude Code or the floor differs from the yardsticks' run, the first attempts of Python and Rust are run again in the same sitting, so that what is compared was measured under the same conditions.
7. **`SUMMARY.md`** by `summarise.py`, extended: the measures above; for the held-back set, totals only, and its answers are not read by `reached.py`.
   - The run directory of the held-back set stays outside the repository, on the creator's machine and in a copy, since it holds the model's answers to those tasks. The runner refuses a directory inside the repository.
   - What is committed is its `SUMMARY.md`: the totals, and the SHA-256 of every raw file. Without the hashes, a number tagged MEASURED could not be checked against anything. Decided by the creator.
8. **A section in [docs/eval/README.md](../eval/README.md)**, tagged MEASURED, and three lists handed on: to T-011, the constructs where attempts broke; to the prelude, the names reached for in at least three tasks (two samples of one task are not independent); to TRAMA-01 §12, any item the answers bear on.

## The creator's answers

- **Ceiling: 250,000 output tokens, in sittings of 35 calls** as in T-009. The runner enforces the ceiling of `protocol.json` for one run directory; this task needs several, so it has to add up what they spent. His count, at the costs T-009's pilot measured:
  - TRAMA on the 20 tasks with two samples is 40 cells;
  - Python and Rust on the 9 held-back tasks with two samples are 36 more;
  - TRAMA is assumed to need more corrections than the other two, since the model has never seen it. That gives about 150,000 tokens.

  The TRAMA figure is an assumption, not a measurement. So the run starts with its own pilot, and it stops if the pilot projects more than the ceiling.
- **A third, small set, for the form that updates its argument** (T-016 point 7): the five state exercises of research [round 4](../../research/claude/round-4.md), **in the TRAMA arm only**. It is 5 exercises and two samples, 10 cells.
  - Python and Rust are not run again. Round 4 already has their programs in `research/claude/data/round-4/state`: 30 programs, three Opus 5.5 samples per exercise and language. Every one of them defines functions that update their argument.
  - What is missing is what the model writes in TRAMA, where the form is not yet in the grammar. ADR-0019 waits for exactly that: whether the model reaches for the form, in which spelling, and how often the parser refuses it.
  - The set is read by form, not by tokens, so samples from another run do no harm.
  - It is reported apart from the fixed and held-back sets. The functions are counted in T-016's three classes: returns nothing, can fail, returns a value.
  - The fixed and held-back sets are not evidence for or against that form: the exercises that use it were passed over by T-008's rule. A report that finds the form absent from them says so, and says why.

## Choices made here, and why

- **The judge is the parser and the report says so in its first line.** The alternatives were to translate answers to Python by hand or with a second model and run the vectors. Either way someone repairs or misreads an answer on the way, and the plan's own rule is that nobody does. A figure called "solved" that rests on a translation nobody can check would be the first soft number in a project that has refused them so far.
- **Only first attempts are compared across languages.** They are the one point where the three conversations are the same but for the language. It is also where the thesis expects no gain; the report repeats that, so that parity is not read as failure nor a small difference as success.
- **One arm, with the reference.** An arm without it would show what the reference buys, at the price of doubling the calls to learn something predictable: a model cannot write a language it has never seen. It can be added when a result makes the question interesting.
- **The reference is no longer than today's skill.** The cost of carrying it is part of the second pillar and is paid on every call. A longer text would parse better and prove less.
- **Names by a coarse scan, until T-005.** The table decides which names enter the prelude, and a name that forty answers reach for will be found by any method. Waiting for the pass over names would put the building track in front of the measuring one.
- **The held-back set gives totals and nothing else.** Its answers would show which names and forms to add; reading them would turn it into a second fixed set.
- **The check of meaning is rebuilt, not reused.** Its items were written against a syntax and a division rule that have both changed, and a quarter of them had no determined answer. An item is admitted only with the sentence that decides it; the items that cannot be admitted are themselves a result, since each is a place where the specification is silent.

## Out of scope

- Any change to the grammar, the prelude or the reference in response to the results. They go to T-011 and to the creator.
- Correctness of the answers.
- A second model, or another effort setting.
- Stopping or continuing the project: the first measurements do not decide that.

## Steps

1. Branch with T-009, T-012 and T-004 merged. Write the reference text; measure it; cut it to size.
2. The renderer and the driver for TRAMA, tested with the scripted provider: a canonical program is reported as `parses`, a text with one token removed as `rejected` at the right place.
3. `reached.py`, tested on answers written by hand that use one invented name.
4. The items of meaning: go through the twelve, then through TRAMA-02 §3 for meanings that differ from habit and have no item. Aim for twelve to twenty admitted.
5. First pull request: everything above, no real call.
6. Write `expectation.md`: the share of first attempts expected to parse, the ratio of tokens expected against Python and against Rust, the three names expected at the top of the table. Commit it. Run the calibration and the pilot; read the projection; continue in sittings.
7. Commit the run, summarise, write the section and the three lists. Second pull request.

## Done when

- The reference text is within its size and contains none of: `trama_put`, `trama_view`, `trama_find`, `trama_run`, "handle".
- Every item of meaning cites a sentence, and a reader can check each expected answer against it.
- The run directory has a line for every call made; the total of output tokens is under the ceiling.
- The calibration at the head of the run shows the same version and floor as the yardsticks it is compared with, or the yardsticks' first attempts were run again and the report uses those.
- `SUMMARY.md` is regenerated from the committed files by one command and does not change.
- The section in docs/eval begins by saying that answers were judged by the parser alone, and gives each ratio with the reference's cost beside it.
- The three lists exist and each entry says how many answers support it.
- Nothing in the fixed design of the language was changed in either pull request.

## Risks

- **The reference is the first long text in the conversation.** It is sent with every call of the TRAMA arm and with none of the others, so input can never be compared between languages here without subtracting it; the measures above are built so that nothing depends on that comparison.
- **Almost nothing parses.** Then the first result is about the reference text or the syntax, and the table of messages by construct says which. Report it; do not rewrite the reference and run again within this task, because a second run after seeing the first is a different experiment and needs its own expectation.
- **Almost everything parses and tokens are near Python's.** The expected good case. It shows the language can be written; it shows nothing about the pillars.
- **The coarse scan counts a field or a constructor as a function reached for.** Constructors start with a capital and are excluded by the lexer's kinds; for the rest, read the top twenty of the table by hand before publishing it.
- **An answer mixes prose and several code blocks.** The rule of T-009 applies: the last complete block.

## Report

**The loop.** The report says, before any ratio, that on the fixed set the correction loop does not occur for Python or Rust (44 of 44 cells at the first attempt in T-009's run), and on the held-back set whatever its Python and Rust cells of this run show. Where the loop does not occur, TRAMA can tie or lose on it and cannot win, so the languages are compared there on first-attempt tokens only. A set where the loop appears is what T-017 looks for.

**The required return type.** The report gives, in one sentence, the share of the generated tokens that are return types, with the T1016 refusals of the table above. It is the cost of a decision the creator keeps (TRAMA-01 §12, item 23). Its benefit shows only once a checker compares the type with the body and a reader uses a signature without the body, so this task does not weigh one against the other ([IDEAS](../review/IDEAS.md)).

The second pull request says: the share of first attempts that parse, with the spread between samples; attempts until parsing; the ratio of first-attempt tokens against each yardstick and the reference's input cost; the top of both tables; the check of meaning as right, habitual and other; the items that could not be admitted; the expectation against the result.
