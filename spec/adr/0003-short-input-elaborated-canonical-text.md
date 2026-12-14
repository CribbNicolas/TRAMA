# ADR-0003 — Short input, elaborated canonical text

Date: 2026-12-13 · Status: proposed · Decider: the creator · Based on: annex [A](../../docs/research/annexes/A-Languages-for-agents.md) §3.1 and §6.1.

## Context

Two things pull in opposite directions.

- **Writing.** Output tokens are the expensive ones, and an annotation the author gets wrong costs a whole round trip. Whatever the compiler can work out is cheaper left unwritten.
- **Reading.** Ronacher and MoonBit both argue for explicit signatures: with heavy inference a type is only knowable through a language server or a compile error, and agents and reviewers often read snippets with no tool running (annex A §2 and §3.1). The fifth principle of TRAMA-00 asks for one way to write each thing.

No surveyed project resolves this; each picks a side (annex A §6.1). Ronacher sketches the mechanism that does: a formatter that propagates effect markers into the text.

## Decision

**What the compiler can derive, the author may leave out, and the formatter writes it into the canonical text.**

1. The derived parts in v0.1 are the **return type** of a function, its **effect row**, and the **`try` marks** ([ADR-0005](0005-inferred-effects-and-pinned-tools.md)).
2. **Parameter types are always written by the author.** They are what makes inference local.
3. **Both forms are valid input.** An agent can edit canonical text it has read and send it back.
4. **What the formatter wrote is derived again; what an author wrote is checked.** Canonical text sent back with a return type, a row or a `try` that the previous version of the definition already had is not a claim: the body may have changed, and the derived parts follow it. A return type or a row that differs from the previous derived one is an assertion: a wrong return type is T3010 and an effect outside the row is T4001, each with a fix. `! {}` written by an author is kept by the formatter as a lasting bound. An unnecessary `try` is only a warning (T4004). A missing effect row never constrains.
5. **Stale derived text is repaired, never an error.** After a merge or a hand edit, `trama check --fix` derives everything again ([ADR-0001](0001-canonical-text-and-derived-graph.md)).
6. **The canonical text is what Git holds and what `trama_view` returns.** It is explicit and reads with no tool.
7. **The answer to `trama_put` echoes every elaborated signature**, so the author sees what was derived without another call.

## Alternatives rejected

- **Full signatures required on input.** Explicit everywhere, at the cost of tokens on every function and of iterations when one is wrong.
- **Inference with nothing written down.** Cheapest to write; the text cannot be read without the tool.
- **Optional annotations kept as the author wrote them.** Two styles in the same repository, and diffs that depend on who wrote the function.

## Consequences and risks

- There are two forms of input for one stored form. "One way" holds for what is stored and reviewed.
- A change in a function's body can change its written signature, and the diff shows it. For a return type that is desirable. For effects it means that adding an effect deep in the call graph rewrites the signature of every caller: the review is honest and can be noisy.
- Text sent back after an edit that changed the type is rejected with T3010 unless the old annotation was removed. The fix is `safe`.
- A bound that has to survive later edits, such as a function that must stay pure, cannot be expressed while everyone writes the short form. It is outside v0.1 (TRAMA-02 §10).
- The formatter needs the results of type and effect inference. It is part of `trama_put`, not a separate text tool.
