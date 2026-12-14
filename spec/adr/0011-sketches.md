# ADR-0011 — Sketches: definitions saved with holes, and fits found by search

Date: 2026-12-14 · Status: proposed · Decider: the creator · Based on: annex [F](../../docs/research/annexes/F-Tests-holes-and-constraints.md) §5, §7, §8.4 and §8.5; annex [A](../../docs/research/annexes/A-Languages-for-agents.md) §5.

## Context

In v0.1 a definition with a hole is never saved: the answer gives the type expected at the hole and up to six definitions that fit ([ADR-0007](0007-fixed-stateless-mcp-surface.md) decision 8). That serves one hole in one call. It does not let an agent fix the shape of a piece of work first (types, signatures, laws) and fill the bodies afterwards.

- **Holes as context work.** Given the expected type at a hole and its type definitions, adding the signatures in scope multiplied the tests a model's completion passed by about 3 in a language it had seen little of and by 1.5 in TypeScript; two rounds of compiler errors multiplied them by about 2 and 1.2 (annex F §5.2; five small programs).
- **Programs with holes can run.** Hazel evaluates around holes and keeps the closure of each one; GHC can defer a hole to run time (annex F §5.1).
- **Tests supplied before the code raise pass rates**: 69.67% to 82.45% on one benchmark with the same model (annex F §2.4).
- **Search by type answers small holes fast.** Straight-line compositions of three to seven calls over hundreds of components are found in seconds, and one test usually separates the candidates. Lambdas are out of reach, and in one system 37% of type-correct results were judged interesting (annex F §7).
- **Parallel work on separate pieces is not a reliable gain.** Agents that coordinate only through recorded interfaces and tests gained 28.2% in pass rate in one study; in another, parallel subagents added 1 to 5 points at up to 3.8 times the cost (annex F §5.4).

One problem is specific to TRAMA: the return type and the effect row are derived from the body ([ADR-0003](0003-short-input-elaborated-canonical-text.md)), and a body with a hole has no derivable effects. Its callers' rows, and the policy check before a run ([ADR-0005](0005-inferred-effects-and-pinned-tools.md)), would be undefined.

## Decision

1. **A definition with holes is saved when its return type and effect row are written.** They are bounds: a filling that returns another type or needs an effect outside the row is refused (T3010, T4001). Callers check against the written signature.
2. **Every signature line of a sketch says `holes n`.** A law that reaches a hole is `pending`, not failed, and `all laws pass` is not printed while anything a law depends on is open.
3. **A hole reached at run time stops the run** with the name of the hole, its expected type and the values in scope, each cut to a line. Those values are an example of what the hole must compute.
4. **`trama_find` with kind `hole` lists open holes** with their expected types. Each is a task with a contract: a type, an effect bound, and the laws that wait on it.
5. **The fits offered at a hole include shallow compositions**: one function applied to new holes, or a chain of two stages. Every argument in scope that the type requires is used; candidates that agree on the inputs of the pending laws are merged; the order is laws passed, then size; the search has a fixed step budget and the answer keeps its limit of six. A lambda stays a hole.
6. **Who fills holes, and with how many agents, is the host's choice.** The graph gives the guards (signatures as commitments, laws as tests, `base` between writers) and makes no claim that parallel filling pays.

```text
saved billing.remind : ([Invoice], Date) -> [Reminder] ! {mail.send, fail ToolError}  holes 2  @5e0c
  ?overdue : [Invoice]       fits: shop.overdue(invoices, today), invoices |> filter(?)
  ?message : (Invoice) -> Str  no fit
laws 0 ran, 2 pending
2 holes open
```

## Spec changes if accepted

- TRAMA-01 §10: holes in saved text; a sketch must write its return type and effect row. TRAMA-02 §1 and §6: the state of a sketch, pending laws.
- TRAMA-03 §3.1: kind `hole`. §3.3: the `holes` count, the closing line. §3.4: the report of a hole reached at run time. §4.2: its code.
- ADR-0003: the one case where the derived parts of a signature are required on input. ADR-0007 decision 8: fits by shallow search.

## Alternatives rejected

- **Saving a sketch with derived effects.** There is nothing to derive them from.
- **Running around holes**, as Hazel does. It needs partial values in every operation of the executor; stopping with the values in scope gives the model the same example for less.
- **A synthesiser that fills holes by itself.** Pipelines need lambdas, which these systems handle worst and models handle well (annex F §7); no study compares one with a current frontier model on such holes.
- **A built-in scheduler for several agents.** The evidence is mixed, and cost per solved task is the first priority.

## Consequences and risks

- **A sketch is the one place where an author writes a return type and an effect row.** It is a second way to write a signature, which ADR-0003 avoided.
- **An open hole spreads `pending`** to every law above it, and an agent can leave holes behind. `trama report` lists them ([ADR-0012](0012-rewrites-and-behaviour-reports.md)).
- **Search costs time on a save.** It is budgeted, and its results are cached by the hash of the sketch.
- **Fits ranked by laws need laws that exist before the body** and that do not discard their inputs.

## Prior work, and what is added here

- Typed holes with live evaluation and as context for a model: Hazel (Omar et al., 2018; Blinn et al., 2024), GHC's typed holes and hole fits (annex F §5, annex A §5).
- Synthesis from types and examples: SyPet, Hoogle+ and its engine, Myth, λ², Synquid (annex F §7).
- Decomposition into described functions with tests: Parsel; coordination through artifacts (annex F §5.4).
- Added: a saved sketch whose written effect row is a bound that the policy can check before any body exists.
