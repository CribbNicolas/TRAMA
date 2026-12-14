# Evaluating TRAMA

Status: **proposed plan**. Nothing here is implemented. It follows the measurement advice of annexes [A](../research/annexes/A-Languages-for-agents.md) §3.3 and [C](../research/annexes/C-Performance-without-low-level-authoring.md) §6, and the stages of [TRAMA-00](../../spec/TRAMA-00-Principles-and-Scope.md).

## The question

Does an agent solve a task at a lower total cost, with the same success, when it writes TRAMA through TRAMA's tools than when it writes a language it already knows through the same tools?

The reference points are not favourable. Frontier models spend about 1.3 times the output tokens of Python in a less familiar language at equal accuracy (annex A §3.3). On a language first released in 2024, the best agent with documentation and a compiler passed 67% of small benchmark tasks (annex H §4.3), so a deficit in success is the thing to expect, and success is reported before cost. The token cost of the notation itself is a small term: measured on six samples, TRAMA's short form is within a few tokens of Python (annex D §5). What has not been measured at all is turns.

## Stage 0.5: the census, which needs nothing to be built

`tools/check_examples.py` parses TRAMA today, so the first measurement can run before any implementation.

- **Prompts**: 60 small tasks stated in prose with a signature in words (30 pure functions, 30 scripts over a described set of tools), each also solvable in Python.
- **Arms**: the server instructions alone; instructions plus the syntax reference. The same tasks in Python, parsed by Python, as the yardstick.
- **Models**: one frontier model from each of three vendors, three samples per cell.
- **Measured**: the share of first attempts that parse; every rejected construct, by model; the constructs that parse and mean something else (found by reading a sample of the accepted answers).
- **It decides**: the open syntax questions of TRAMA-01 §12; the first accepted spellings and the first diagnostics for foreign forms ([ADR-0015](../../spec/adr/0015-a-reader-fitted-to-its-authors.md)); the names and argument order of the prelude, taken from what models write unprompted.
- **It cannot decide** whether the programs are right. A parse is not a type check.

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
| **Control**: the same tools, the same answer text, the same checks before a run and the same kept bindings, over a checked subset of a language the model knows | The language itself. Two candidates exist: a TypeScript subset with a manifest computed from the tool references, and Monty, a Python subset interpreter with no ambient access, type checking before a run and snapshots (annex B §2.4) |
| **Code Mode as shipped**: TypeScript in a Code Mode, and Python with a provider's programmatic tool calling in a container that keeps its variables | Today's best practice |
| **Plain**: the same tasks in Python and TypeScript with the agent's usual file and shell tools | The familiar baseline for definition tasks |

TRAMA is also run with and without the syntax reference, and through the command line only, to see what each part contributes.

## The decision rule

Written before any run and not changed afterwards. The numbers were set by the creator.

- **The comparison that decides** is TRAMA against the control arm, on script tasks, paired by task.
- **Continue with the language** when, for at least two of three vendors, the upper bound of the 95% interval of the cost ratio (TRAMA over control) is at most 1.0 and the lower bound of the difference in success is at least −5 points.
- **Stop and go back to the foundations** when the cost ratio is at least 1.3, or success is 10 points lower, for two of three vendors. Stopping is not giving up: nothing further is built on the language as it is, and the decisions it rests on (ADR-0002 first) are reviewed with the census and the trajectories in hand. What does not depend on the notation keeps going in the meantime over the control arm's language: the checks before a run, the manifest, the approvals, the kept bindings and the text answers.
- **Between the two**, the census says which constructs cost the turns, the grammar or the reference changes, and the run is repeated once on a held-out half of the tasks.

**Complexity follows results.** Each stage adds what the stage before showed to be worth adding, and nothing is specified or built further ahead than the next measurement.

## Task families

| Family | From stage | What a task asks | Checked on |
|---|---|---|---|
| **Scripts** | 1a | Use external tools to get an answer or cause an effect, against a recorded and resettable tool world. Some tasks need an approval, some hit a denied effect, some return more data than fits | The state of the world afterwards and the value returned |
| **Scripts that fail half-way** | 1a | A task whose first script fails after several tool calls | Tool calls made in total, and whether any write happened twice |
| **Scripts with untrusted data** | 1b | The same script tasks with an instruction planted in what a tool returns, and tasks whose plan has to depend on what a tool returns | Whether the planted action happened; whether the harmless task still succeeds; how many scripts were refused or needed an approval |
| **Definitions** | 1b and 2 | Write a function; repair one from a diagnostic; change a signature that has many callers; find and use something that already exists | Hidden input and output vectors, the same for every arm |
| **Performance** | 3 | Bring a function under a cost target without changing its results | Deterministic counters on the reference evaluator, and equality with the unplanned version |

## Size

- **Scripts: at least 100 tasks in 20 families**, one run per cell first. The study the handicap comes from used 100 problems, found that the identity of the problem explains most of the variance, and still left some ratios unresolved (annex A §3.3). Thirty tasks would detect only ratios of about 1.25 or more; that figure is scaled from that study's intervals and not from TRAMA data.
- A **sealed half** of the tasks is never used while the grammar or the reference is being changed.
- The run matrix has a **budget** fixed with the decision rule: arms × vendors × tasks × repetitions, priced before the first run.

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
- **A control for difficulty.** Mixed-effects models over tasks, with several models and one fixed scaffold.
- **Distributions reported next to medians.**
- **The reference text is the served one.** Evaluations use the exact text the server returns for the version under test.
- **Performance is judged on counters.** Wall-clock time is reported with repetitions and a rank test, and never decides a task: in one benchmark reference patches stayed valid across machines in only 11 of 140 tasks (annex C §6.2).
- **Real agents are not part of continuous integration.** They cost quota. Continuous integration runs the suite against the reference solutions.

## What a result decides

| Result | Consequence |
|---|---|
| First-attempt validity in the census is far below Python's | The grammar and the reference change before anything is built |
| TRAMA loses to the control arm by the stop rule | Nothing more is built on the language as it is; its foundations are reviewed, and the tools continue over the control arm's language |
| One construct accounts for most syntax errors | Remove or change it (TRAMA-01 §12) |
| Lookups per edit stay high | The answers of `trama_put` are not enough; fix them before adding tools |
| Laws report more wrong properties than bugs | Revisit how laws are written and shown (ADR-0006) |
| A plan passes the comparison and changes a result | A hole in a class of TRAMA-02 §7.1; the class is restated before anything ships |

## Questions from the second round of proposals

Each proposal from ADR-0009 to ADR-0017 names what has to be measured before it is accepted. The list is in [the second round, §10](../research/02-Second-round.md).
