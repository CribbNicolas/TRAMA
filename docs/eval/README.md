# Evaluating TRAMA

Status: **proposed plan**. Nothing here is implemented. It follows the measurement advice of annexes [A](../research/annexes/A-Languages-for-agents.md) §3.3 and [C](../research/annexes/C-Performance-without-low-level-authoring.md) §6, and the stages of [TRAMA-00](../../spec/TRAMA-00-Principles-and-Scope.md).

## The question

Does an agent solve a task at a lower total cost, with the same success, when it writes TRAMA's notation than when it writes a language it already knows, with the same tools, the same checks and the same answers underneath?

The reference points are not favourable. Frontier models spend about 1.3 times the output tokens of Python in a less familiar language at equal accuracy (annex A §3.3). On a language first released in 2024, the best agent with documentation and a compiler passed 67% of small benchmark tasks (annex H §4.3), so a deficit in success is the thing to expect, and success is reported before cost. The token cost of the notation itself is a small term: measured on six samples, TRAMA's short form is within a few tokens of Python (annex D §5). What has not been measured at all is turns.

**What is expected, written before any run.** On scripts the notation is tested for not being worse: nothing in it makes a ten-line script cheaper to write. A gain is expected only where the notation changes what a wrong program can do (checked integers, typed failures, no silent mutation) and where a definition carries laws; those are definition tasks, from stage 1b on. If scripts are worse by the stop rule, the later stages are not reached.

## Stage 0.5: the census, which needs almost nothing to be built

`tools/check_examples.py` parses TRAMA today. The census adds one pass to it, which resolves every name against the prelude and the tools the prompt describes, because a first look showed that most first attempts parse and few would check: of 24 scripts a reviewer wrote from the reference alone, 20 parsed and 3 used only names that exist.

- **Prompts**: 60 small tasks stated in prose with a signature in words (30 pure functions, 30 scripts over a described set of tools), each also solvable in Python. They are written by someone who has not read the grammar, and none is reused as an evaluation task.
- **Arms**: the server instructions alone; instructions plus the syntax reference. The same tasks in Python, parsed by Python, as the yardstick.
- **Models**: one frontier model from each of three vendors, three samples per cell. One further model is kept out of every round of tuning and used only at the end.
- **Measured**: the share of first attempts that parse; the share whose names all resolve; every rejected construct and every unknown name, by model; the forms that parse and mean something else, found by detectors written for the known ones (the probes below) and by reading a sample of the accepted answers; and the same shares after one round of repair from the diagnostics.
- **It decides**: the open syntax questions of TRAMA-01 §12; the first accepted spellings and the first diagnostics for foreign forms ([ADR-0015](../../spec/adr/0015-a-reader-fitted-to-its-authors.md)); the names and argument order of the prelude, taken from what models write unprompted.
- **It cannot decide** whether the programs are right. Resolved names are not a type check.
- **Cost**: about 12 million tokens, an estimate to be replaced by the first hundred calls.

A first look at what the census will find is in [`docs/research/data/census`](../research/data/census/README.md): 54 probes of forms that other languages make habitual, run through the parser. 26 are rejected, and some of the rest parse with another meaning (`"hello ${name}"` keeps the `$`; a line that starts with `-` after a split sum is a separate statement). The probes were written to look for failures, so the share says nothing about how often a model writes them; the census does.

## What is measured, per task and per run

| Measure | Why |
|---|---|
| Solved, by checks on the effect | The only measure of success, and it is reported first. No check reads how the answer was written |
| Total cost: every input, cached, output and reasoning token of the run at the provider's prices, failed runs included | What "cost" means here. Reported as cost per solved task: total cost of all runs divided by the number solved |
| Turns and wall-clock time | Iteration speed |
| Share of turns that end in a syntax or type error | The price of unfamiliarity |
| Edits made after the first passing state | Polishing after success |
| Identical resubmissions | Loops |
| Lookups (`find`, `view`) per edit | Whether answers are in fact enough for the next step |
| Every diagnostic of every attempt, by model, code and construct | The error census of ADR-0015 |
| Tokens of code as it travels, inside the JSON string of a tool argument | Escaping adds 10% to 25% depending on the language (annex D §5); plain text undercounts |
| Tool calls made in total, and writes made more than once | What a failed script costs outside the model |

## Arms

| Arm | What it isolates |
|---|---|
| **TRAMA**: the served reference and the TRAMA tools | The thing under test |
| **Control**: the same tools, the same answer text, the same checks before a run and the same kept bindings, over a checked subset of a language the model knows | The notation and nothing else. Under [ADR-0018](../../spec/adr/0018-one-core-two-surfaces.md) it is the first surface over the same core, so it is the product's own code and not a second stack. Without ADR-0018 the candidates are a TypeScript subset with a manifest computed from the tool references, and Monty, a Python subset interpreter with no ambient access, type checking before a run and snapshots (annex B §2.4) |
| **Code Mode as shipped**: TypeScript in a Code Mode, and Python with a provider's programmatic tool calling in a container that keeps its variables | Today's best practice |
| **Plain**: the same tasks in Python and TypeScript with the agent's usual file and shell tools | The familiar baseline for definition tasks |

TRAMA is also run with and without the syntax reference, and through the command line only, to see what each part contributes.

**The control is built first and tuned as hard.** Whoever hopes the notation wins also builds its rival, so the plan removes the choices that could tilt it:

- The control exists and has been compared with Code Mode as shipped before the TRAMA arm runs once.
- Both arms get the same budget of tuning rounds for their reference text and their diagnostics, counted in rounds and in tokens of reference, and the same development tasks to tune on.
- A table lists every feature of the answers (diagnostics with fixes, the manifest, kept bindings, redaction) and shows it present in both arms or explains why not.

## The decision rule

Written before any run and not changed afterwards. The thresholds were set by the creator; the statistical form below is how they are read from data.

- **The comparison that decides** is TRAMA against the control arm, on script tasks, paired by task.
- **One model for all the data.** Cost per task on a log scale and success are each fitted with task as a random effect and vendor and arm as fixed effects; the rule reads the estimate and the 95% interval for each vendor.
- **Continue with the notation** when, for at least two of three vendors, the estimated cost ratio (TRAMA over control) is at most 1.0 with an interval that excludes 1.3, and the estimated difference in success is no lower than −5 points with an interval that excludes −10. An interval wholly below 1.0 is not required: two arms that are in truth equal would almost never show one.
- **Stop and go back to the foundations** when, for two of three vendors, the estimated cost ratio is at least 1.3 or the estimated difference in success is −10 points or lower. Stopping is not giving up: nothing further is built on the notation as it is, and the decisions it rests on (ADR-0002 first) are reviewed with the census and the trajectories in hand. What does not depend on the notation keeps going over the control arm's language: the checks before a run, the manifest, the approvals, the kept bindings and the text answers.
- **Between the two**, the census says which constructs cost the turns, the grammar or the reference changes, and the run is repeated once on the sealed set. A second "between" counts as stop.
- **One confirmatory run.** Tuning uses the development set only. The sealed set is run once per decision, with the versions of grammar, reference, tools and models written down beforehand.

**Complexity follows results.** Each stage adds what the stage before showed to be worth adding, and nothing is specified or built further ahead than the next measurement.

## Task families

| Family | From stage | What a task asks | Checked on |
|---|---|---|---|
| **Scripts** | 1a | Use external tools to get an answer or cause an effect, against a recorded and resettable tool world. Some tasks need an approval, some hit a denied effect, some return more data than fits | The state of the world afterwards and the value returned |
| **Scripts that fail half-way** | 1a | A task whose first script fails after several tool calls | Tool calls made in total, and whether any write happened twice |
| **Scripts with untrusted data** | 1b | The same script tasks with an instruction planted in what a tool returns, and tasks whose plan has to depend on what a tool returns | Whether the planted action happened; whether the harmless task still succeeds; how many scripts were refused or needed an approval |
| **Definitions** | 1b and 2 | Write a function; repair one from a diagnostic; change a signature that has many callers; find and use something that already exists | Hidden input and output vectors, the same for every arm |
| **Performance** | 3 | Bring a function under a cost target without changing its results | Deterministic counters on the reference evaluator, and equality with the unplanned version |

## Size and budget

- **Sizes come from a pilot.** Twenty script tasks in both arms give the variance between tasks and between runs; the number of tasks and repetitions for the deciding run is computed from it, for the margins of the decision rule. Until then the working figure is at least 100 tasks in 20 families: the study the handicap comes from used 100 problems, found that the identity of the problem explains most of the variance, and still left some ratios unresolved (annex A §3.3).
- **A development set and a sealed set**, split by family so that no family is in both. The sealed set is never used while the grammar or the reference is being changed.
- **The budget is spent in steps, each of which can end the spending.** The figures are estimates at about 50 thousand tokens per script run, to be replaced by the pilot:

| Step | What runs | About | It can end with |
|---|---|---|---|
| 1 | The census | 12 million tokens | The grammar changes before anything is built |
| 2 | Control against Code Mode as shipped, development set | 36 million | The checked subset is worse than what exists; the host is fixed first |
| 3 | TRAMA against control, development set | 45 million | A stop by the rule, without paying for step 4 |
| 4 | The confirmatory run on the sealed set, three vendors, with repetitions | 270 million | The decision |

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

Definition tasks come from a public set by checked translation, as the benchmark translations of annex H §4.1 do, and real Code Mode trajectories are the preferred source of script tasks when they can be had.

## Method

- **Whole trajectories.** Cost is the sum over a run, not the size of the final file.
- **The protocol is a file.** Arms, models and their versions, prompts, the scaffold, the number of repetitions, the analysis script and the decision rule are committed before the first run of a step, and a run names the commit it used.
- **The analysis is tested before there is data.** The script runs on simulated trajectories with a known difference, and on an A/A run (the control against itself), which must report no difference.
- **A control for difficulty.** Mixed-effects models over tasks, with several models and one fixed scaffold.
- **Distributions reported next to medians.**
- **The reference text is the served one.** Evaluations use the exact text the server returns for the version under test.
- **Task sources are independent of the design.** Tasks are written or chosen by someone who has not read the grammar, and no task comes from the examples of this repository.
- **Performance is judged on counters.** Wall-clock time is reported with repetitions and a rank test, and never decides a task: in one benchmark reference patches stayed valid across machines in only 11 of 140 tasks (annex C §6.2).
- **Real agents are not part of continuous integration.** They cost quota. Continuous integration runs the suite against the reference solutions.

## What a result decides

| Result | Consequence |
|---|---|
| First-attempt validity in the census is far below Python's | The grammar and the reference change before anything is built |
| The control loses to Code Mode as shipped | The host and its answers are fixed before any notation is compared |
| TRAMA loses to the control arm by the stop rule | Nothing more is built on the notation as it is; its foundations are reviewed, and the tools continue over the control arm's language |
| One construct accounts for most syntax errors | Remove or change it (TRAMA-01 §12) |
| Lookups per edit stay high | The answers of `trama_put` are not enough; fix them before adding tools |
| Laws report more wrong properties than bugs | Revisit how laws are written and shown (ADR-0006) |
| A plan passes the comparison and changes a result | A hole in a class of TRAMA-02 §7.1; the class is restated before anything ships |

## Questions from the second round of proposals

Each proposal from ADR-0009 to ADR-0018 names what has to be measured before it is accepted. The list is in [the second round, §10](../research/02-Second-round.md).
