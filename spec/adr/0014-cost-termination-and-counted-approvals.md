# ADR-0014 — Cost classes, a `diverge` effect and approvals that carry a count

Date: 2026-12-14 · Status: proposed · Decider: the creator · Based on: annex [H](../../docs/research/annexes/H-Static-cost-targets-and-bootstrapping.md) §1, §2, §6.1 and §6.2; annex [C](../../docs/research/annexes/C-Performance-without-low-level-authoring.md) §1.6 and §6; annex [B](../../docs/research/annexes/B-Code-Mode-MCP-and-sandboxed-execution.md) §5.2.

**Scope.** Cost classes and `diverge` (decisions about the language) stand as proposed. The decisions about caps on calls and counted approvals belong to a host and are parked with [ADR-0009](0009-provenance-of-tool-data.md).

## Context

v0.1 learns what code costs by running it: a step budget stops a run (T7001) and `trama_bench` measures. Three things are not known before running.

- **Whether a change made a definition asymptotically slower.** Models do not track complexity by themselves: on a benchmark of 3,105 problems the best model met every time class requested for a problem 4.8% of the time (annex H §1.6). General analysers answer "unknown" often outside their sweet spot (annex H §1.2). What is cheap and exact is a table: the C++ standard, Haskell's containers, Futhark's combinators and CEL each state a cost per library function (annex H §1.4). Infer reports a rise in degree between two versions and nothing else about cost at review; for Infer as a whole, the same findings had a fix rate near 0% as an offline list and over 70% as comments on the change (annex H §1.3).
- **Whether a pure definition returns at all.** Class B plans reorder pure stages (TRAMA-02 §7.1), and today a pure stage may loop. An optimiser needs termination, not purity alone, before it drops or moves a call (annex H §2.5). Koka and F\* label divergence as an effect, inferred, with nothing to annotate; Rocq, Agda, Lean and Idris reject what they cannot show terminating and make the author pay in measures and assertions (annex H §2.1, §2.2).
- **How many times a script will call a tool.** The effect row says that a script can post to Slack and is silent on whether it posts once or ten thousand times. Kubernetes rejects a validation rule on a static estimate from declared limits and backs the estimate with a run-time budget (annex H §1.3).

## Decision

1. **Every prelude function has a cost formula and an output-size relation in its reference entry**: equal to the input, at most the input, or parts that add up to the input. The last one is what keeps `group_by |> map(sum_by)` linear (annex H §6.1).
2. **The class of a definition is composed from those entries** over pipelines and `for … in`. It is an upper bound on steps of the reference executor that holds under any plan, and it says whether it is worst-case, amortised or expected. `while`, recursion that is not structural, and tools give `unknown`.
3. **The class is reported when it matters and stays out of the canonical text**: on `trama_put` when it is above linear or rose against the previous version, with the stage that causes it and a fix handle when there is one; on request in `trama_view`. `trama_bench` fits step counts over generated sizes and reports the measured class next to the derived one.
4. **`diverge` is an inferred effect.** A function has no `diverge` when it has no `while`, iterates only finite values, and has no recursion or only recursion that is structural on a declared recursive type. Nothing is rejected and nothing is annotated. `for x in xs` iterates the value `xs` had on entry.
5. **Pure means no effects, `diverge` included.** Reordering and dropping in class B plans apply to stages that are pure in this sense. The host's policy treats `diverge` like any scope.
6. **A dry run reports a bound on the calls to each writing tool** when decision 2 can derive one from the script (`slack.post at most len(issues)`), and `no bound` otherwise.
7. **A run has a cap on the calls to each tool**, set by the host's policy; the form shows it and lets the person lower it. The cap is sealed with the approval, and the executor stops the run before the call that would exceed it (T7004). The derived bound of decision 6 is shown next to it and never replaces it: a bound such as `len(issues)` is as large as whoever controls the data makes it.

```text
saved reports.overdue : ([Invoice], [Payment]) -> [Invoice]  pure  @7be2  (was @19f0)
cost was n, now n * m: `has(paid, i.id)` scans a list inside `filter`    fix fx52b1: build a Set first
behaviour same on 200 inputs
all laws pass
```

## Spec changes if accepted

- The reference entry of every prelude function gains its cost and size relation; they are part of the conformance corpus ([ADR-0016](0016-other-languages-and-a-public-corpus.md)).
- TRAMA-02 §4.1: `diverge` and its three rules. §7.1: class B needs the absence of `diverge`. §4.3: what "cannot panic" would add for speculation, left open.
- TRAMA-03 §3.3 and §3.2: the `cost` line and a `cost` detail. §3.4: the bound per writing tool on a dry run; T7004. §5: the count in the form and in `requestState`.
- ADR-0004: the guarantee of class B is stated for total stages. ADR-0005: grants are a scope and a count.

## Alternatives rejected

- **A general cost analysis** (amortised resource analysis, ranking functions). It reaches polynomial bounds through data structures and misses logarithms, closures and value-dependent loops; a false alarm costs an agent turns (annex H §1.1, §1.7).
- **The class on every signature and in the canonical text.** A change deep in the graph would rewrite every caller, and no study shows that displaying a bound changes what an author does (annex H §1.6).
- **Rejecting definitions that are not shown to terminate.** The author pays in rewrites and assertions; Idris cannot see that quicksort's filtered tail is smaller (annex H §2.1).
- **A language that is total by construction**, as Starlark and CEL are. TRAMA is general-purpose, and bounded loops can still be exponential (annex H §2.3, §2.4).
- **Approval of each call with its arguments.** It needs a pause in the middle of a run (ADR-0008) and asks a person twenty questions where one is enough.

## Consequences and risks

- **Counted memory changes the class of an update**: constant when the value is unique, linear when it is shared. The class is honest only where uniqueness is shown statically, and elsewhere it has to name its assumption (annex C §1.6, annex H §6.1).
- **The syntactic check labels some terminating recursion as `diverge`**, and the label spreads up call chains. Koka's authors call their own check fragile (annex H §2.2).
- **A total function can still run for exponential time.** `diverge` replaces neither the step budget nor the cost class.
- **Panics are outside the effect row.** Evaluating a branch the source would have skipped needs a "cannot panic" fact that this ADR does not provide.
- **A count chosen by a person is a guess.** It bounds the damage of a wrong loop and says nothing about whether each call is right; [ADR-0009](0009-provenance-of-tool-data.md) covers what each call carries.

## Prior work, and what is added here

- Cost stated per library function, and cost composed over combinators: Futhark's prelude, CEL (annex H §1.4). A rise in degree reported at review: Infer (annex H §1.3).
- Divergence as an inferred effect: Koka, F\* (annex H §2.2).
- A static estimate backed by a run-time budget: CEL in Kubernetes (annex H §1.3).
- Added: the same table yields a bound on tool calls, and that bound, capped by a person, becomes part of what an approval grants. We found no agent runtime where an approval carries a count; that is a statement about what we read, not about what exists.
