# ADR-0019 — Updating in place, and ownership decided at translation

Date: 2026-12-14 · Status: proposed · Decider: the creator · Based on: the pillars of [TRAMA-00](../TRAMA-00-Principles-and-Scope.md); [ADR-0004](0004-value-semantics-and-plans.md); annex [C](../../docs/research/annexes/C-Performance-without-low-level-authoring.md) §1; the reviews of round 4 (`docs/review/_records/round-4`: sixteen tasks written three times; four examples translated by hand to Rust and C).

## Context

[ADR-0004](0004-value-semantics-and-plans.md) gives values without identity, implemented by counted references with reuse where a value is not shared, and leaves speed to plans in the last stage. Three independent reviews of round 4 met the same wall from three sides.

- **Tokens.** The only way to change part of a value is to rebuild it and bind it again. `out = push(out, x)` is 7 tokens where `out.push(x)` is 4, and it appeared 18 times in sixteen small tasks. `ledger with (balances: put(ledger.balances, account, deposit))` is 16 tokens. A function that updates a table has to take it and return it, so memoised recursion and traversals thread state by hand.
- **Speed.** The same forms copy. A map that is still live when `put` is called is copied whole; a list that is held twice when `push` runs is copied on every push, which turns a linear loop quadratic, silently. Measured on a list updated in a loop: counting every use, about 6,000 times slower than code written directly in the target; with moves at the last read and borrowed read-only parameters, 1.1 times.
- **Detection.** The tools that would show a copy (`inplace`, counters) are in the last stage, and the first stage judges speed.
- **What the research at hand covered.** The reuse analyses ADR-0004 rests on were developed for tree-shaped data in functional languages. Flat lists and maps updated through a variable are the common case in what models write, and languages that keep value semantics for them (annex C §1.5) do it with ownership decided at compile time and a parameter that is updated in place.

## Decision

1. **A parameter can be declared as updated in place.** `fn deposit(var ledger: Ledger, account: Id, amount: Nat)` receives exclusive access for the call; the caller's variable holds the result afterwards. Such a parameter cannot be stored, captured or returned, and two arguments of one call cannot overlap. The meaning is still that of values: the call is the same as taking the value and binding the result back.
2. **Statements that update a path.** On a `var` or a `var` parameter, `ledger.balances[account] = amount` and `out.push(x)` update in place. `x.f(a)` as a statement on a `var` means `x = f(x, a)` for a function whose first parameter is `var`.
3. **Ownership is decided by the translator, not counted at run time**: a value moves at its last read; a parameter that is only read is borrowed; a test for sharing, where one is still needed, is made once outside a loop. Counts remain only for text and for recursive sum types.
4. **Every copy that remains is reported when a definition is saved**, with the later read that forces it: `copies items (read again at 7:20)`. A program that copies in a loop is known before it runs.
5. **The direct forms stay legal.** `xs = push(xs, x)` means what it meant. The formatter does not rewrite one into the other.

## Spec changes if accepted

- TRAMA-01: `var` on a parameter; assignment to a path; a call as a statement on a `var`. These are changes to a frozen grammar and wait for the census, which measures both forms.
- TRAMA-02 §8: ownership rules in place of counted references; the report of copies.
- [ADR-0004](0004-value-semantics-and-plans.md): decision 1 becomes "values, with ownership decided at translation"; `inplace` as a directive is no longer needed.
- TRAMA-03: the line of copies in the answer of a save and of a run.

## Alternatives rejected

- **Reuse analysis alone, with pure functions as the only form.** One calling form is simpler. It leaves the token cost where it is and makes the speed of a program depend on an analysis the author cannot see.
- **References or borrowing in the surface.** They give the same speed and bring back what the language exists to spare the model: lifetimes, aliasing, and the mistakes that come with both.
- **A collector.** It removes the copies and the determinism of memory use with them.

## Consequences and risks

- **Two ways to write an update**, against the priority of one way to do each thing. The census decides whether both are needed.
- **Exclusivity has to be checked**, which is a new class of diagnostic and a new way for a first attempt to fail.
- **It makes Rust the natural target**: an in-place parameter is a mutable borrow, and the target's own checker then verifies the translator's ownership analysis.
- **Pipelines over records still cost more than direct code** when a group is built only to be summed (3.3 to 3.6 times in the hand translation, 1.8 with fused stages). A library function that aggregates by key without building groups is the cheaper answer there.

## Prior work, and what is added here

- Mutable value semantics with in-place parameters: Swift's `inout`, Hylo, and the ownership analyses of Lobster, Nim and Mojo (annex C §1.5; the last three as cited by a reviewer and not yet read at source here).
- Added: the choice argued from what a model writes and what it costs in tokens, with a report of every remaining copy as part of the answer.
