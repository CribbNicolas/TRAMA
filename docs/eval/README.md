# Evaluating TRAMA

Status: **proposed plan**. Nothing here is implemented. It follows the pillars and the stages of [TRAMA-00](../../spec/TRAMA-00-Principles-and-Scope.md), [ADR-0018](../../spec/adr/0018-one-notation-translated.md), and the measurement advice of annexes [A](../research/annexes/A-Languages-for-agents.md) §3.3 and [C](../research/annexes/C-Performance-without-low-level-authoring.md) §6.

## The question

The three pillars, as measurements. When a model writes TRAMA and not an existing language:

1. does it reach a correct program in **less of its own time**, thinking and writing;
2. does the whole task take **significantly fewer tokens**, input and output;
3. is the program that results **fast and of a high standard**?

The reference points are not favourable. Frontier models spend about 1.3 times the output tokens of Python in a less familiar language at equal accuracy (annex A §3.3). On a language first released in 2024, the best agent with documentation and a compiler passed 67% of small benchmark tasks (annex H §4.3), so a deficit in success is the thing to expect, and success is reported before anything else. In size, six samples in TRAMA's short form total 450 tokens against 429 for untyped Python, and the two larger ones are 23% to 49% below Rust (annex D §5; one tokenizer for the totals, none of them current).

**What is expected, written before any run.** Against Python, no saving in the text itself: the gain, if there is one, is in fewer failed attempts and in a result that is much faster. Against the language a model must write to get that speed, a saving in tokens and time that is large enough to see. If neither shows, the language has no reason to exist as it is.

## Stage 0.5: the census, which needs almost nothing to be built

`tools/check_examples.py` parses TRAMA today. The census adds one pass to it, which resolves every name against the prelude and the tools the prompt describes, because a first look showed that most first attempts parse and few would check: of 24 scripts a reviewer wrote from the reference alone, 20 parsed and 3 used only names that exist.

- **Prompts**: 60 small tasks stated in prose with a signature in words (30 pure functions, 30 scripts over a described set of tools), each also solvable in Python. They are written by someone who has not read the grammar, and none is reused as an evaluation task.
- **Arms**: the server instructions alone; instructions plus the syntax reference. The same tasks in Python and in each candidate target of translation ([ADR-0008](../../spec/adr/0008-implementation-and-back-end.md)), parsed by their own parsers, as the yardstick. The `usage` field of every call is kept: output and reasoning tokens per first attempt, by language, cost nothing more and are the first reading of pillars 1 and 2.
- **Models**: one frontier model from each of three vendors, three samples per cell. One further model is kept out of every round of tuning and used only at the end.
- **Measured**: the share of first attempts that parse; the share whose names all resolve; every rejected construct and every unknown name, by model; the forms that parse and mean something else, found by detectors written for the known ones (the probes below) and by reading a sample of the accepted answers; and the same shares after one round of repair from the diagnostics.
- **It decides**: the open syntax questions of TRAMA-01 §12; the first accepted spellings and the first diagnostics for foreign forms ([ADR-0015](../../spec/adr/0015-a-reader-fitted-to-its-authors.md)); the names and argument order of the prelude, taken from what models write unprompted.
- **It cannot decide** whether the programs are right. Resolved names are not a type check.
- **Cost**: about 12 million tokens, an estimate to be replaced by the first hundred calls.

A first look at what the census will find is in [`docs/research/data/census`](../research/data/census/README.md): 55 probes of forms that other languages make habitual, run through the parser. 26 are rejected, and some of the rest parse with another meaning (`"hello ${name}"` keeps the `$`; a line that starts with `-` after a split sum is a separate statement; `total // 2` is `total` and a comment). The probes were written to look for failures, so the share says nothing about how often a model writes them; the census does.

## What is measured, per task and per run

| Measure | Pillar | How |
|---|---|---|
| Solved, by hidden checks on behaviour | — | The only measure of success, and it is reported first. No check reads how the answer was written |
| Model time | 1 | The time the model spends generating, summed over the run: reasoning and output. Reported as seconds of generation and as reasoning plus output tokens, since seconds depend on the provider's load. Time spent by the checker, the translator, the target's compiler and the tests is excluded, and reported apart |
| Tokens | 2 | Every input and output token of the run as the provider's `usage` reports them, cached and uncached input kept apart, failed runs included. The headline is total tokens over all runs divided by tasks solved. Money is reported next to it under more than one price list |
| Turns | 1, 2 | Each turn sends the whole conversation again, so turns drive both |
| Speed of the result | 3 | Run time and peak memory of the solution on fixed inputs, on one machine, with repetitions; deterministic counters where the toolchain has them |
| Wrong and running | 3 | Solutions that pass what the model itself checked and fail the hidden checks, by cause: overflow, aliasing, an unhandled failure, an off-by-one |
| Share of turns that end in a syntax or type error | 1 | The price of unfamiliarity |
| Every diagnostic of every attempt, by model, code and construct | — | The error census of ADR-0015, with what each code cost in turns |
| Identical resubmissions, and edits after the first passing state | 1 | Loops and polishing |

## Arms

| Arm | What it is |
|---|---|
| **TRAMA** | The served reference, one tool that checks and runs a text, and the translator |
| **Python** | The same tasks written in Python with the agent's usual file and shell tools. The language models know best |
| **The target language** | The same tasks written directly in the language TRAMA is translated to ([ADR-0008](../../spec/adr/0008-implementation-and-back-end.md)), with its own compiler and tools. What a model has to write today for the same speed |

The baselines are real languages as they are. Nothing is restricted, wrapped or tuned by the project, so nothing about them is the project's choice. TRAMA is also run without the syntax reference, to see what the reference is worth.

## The decision rule

Written before any run and not changed afterwards. The thresholds of the gate were set by the creator; the numbers marked *proposed* wait for him.

- **Unit.** Total tokens over all runs divided by tasks solved, and the same for model time. Ratios are TRAMA over a baseline, with an interval from a bootstrap that resamples tasks. A fit on the logarithm of cost per task is reported too and does not decide: it hides the runs that loop.
- **The pillars are met** when, for at least two of three vendors and against the target-language arm: the upper bound of the token ratio is below 0.8 (*proposed*: a fifth fewer is the least that counts as significant); the upper bound of the time ratio is below 1.0; success is no more than 5 points lower; and the median run time of TRAMA's solutions is within 1.25 times that arm's (*proposed*). Against the Python arm: tokens and time not above it, and solutions that are faster.
- **The gate: keep going** while, for at least two of three vendors and against either baseline, the estimated ratios of tokens and of time are at most 1.0 and the estimated difference in success is no lower than −5 points. Two arms that are in truth equal pass this about half the time. That is intended: the pillars ask for better, not for equal.
- **Stop and go back to the foundations** when, for two of three vendors and against both baselines, a ratio is at least 1.3 or success is 10 points lower. Stopping is not giving up: nothing further is built on the notation as it is, and the decisions it rests on (ADR-0002 first) are reviewed with the census and the trajectories in hand.
- **Between the two**, the census and the cost of each diagnostic say what to change; one change is made and the run is repeated once, on a second sealed set. A second "between" counts as stop.

**Complexity follows results.** Each stage adds what the stage before showed to be worth adding, and nothing is specified or built further ahead than the next measurement.

## Task families

| Family | From stage | What a task asks | Checked on |
|---|---|---|---|
| **Definitions** | 1 | Write a function or a small program from a statement in prose | Hidden input and output vectors, the same for every arm, including the edges where languages differ: large integers, empty inputs, failures |
| **Performance** | 1 | The same, with inputs large enough that the way it runs matters | The vectors, then run time and memory against the other arms |
| **Repairs and changes** | 2 | Repair a definition from a diagnostic; change a signature that has many callers; find and use something that already exists | Hidden vectors; turns and tokens to a passing state |
| **Scripts over tools** | 3 | Use external tools to get an answer or cause an effect, against a recorded and resettable tool world | The state of the world afterwards and the value returned |
| **Tuned performance** | 4 | Bring a function under a cost target without changing its results | Deterministic counters, and equality with the unplanned version |

## Size and budget

- **Sizes come from a pilot.** Twenty tasks in every arm give the variance between tasks and between runs; the number of tasks and repetitions for the deciding run is computed from it. Until then the working figure is at least 100 tasks: the study the handicap comes from used 100 problems, found that the identity of the problem explains most of the variance, and still left some ratios unresolved (annex A §3.3).
- **A development set and two sealed sets.** The sealed sets are never used while the grammar or the reference is being changed; the second exists for the one permitted repeat.
- **Money is not what binds.** A reviewer's estimate for a plan several times this size was between 500 and 1,300 dollars at cached prices. Tasks with trustworthy hidden checks are the scarce thing, which is why they are taken from public sets.
- **Steps, each of which can end the spending**: the census; the pilot, with an A/A run of one arm against itself; the development run; one confirmatory run on a sealed set.

## Task format

A task is neutral between languages, so that every arm can be scored by the same checks:

```json
{
  "id": "top-customers",
  "family": "definitions",
  "prompt": "Write a function `top` that takes a list of orders and a number n and returns the n customers who paid the most, highest first, as pairs of customer id and total. Only orders with status Paid count.",
  "types": "Order has id (natural number), customer (text), total (decimal), status (Paid, Open or Refunded).",
  "world": null,
  "checks": [
    { "kind": "vectors", "function": "top", "cases": "top-customers.cases.json" },
    { "kind": "effects", "function": "top", "expected": [] }
  ]
}
```

A script task has a `world` (the recorded tools and their starting state) and checks on the world's final state and on the returned value, as JSON. Each arm has an adapter that turns `types` into its own declarations and calls the function with the cases. A test verifies that a reference solution passes in every arm and that no task passes unchanged.

Tasks are taken from public sets and not written by the project: definition tasks by checked translation, as the benchmark translations of annex H §4.1 do; performance tasks from a public benchmark of programs with a time to beat (annex C §6); script tasks, when their stage comes, from a public agent benchmark with a tool world (annex E). Which sets is decided with the protocol, after reading each at its source.

## Method

- **Whole trajectories.** Tokens and time are sums over a run, not the size of the final file.
- **The protocol is a file.** Arms, models and their versions, reasoning effort per model, caching on or off, the size of the harness around the task, prompts, repetitions, the analysis script and the decision rule are committed before the first run of a step, and a run names the commit it used. The four kinds of token are stored for every call.
- **The analysis is tested before there is data.** The script runs on simulated trajectories with a known difference, and on the A/A run, which must report none.
- **Counts come from the provider.** Offline tokenizers are kept as a check that runs without a network; no decision rests on them, because none of them is the tokenizer of a current model.
- **Distributions reported next to medians.**
- **The reference text is the served one.** Evaluations use the exact text the tool returns for the version under test.
- **Tasks are independent of the design.** None comes from the examples of this repository.
- **Speed is measured where it can be repeated.** One machine, repetitions, a rank test; counters decide where they exist, because wall-clock results travel badly between machines: in one benchmark reference patches stayed valid across machines in only 11 of 140 tasks (annex C §6.2).
- **Real agents are not part of continuous integration.** They cost quota. Continuous integration runs the suite against the reference solutions.

## What a result decides

| Result | Consequence |
|---|---|
| First-attempt validity in the census is far below the baselines' | The grammar and the reference change before anything is built |
| TRAMA meets the pillars against the target language and the gate against Python | Stage 2 starts |
| TRAMA passes the gate and misses the pillars | One more stage is allowed only if the trajectories show where the missing saving is |
| TRAMA is stopped by the rule | Nothing more is built on the notation as it is; its foundations are reviewed |
| Translated code is slower than the factor allows | The translator, or the semantics it has to honour, is the problem; the notation is not judged by it |
| One construct accounts for most syntax errors | Remove or change it (TRAMA-01 §12) |
| Laws report more wrong properties than bugs | Revisit how laws are written and shown (ADR-0006) |

## Questions from the later proposals

Each proposal from ADR-0009 to ADR-0018 names what has to be measured before it is accepted. The list is in [the second round, §10](../research/02-Second-round.md).
