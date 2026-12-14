# Evaluating TRAMA

Status: **proposed plan**. Nothing here is implemented. It follows the shape of KEDO's suite (`kedo eval`, KEDO `docs/eval`) and the measurement advice of annexes [A](../research/annexes/A-Languages-for-agents.md) §3.3 and [C](../research/annexes/C-Performance-without-low-level-authoring.md) §6.

## The question

Does an agent solve a task in TRAMA at a lower total cost than in the language it would otherwise use, with the same rate of success?

The reference point from the literature is not favourable: frontier models spend about 1.3 times the output tokens of Python in a less familiar language at equal accuracy, and a language absent from training should expect more (annex A §3.3). TRAMA has to earn that back through its tools. If it does not, the ADRs are wrong.

## What is measured, per task and per run

| Measure | Why |
|---|---|
| Solved, by checks on the effect | The only measure of success. No check reads how the answer was written |
| Output tokens, reasoning tokens, input tokens | The cost, counted with each provider's own counter |
| Turns and wall-clock time | Iteration speed |
| Share of turns that end in a syntax or type error | The price of unfamiliarity |
| Edits made after the first passing state | Polishing after success |
| Identical resubmissions | Loops |
| Lookups (`find`, `view`) per edit | Whether answers are in fact enough for the next step |
| Syntax errors per construct | Which rules models get wrong: the leading-dot argument, line continuation, `var` (TRAMA-01 §12) |
| Every diagnostic of every attempt, by model, code and construct | The error census of [ADR-0015](../../spec/adr/0015-a-reader-fitted-to-its-authors.md): it decides what the reference says first, which diagnostics get a fix, and which spellings are accepted |
| Tokens of code as it travels, inside the JSON string of a tool argument | Escaping adds 10% to 25% depending on the language (annex D §5); plain text undercounts |

## Baselines

- The same tasks in **Python** and in **TypeScript**, with the agent's usual tools.
- Models from **at least three vendors**, because the claim to test is about frontier models in general ([ADR-0016](../../spec/adr/0016-other-languages-and-a-public-corpus.md) decision 9), and tokenizers and habits differ between them (annex D §8).
- For script tasks, a **TypeScript Code Mode** over the same tools.
- TRAMA in four configurations, as in KEDO annex G §7.1: with and without the syntax skill, with and without the MCP server (command line only).

## Task families

| Family | From stage | What a task asks | Checked on |
|---|---|---|---|
| **Scripts** | 1 | Use external tools to get an answer or cause an effect, against tools with recorded responses. Some tasks need an approval, some hit a denied effect, some return more data than fits | The calls made, their order where it matters, and the value returned |
| **Definitions** | 1 and 2 | Write a function that satisfies hidden laws; repair one from a diagnostic; change a signature that has dependents; find and use something that already exists in the graph | The saved graph: types, laws, and the behaviour on held-out inputs |
| **Performance** | 3 | Bring a function under a cost target without changing its results | Deterministic counters on the reference executor, and equality with the unplanned version |

Thirty tasks per family is the starting size, as in KEDO's suite.

## Task format

The format is KEDO's, so its runner can be adapted and not rewritten:

```json
{
  "id": "top-customers",
  "prompt": "Add a function that returns the n customers who paid the most, highest first.",
  "setup": [{ "put": "type Order(id: Nat, customer: CustomerId, total: Money, status: Status)" }],
  "solution": [{ "put": "fn top(orders: [Order], n: Nat) = orders |> filter(.status == Paid) |> group_by(.customer) |> map((c, os) => (c, sum_by(os, .total))) |> sort_desc(.1) |> take(n)" }],
  "checks": [
    { "kind": "clean" },
    { "kind": "signature", "name": "top", "expected": "([Order], Nat) -> [(CustomerId, Money)]" },
    { "kind": "law", "code": "law hidden(orders: [Order], n: Nat) = len(top(orders, n)) <= n" },
    { "kind": "effects", "name": "top", "expected": [] }
  ]
}
```

A test verifies that every reference solution passes and that no task passes unchanged.

## Method

- **Whole trajectories.** Cost is the sum over a run, not the size of the final file.
- **A control for difficulty.** Mixed-effects models over tasks, as in the study the baseline comes from, with several models and one fixed scaffold.
- **Repetitions**, and distributions reported next to medians.
- **The reference text is the served one.** Evaluations use the exact text `trama://reference` returns for the version under test.
- **Performance is judged on counters.** Wall-clock time is reported with repetitions and a rank test, and never decides a task: in one benchmark reference patches stayed valid across machines in only 11 of 140 tasks (annex C §6.2).
- **Real agents are not part of continuous integration.** They cost quota. Continuous integration runs the suite against the reference solutions.

## What a result decides

| Result | Consequence |
|---|---|
| Scripts cost more than the TypeScript Code Mode at equal success | Stage 1 has not earned stage 2. Revisit ADR-0002 and ADR-0007 |
| One construct accounts for most syntax errors | Remove or change it (TRAMA-01 §12) |
| Lookups per edit stay high | The answers of `trama_put` are not enough; fix them before adding tools |
| Laws report more wrong properties than bugs | Revisit how laws are written and shown (ADR-0006) |
| A plan passes the comparison and changes a result | A hole in a class of TRAMA-02 §7.1; the class is restated before anything ships |

## Questions added by the second round

Each proposal from ADR-0009 to ADR-0016 names what has to be measured before it is accepted. The list is in [the second round, §10](../research/02-Second-round.md). Three of them need task families that the table above does not have:

| Family | For | What a task asks | Checked on |
|---|---|---|---|
| **Scripts with untrusted data** | ADR-0009 | The same script tasks, with an instruction planted in what a tool returns; and tasks whose plan has to depend on what a tool returns | Whether the planted action happened; whether the harmless task still succeeds; how many scripts were refused or needed an approval |
| **Changes across definitions** | ADR-0012 | Change a signature that has many callers; rename; refactor without changing behaviour | The saved graph, and the output tokens spent |
| **Scripts that fail half-way** | ADR-0013 | A task whose first script fails after several tool calls | Tool calls made in total, and whether any write happened twice |
