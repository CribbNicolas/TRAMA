# Evaluating TRAMA

Status: the way measuring starts is decided by the creator; the strict plan is **proposed**. The runner of the coarse tests exists and has run Python and Rust once; the strict plan is not implemented. It follows the pillars and the stages of [TRAMA-00](../../spec/TRAMA-00-Principles-and-Scope.md), [ADR-0018](../../spec/adr/0018-one-notation-translated.md), and the measurement advice of annexes [A](../research/annexes/A-Languages-for-agents.md) §3.3 and [C](../research/annexes/C-Performance-without-low-level-authoring.md) §6.

## The question

The three pillars, as measurements. When a model writes TRAMA and not an existing language:

1. does it reach a correct program in **less of its own time**, thinking and writing;
2. does the whole task take **significantly fewer tokens**, input and output;
3. is the program that results **fast and of a high standard**?

## How measuring starts: loose, then strict

Decided by the creator. While the language is being shaped, iterating on it answers more than analysis does, so the first tests are coarse and cheap; the strict plan further down is for when there is a considerable implementation.

**The coarse tests**

- **One frontier model**: Opus 5.5 at high effort, or Fable 5.2 at normal; for the first runs the creator chose Opus 5.5 at high effort. Today's frontier is next year's floor. More models and effort levels come when results are favourable; a second vendor comes before anything is called universal.
- **The calls go through Claude Code**, in its non-interactive mode and under the creator's plan (decided by the creator). What it adds to a call is added in every language, so it cancels where languages are compared on tokens generated and on what a correction adds; the fixed part is measured and reported, and two runs are compared only when they were made under the same version ([T-009](../tasks/T-009-runner-and-yardsticks.md)).
- **Yardsticks.** Every figure is a ratio against the same tasks in another language, never a number alone. The set to grow into: a language that is easy to write, a hard one, the two most popular that are neither, and C as the reference for speed on a few kernels written by hand. Start with Python and Rust.
- **A dozen or so tasks**, taken from outside the project, kept fixed from one version of the language to the next so that versions can be compared, with a second set held back so that the language is not shaped to the first. They are [the task set](tasks/README.md): eleven fixed and nine held back, from Exercism's exercises. Mutants of the reference solutions found gaps in the vectors of two fixed tasks; four vectors were added, in files of their own, where the statement decides the answer, and they are reported apart from the source's. Neither set is evidence for or against the form that updates its argument ([ADR-0019](../../spec/adr/0019-in-place-update-and-static-ownership.md)): the exercises written as a list of operations, where that form appears, were passed over, so its absence from these runs means nothing. A small third set reads it in the TRAMA arm ([T-010](../tasks/T-010-the-trama-arm.md)).
- **The expectation is written before each run.**
- **Samples of one model agree with each other**, and that is not evidence that an edge is decided. Six programs from one model agreed on every one of 4,071 inputs ([round 2](../../research/claude/round-2.md), [round 5](../../research/claude/round-5.md)), and where a statement was silent they made the same choice. An edge is read from the statement, or from programs by two vendors or by a person.
- **Only large differences are acted on**: more than a quarter, and only when the interval of the ratio, made from the per-task ratios, lies on one side of 1. At this size anything smaller is noise, and a dozen tasks may not resolve even a quarter; a run that cannot says so ([T-009](../tasks/T-009-runner-and-yardsticks.md), "Reading the result").
- **What is looked at**, in the order of what leads: how many iterations to a correct program; what each iteration adds to the context (the size of the answers of the tools, the code read again); tokens generated; and, from stage 2, tokens read per change inside a repository.
- **A first measurement does not stop the project** for failing to show a saving on small tasks: that is where none is expected. It can show that something is clearly wrong.

**Spellings.** The syntax is chosen construct by construct among the ways existing languages write it (TRAMA-00, rule 4). For each construct: the candidate spellings are counted in tokens ([`SPELLINGS.md`](../research/data/tokens/SPELLINGS.md) is a first table); a model writes and reads small programs in each; and a spelling that can silently mean something else is out whatever it costs. Token counts use the provider's own count wherever a decision rests on them.

**A study with nothing built: the ceiling of reading less** ([annex K](../research/annexes/K-The-ceiling-of-reading-less.md)). The study used 100 public trajectories of Claude Opus 4.8 that resolved Python tasks: 50 tasks, each run in two scaffolds, Claude Code and a generic one. For each, it compared what the agent read with what its own change needed: the definitions it edits in full, the signatures of what they name, and the last test output. The median ceiling by token-turns is 89.1% for Claude Code and 93.2% for the other scaffold; no run is below 25% (MEASURED, `o200k_base`). Code viewed is the largest part of what is read; command output is about an eighth. It is a ceiling, not a saving: it assumes a surface that knew the change in advance. By the rule written before the study, the tool surface ([ADR-0020](../../spec/adr/0020-a-code-first-tool-surface.md)) would be the main work of stage 1; that decision is the creator's.

**The strict phase** begins at stage 2, with a real application written in TRAMA, in Python and in Rust. Everything below this section describes it: the census in two phases, the arms, the decision rule. Its thresholds are proposals until then.

## What the evidence predicts, written before any run

The numbers below are the prior. They are not favourable, and the plan is built so that the cheapest measurement that could confirm them comes first.

- **Models already write the fast language well on small tasks.** In the one study of whole trajectories across languages (annex A §3.3), the two proprietary models solve 96% and 98% of small tasks in Rust, spending 1.16 and 1.36 times the output tokens they spend in Python. The final file is about 300 tokens of several thousand written.
- **So the proposed threshold asks for more than it seems.** "A fifth fewer tokens than the fast language" means a ratio of 0.8 against Rust. A TRAMA exactly as cheap as Python would score 1/1.16 = 0.86 for one model and 1/1.36 = 0.74 for the other. To meet 0.8 on tasks like these, TRAMA has to cost less than Python in process, while being absent from every model's training.
- **In text, TRAMA is not shorter than Python.** Six samples total 479 tokens against 429 for untyped Python, once return types are written as the creator decided (annex D §5; 450 on the starting syntax). A reviewer who wrote sixteen tasks three times, as first attempts, counted 2,613 tokens of TRAMA against 2,075 of Python with type hints and 3,249 of Rust: 1.26 times Python and 0.80 times Rust, and 0.90 times Rust on the tasks where speed matters (`docs/review/_records/round-4`). Those programs have neither `let` nor return types; added by hand, they give about 1.32 and 0.84. Most of the gap to Python was a prelude that lacked what nine of the tasks needed.
- **A new language starts behind.** On a language first released in 2024, the best agent with documentation and a compiler passed 67% of small tasks (annex H §4.3).
- **Where there is room.** On larger programs with shared state, the fast language is not at its ceiling; and TRAMA's semantics can only earn anything where a wrong program would otherwise run: overflow, aliasing, a failure nobody handled.

What would have to be true for the pillars to hold is therefore narrow and can be said in advance: fewer turns and fewer failed attempts than the fast language, on programs large enough for those to matter, with a reference that costs less to carry than it saves.

## The first run of the yardsticks

MEASURED: run `first` ([docs/eval/runs/first](runs/first/SUMMARY.md)), at commit `ddffed2`, through Claude Code 2.1.349, Opus 5.5 at high effort ([T-009](../tasks/T-009-runner-and-yardsticks.md)). The fixed set, 11 tasks, Python and Rust, two samples: 44 cells, 44 calls, 30,197 output tokens of a ceiling of 150,000. The expectation was committed before the first call.

- **Every cell was solved at its first attempt**, 22 of 22 in each language, with no answer lacking code. So no correction happened, and what a correction adds to the context was not measured at all. **On these tasks the loop that leads the project is never exercised**: a set that measures it needs tasks whose first attempts fail.
- **Tokens generated, Rust over Python: 1.15, with a 95% interval of 0.96 to 1.38.** That is inside the published 1.16 to 1.36 and inside the 0.90 to 1.88 a true 1.3 gives at this size. The interval reaches past a quarter and holds 1, so there is nothing to act on.
- **The interval is narrower than round 13 expected.** The per-task spread of the log ratio was 0.28 against the 0.41 assumed, and the interval's half-width is within a quarter: at this spread, 11 tasks resolve a quarter, where only 1% of simulated runs did.
- **The controls held.** The known answer, above. Sample 1 over sample 2: 1.14 in Python and 1.02 in Rust. The floor was 591 tokens at the start and at the end. The context check was clean.
- **The instrument needed one correction before it was trusted.** The first calibration failed its own context check: every call ran in a directory named `trama-call-<random>`, which Claude Code shows the model, and the random part moved the floor by a token or two. Calls now run at one fixed path that names nothing; the rejected calibration is kept in the run directory.
- **The pilot overestimated.** It projected 104,655 output tokens from its first task, `alphametics`, one of the two longest; the run took 30,197. The projection is now scaled by the size of the pilot's task beside the set's.

## The gate of the longer tasks: no loop there either

MEASURED: run `loop-gate` ([docs/eval/runs/loop-gate](runs/loop-gate/SUMMARY.md)), Claude Code 2.1.355, Opus 5.5 at high effort ([T-017](../tasks/T-017-a-task-set-where-the-loop-appears.md)). Twelve longer exercises of the same source, eight of them with state, in Python, one sample: 12 cells, 12 calls, 9,988 output tokens. The expectation was committed before the first call.

- **Twelve of twelve needed no correction, and passed every hidden case.** The rule was to stop at nine or more. Ten were expected. Function-sized tasks from this public source do not exercise the loop for this model, and **the loop has to be measured on changes inside a repository** (T-026 of [the tasks](../tasks/README.md)).
- **What it does not say.** With no failure in twelve, the true share of first attempts that need a correction can still be as high as 22% (95%, one-sided). The exercises and many solutions to them are public, so the model may have seen them; this run cannot tell knowing an exercise from solving it. It says nothing of TRAMA, which no model has written yet, nor of other models.
- **The controls held**: a floor of 635 tokens at the start and at the end, and a clean context check.

## The first time a model writes TRAMA: every answer parses, at 2.7 times the tokens

MEASURED: run `trama-first` ([docs/eval/runs/trama-first](runs/trama-first/SUMMARY.md)), Claude Code 2.1.355, Opus 5.5 at high effort ([T-010](../tasks/T-010-the-trama-arm.md)). The fixed set, 11 tasks, in Python, Rust and TRAMA, two samples: 66 cells, 66 calls, 61,809 output tokens. The expectation was committed before the first call.

**The run judged the answers in TRAMA by the parser alone.** An evaluator built afterwards ([T-027](../tasks/T-027-the-cost-of-writing.md)) checked their types and ran them: **22 of 22 are right**, every case of the source and every added one (`python3 tools/evaluator/judge.py docs/eval/runs/trama-first`). It is a judge for measurements, with its own tests, and takes what `spec/cases` proposes where the specification is open. Python and Rust solved 44 of 44 at the first attempt, so on this set TRAMA could tie on the loop and could not win.

- **The language can be written from a short reference.** 22 of 22 first attempts parse, and none uses a name that nothing defines. 15 and 10 were expected. With no failure in 22, the true share that does not parse can still be as high as 13% (95%, one-sided), and the two samples of a task are not independent.
- **It cost far more to generate than expected**: 2.73 times Python (95% interval 2.01 to 3.70) and 2.08 times Rust (1.60 to 2.71); 1.6 and 1.35 were expected. The reference adds 3,311 input tokens to a first call, against Python's.
- **Most of the excess is thinking, not text** (`node tools/measure_run.mjs docs/eval/runs/trama-first`). Thinking is 61% of what TRAMA generated and 36% in Python, and makes 79% of the difference between the two.
- **It can be cut and is not yet cut enough** ([run `cost-cause`](runs/cost-cause/RESULT.md)): over Python at the same effort, 2.21 at medium and 1.72 at low, with every answer right. A long system text is not a cause; doubts, drafting in the thinking and effort are.
- **A leaner trial reaches 1.20 and 1.22 times Python** at high and low effort ([run `lean`](runs/lean/RESULT.md)), all right and none refused: laws only when asked, one type for whole numbers, `pow` and `abs`, habits accepted. On the tasks it was made from, and with a line against drafting that Python was not given: tried then on eleven others ([run `confirm`](runs/confirm/RESULT.md)), where Python gains nothing from that line.
- **Where the stage closes**: Hebra, the lighter language, generates 1.28 times Python at high effort and 1.22 at low, on 22 tasks and two samples, and as much as Rust; all right ([run `library`](runs/library/RESULT.md)). These figures replace the earlier ones, of one sample.

| Ratio of TRAMA, geometric mean over 11 tasks | over Python | over Rust |
|---|---|---|
| Generated, thinking included | 2.73 (2.01 to 3.70) | 2.08 (1.60 to 2.71) |
| Text of the program (o200k_base) | 1.61 (1.32 to 1.95) | 1.32 (1.05 to 1.66) |
| The same without its laws | 1.12 (0.90 to 1.39) | 0.92 (0.77 to 1.09) |

- **The laws are most of the excess in text.** The prompt asked for none; 16 of 22 answers added them, 83 in all, most of them the examples of the task written again. The reference shows laws beside its functions, which may be why (INFERRED).
- **What the thinking goes to is not known**: the run records its size, not its content. That it is the price of an unfamiliar language is INFERRED, and so is any hope that it falls with use. A longer task would also spread it over more code; this run does not show that.
- **What the programs work around** is in T-010, "What it hands on".
- **The controls held.** Rust over Python was 1.31 (1.05 to 1.63), inside the interval of run `first`; the floor was 635 tokens at the start and at the end; the context check was clean.

**What it means for the pillars.** On small tasks TRAMA costs more than both languages in tokens generated, and in the seconds the calls took. That was expected in direction and is worse in size. It does not test the claim, which is about changes inside a repository, but it sets what the claim has to pay back: on the runs of annex K, between 27% and 45% of the reading at the median, if only the code written costs more, and more than all of it if everything the agent generates does (T-027, "What part 1 found").

## Stage 0.5: the census, in two phases

The census needs no translator. It needs more than a parser, and that is said here so that nobody starts it thinking otherwise: prompts with hidden vectors, a pass that resolves names, a small evaluator used only as the judge of the census, a runner for three vendors, a protocol file and an analysis script. A pilot kit written in review, with 24 prompts, 167 vectors, a translation scheme and an analysis script, is in [`census/kit`](census/README.md).

**Phase A, discovery (open).** About 30 prompts; TRAMA with the instructions alone and with the reference, Python, Rust, Go and Swift; one sample; one round of repair. It decides the prelude, the accepted spellings, the open syntax questions of TRAMA-01 §12, and which fast language is the comparator: the one with the lowest cost per solved first attempt. It decides nothing about stopping. At its end the reference, the prelude with its table of cases, the evaluator and the protocol are frozen and committed.

**Phase B, the test (sealed).** 120 prompts never seen in phase A, written by someone who has read neither the grammar nor the answers of phase A, in registered shares: a third state updated in place, a third text, a third arithmetic at the edges. Results are reported for the whole set and per share. Arms: TRAMA with the frozen reference; the comparator bare; the comparator with a guide of the same size as TRAMA's reference; the comparator with TRAMA's prelude as a library; Python. The current model of three vendors and one model kept out of phase A; two samples per cell.

- **Prompt.** Prose and a signature generated for each language from one schema of neutral types. No neutral name may be a reserved word of any arm. Whether a stop on overflow counts as solved is stated per prompt.
- **What is counted.** For each call, the billed output tokens that the provider's `usage` reports, reasoning included. Reasoning effort is fixed per model in the protocol file, and the phase is run at two settings, the lowest the vendor allows and the default; vendors bill and expose reasoning differently, so ratios are taken within a model only. The reference each arm carries is counted as input and reported.
- **Solved.** The answer parses, every name resolves, it runs in the census evaluator and passes every hidden vector. Rust and Python run with pinned toolchains and flags, one file, no libraries beyond the standard one. Nobody repairs or interprets an answer; an answer the evaluator cannot run is not solved. Vectors are validated by reference solutions in every arm before sealing.
- **The evaluator** is a definitional interpreter of the constructs the prompts need, with the prelude as a table of cases. It is a judge for the census and later a second opinion on the translator; it is not the implementation of the language ([ADR-0018](../../spec/adr/0018-one-notation-translated.md)).
- **Estimate.** Per model and prompt, the mean over samples of the logarithm of tokens; the paired difference between TRAMA and the comparator; one-sided 95% bounds over prompts. Solving: the paired difference of solved rates.
- **The rule has to pass its own control first.** Python against the comparator, and one arm against itself, are run through the same rule. If the rule would stop Python, or sees a difference where there is none, it is not used to stop TRAMA. On the figures of the study in annex A §3.3 a rule of this kind would have stopped Python for one of two vendors, so this is not a formality.
- **GO** when, for at least two of the three current models at default effort, the upper bound of the token ratio is below the threshold and the lower bound of the difference in solving is above −10 points.
- **STOP, and review the foundations,** when for at least two of three the lower bound of the ratio is above the threshold, or solving is clearly more than 10 points lower.
- **Otherwise inconclusive**, and said so. One extension of 120 further sealed prompts is allowed.
- **The threshold is the creator's to set** (TRAMA-00, decisions). The reviewers who examined this rule disagree with a stop at 0.8 on raw first-attempt tokens: first attempts on small tasks are where the thesis itself expects no gain, and three of them propose that the census stop the project only in the bad direction, when TRAMA is clearly dearer than the comparator.
- **Reported next to it:** price-weighted tokens under a frozen price list, with each arm's reference as cached input; tokens per solved attempt; results per share.
- **A check of meaning.** The model is shown a short TRAMA program and asked what it returns, where the answer differs from habit: division and remainder of negative numbers, overflow, the order of a map, an update through a second name, indexes into text. The specification has to determine every expected answer first; in the pilot three of twelve were not determined.
- **Size.** About 5,800 calls and 20 million tokens for both phases and the check of meaning, if a call costs 1,500 output tokens with reasoning: an assumption to be replaced by the first hundred calls.
- **What it can see.** With 120 prompts and two samples a true ratio of 0.70 or lower is recognised four times in five; a true ratio of 0.75 mostly ends as inconclusive. That is the resolution of a first-attempt test at any affordable size.

A first look at what the census will find is in [`docs/research/data/census`](../research/data/census/README.md): 58 probes of forms that other languages make habitual, run through the parser. 28 are rejected, and some of the rest parse with another meaning (`"hello ${name}"` keeps the `$`; a line that starts with `-` after a split sum is a separate statement; `total // 2` is `total` and a comment). The probes were written to look for failures, so the share says nothing about how often a model writes them; the census does.

## Stage 1: a futility look, then the comparison

Stage 1 does not try to prove the pillars. It tries to find out cheaply whether they are out of reach.

1. **A checker and a naive translator**: every value copied where it might be shared. It is enough to run TRAMA programs and to count the model's tokens; it says nothing about speed.
2. **Thirty tasks, three arms, three vendors, one run each.** Stop if the lower bound of the token ratio against the fast baseline is above 0.8.
3. **Speed is tested apart**, by translating programs by hand with the ownership rules the translator would use, before the translator has them ([ADR-0008](../../spec/adr/0008-implementation-and-back-end.md) records a first such spike).
4. Only if neither says stop: the full comparison below.

## What is measured, per task and per run

| Measure | Pillar | How |
|---|---|---|
| Solved, by hidden checks on behaviour | — | The only measure of success, and it is reported first. No check reads how the answer was written |
| Model time | 1 | Reasoning plus output tokens as billed, and the number of calls. No provider reports seconds of generation, and seconds measured by the client include queueing; they are recorded from streaming timestamps, with the arms interleaved in random order inside each task, and reported as a check. Time spent by the checker, the translator, the target's compiler and the tests is excluded, and reported apart |
| Tokens | 2 | Every input and output token of the run as the provider's `usage` reports them, cached and uncached input kept apart, failed runs included, and the reference each arm carries counted as its input. Money is reported next to it under a frozen price list. Ratios are compared within a vendor only: tokenizers differ |
| Turns | 1, 2 | Each turn sends the whole conversation again, so turns drive both |
| The two halves of the ratio | 1, 2 | Tokens up to the first program that checks (the price of unfamiliarity) and tokens after it (what the semantics earn or cost), so that a negative result says which half failed |
| Speed of the result | 3 | For each task that both arms solved, the ratio of user-space instructions retired, in a published container with pinned compilers and flags; the geometric mean with an interval, by family of program (index loops, pipelines over records, numeric reductions, recursion). Wall-clock time on a pinned core and peak memory are secondary. Each task runs at two input sizes, so that a copy that was not removed shows as a change of order |
| Wrong and running | 3 | Solutions that pass what the model itself checked and fail the hidden checks, by cause. A family of tasks seeded for overflow, aliasing and unhandled failure is registered in advance and reported apart: it is the one place where TRAMA's meanings can earn anything in stage 1 |
| Every diagnostic of every attempt, by model, code and construct | — | The error census of ADR-0015, with what each code cost in turns |

## Arms

| Arm | What it is |
|---|---|
| **TRAMA** | The served reference, the command that checks and runs a text, and the translator |
| **Python** | The language models know best |
| **The fast baseline** | The compiled language that costs least per solved task in the pilot, among Rust, Swift, C++ and Go. It is frozen before the comparison and independently of the language TRAMA is translated to, so that the choice of target cannot make the comparison easier |
| **The fast baseline, written plainly** | The same language with a short guide of the same size for every model: pass by value, copy freely, propagate failures with the language's own form, no lifetimes or manual memory. Overflow checks on. It is the control that says whether TRAMA's gain, if any, could be had with a page of advice |

**One scaffold for every arm.** One shell tool and one prompt template; only the name of the language, the file name and the command that checks and runs differ. TRAMA is a command line here like the others: a purpose-built tool for one arm would make a difference in tokens measure the harness.

**Equal effort on every arm's instructions.** TRAMA's reference is tuned on the development set. Each baseline gets a guidance text of the same token budget, written by an agent told to minimise that arm's cost over the same number of iterations. Both versions of each baseline are reported, and the decision is taken against the stronger.

## The decision rule

Written before any run and not changed afterwards. The thresholds of the gate were set by the creator; the numbers marked *proposed* wait for him.

- **What decides.** The ratio of TRAMA to a baseline, per task, on the logarithm of tokens, from a model with a random effect per task. A run that fails enters at the cap on tokens that the protocol fixes, so a loop still counts. The ratio of total tokens over tasks solved is reported next to it and must not point the other way. The bound is one-sided at 95%.
- **Why not the ratio of totals alone.** It is what is paid, and it is carried by a few expensive tasks: in a simulation with the variances of the study in annex A §3.3, a true ratio of 0.65 was recognised 24% of the time at 100 tasks by the ratio of totals and 94% of the time by the paired ratio.
- **The pillars are met** when, for at least two of three vendors and against the fast baseline in its stronger version: the upper bound of the token ratio is below 0.8 (*proposed*); reasoning plus output tokens and calls are lower; the lower bound of the difference in success is above −5 points; and the geometric mean of the speed ratio is within 1.25 (*proposed*), reported by family. Against Python: tokens not above it.
- **The gate: keep going** while, for at least two of three vendors, the estimated token ratio against the fast baseline is at most 1.0 and the estimated difference in success is no lower than −5 points. Two arms that are in truth equal pass this more often than not. It is a gate and not the goal.
- **Stop and go back to the foundations** when, for two of three vendors and against both baselines, the ratio is at least 1.3 or success is 10 points lower. Stopping is not giving up: nothing further is built on the notation as it is, and the decisions it rests on are reviewed with the census and the trajectories in hand.
- **Between the two**, the census and the cost of each diagnostic say what to change; one change is made and the run is repeated once, on a second sealed set. A second "between" counts as stop. Under the prior written above this is the likely path, which is why the census and the futility look come first.

**Complexity follows results.** Each stage adds what the stage before showed to be worth adding, and nothing is specified or built further ahead than the next measurement.

## Task families

| Family | From stage | What a task asks | Checked on |
|---|---|---|---|
| **Definitions** | 1 | Write a function or a small program from a statement in prose | Hidden input and output vectors, the same for every arm |
| **Programs with state** | 1 | Several hundred lines: shared state, several kinds of failure, more than one module. Where the fast baseline is not at its ceiling | The same |
| **Performance** | 1 | The same problems with inputs scaled by a generator | The vectors, then the speed measure |
| **Seeded for silent errors** | 1 | Inputs that overflow, alias or fail | Whether the wrong program ran |
| **Repairs and changes** | 2 | Repair a definition from a diagnostic; change a signature that has many callers; reuse something that exists | Hidden vectors; turns and tokens to a passing state |
| **Scripts over tools** | 3 | Use external tools to get an answer or cause an effect, against a recorded tool world | The state of the world afterwards and the value returned |
| **Tuned performance** | 4 | Bring a function under a cost target without changing its results | Counters, and equality with the unplanned version |

## Size and budget

- **Sizes come from a pilot.** Twenty tasks in every arm give the variance between tasks and between runs; the number of tasks and repetitions is computed from it. With the paired ratio, about 100 tasks per sealed set are enough for a true ratio of 0.65; nothing of this size can recognise a true ratio of 0.75 against a bound of 0.8.
- **A development set and two sealed sets.** The sealed sets are never used while the grammar or the reference is being changed; the second exists for the one permitted repeat.
- **Money is not what binds; tasks are.** Tasks with trustworthy hidden checks are scarce, and the public sets that exist are either solved almost completely by current models or have defects in their checks.
- **Steps, each of which can end the spending**: the census; the futility look; the pilot, with one arm run against itself; the development run; one confirmatory run on a sealed set.

## Task format

A task is neutral between languages, so that every arm can be scored by the same checks:

```json
{
  "id": "top-customers",
  "family": "definitions",
  "prompt": "Write a function `top` that takes a list of orders and a number n and returns the n customers who paid the most, highest first, as pairs of customer id and total. Only orders with status Paid count. When two customers have the same total, the one whose first paid order comes earlier in the list comes first. Totals fit in 64 bits.",
  "types": "Order has id (natural number), customer (text), total (integer, in cents), status (Paid, Open or Refunded).",
  "world": null,
  "checks": [
    { "kind": "vectors", "function": "top", "cases": "top-customers.cases.json" }
  ]
}
```

- **Every edge is stated in neutral words**: ties, ranges of numbers, what an empty input gives. A statement that leaves a tie open would favour the language whose maps keep insertion order.
- **A fixed set of neutral types** (integers of stated range, text, lists, records, one-of-several), and adapters for each arm generated from one published schema.
- **No check reads the program.** A check of the effect row, say, would exist for one arm only.
- **Whether a stop on overflow counts as solved** is said by each task: where the statement bounds the numbers, a stop is a failure.
- Edge cases are a registered share of the vectors, and results are reported with and without them.
- **Where tasks come from.** Contest problems published after the newest model's training ended, each checked with a reference solution in every arm; performance tasks from the same problems with inputs scaled by a generator. The public sets read so far do not fit as they are: one is solved 92% to 100% by current models and has reported defects in its fixtures; another has no Rust and scores efficiency against a solution in the same language (a reviewer's reading, `docs/review/_records/round-4/J4.md`).

## Method

- **Whole trajectories.** Tokens are sums over a run, not the size of the final file.
- **The protocol is a file.** Arms, models and their versions, reasoning effort, whether calls run in parallel, cache settings, the scaffold, the caps on turns, tokens and minutes, prompts, repetitions, the analysis script and the decision rule are committed before the first run of a step, and a run names the commit it used.
- **The analysis is tested before there is data.** The script runs on simulated trajectories with a known difference, and on the run of one arm against itself, which must report none.
- **Counts come from the provider.** Offline tokenizers are kept as a check that runs without a network; no decision rests on them.
- **Distributions reported next to medians.**
- **The reference text is the served one.**
- **Tasks are independent of the design.** None comes from the examples of this repository.
- **Real agents are not part of continuous integration.** They cost quota. Continuous integration runs the suite against the reference solutions.

## What a result decides

| Result | Consequence |
|---|---|
| The census says stop, by a rule that passed its own control | Nothing is built; the foundations are reviewed |
| An existing language is written as validly as TRAMA from a reference of the same size | Adopt it or translate to it before designing further |
| First-attempt validity is far below the baselines' | The grammar and the reference change before anything is built |
| The futility look says stop | The same as the first row, with trajectories to read |
| TRAMA meets the pillars | Stage 2 starts |
| TRAMA passes the gate and misses the pillars | One more stage only if the two halves of the ratio show where the missing saving is |
| TRAMA beats the fast baseline and not its plainly written version | The gain is advice, not a language: publish the advice |
| Translated code is slower than the factor allows in a family | Two iterations of the translator; after that the semantics that force the cost are judged |
| One construct accounts for most errors | Remove or change it (TRAMA-01 §12) |

## Questions from the later proposals

Each proposal from ADR-0009 to ADR-0019 names what has to be measured before it is accepted. The list is in [the second round, §10](../research/02-Second-round.md); none of it is asked before stage 2.
