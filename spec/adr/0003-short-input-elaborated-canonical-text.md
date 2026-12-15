# ADR-0003 — A derived effect row, written by the formatter

Date: 2026-12-13, revised 2026-12-15 · Status: working assumption · Decider: the creator · Based on: annex [A](../../docs/research/annexes/A-Languages-for-agents.md) §3.1 and §6.1; the creator's decisions on syntax ([TRAMA-00, "Decisions"](../TRAMA-00-Principles-and-Scope.md), row "Syntax").

This record first said that whatever the compiler can derive, the author may leave out: the return type, the effect row and the `try` marks. The creator has since decided two of the three the other way, and this text keeps what remains: **the effect row is derived, and the formatter writes it into the canonical text.**

## Context

Two things pull in opposite directions.

- **Writing.** Output tokens are the expensive ones, and an annotation the author gets wrong costs a whole round trip. Whatever the compiler can work out is cheaper left unwritten.
- **Reading.** Ronacher and MoonBit both argue for explicit signatures: with heavy inference a type is only knowable through a language server or a compile error, and agents and reviewers often read snippets with no tool running (annex A §2 and §3.1). The fifth principle of TRAMA-00 asks for one way to write each thing.

No surveyed project resolves this; each picks a side (annex A §6.1). Ronacher sketches the mechanism that does: a formatter that propagates effect markers into the text.

## The two decisions that replaced the rest

- **The return type is written by the author** on every `fn`, and the body is checked against it (TRAMA-01 §4 and §12, item 23). A derived return type that becomes the author's claim only repeats the body, mistakes included; a written one is an independent claim for the checker, for a few tokens. A missing one is T1016, whose fix writes the type of the body when the checker can find it, so forgetting it costs one answer.
- **No `try` in stored text** (TRAMA-01 §10 and §12, item 2). The row in a signature shows how far a failure reaches; a mark per statement does not say which call in it can fail, and removing one `catch` by hand in review rewrote six derived lines. A `try` written on input by habit is accepted, means nothing, and is dropped.

## Decision

1. **The effect row of a function is derived**, and the formatter writes it in the canonical text when it is not empty ([ADR-0005](0005-inferred-effects-and-pinned-tools.md)).
2. **Parameter types and the return type are always written by the author.** They are what makes inference local.
3. **Text with or without the row is valid input.** An agent can edit canonical text it has read and send it back.
4. **Derived text is derived again; an author's claim has its own spelling.** A row in the text is never a claim: the body may have changed, and the row follows it. A bound on effects that has to last is written `! only {…}`, and an effect outside it is T4001. The meaning of a text never depends on the version before it.
5. **A stale row is repaired, never an error.** After a merge or a hand edit, `trama check --fix` derives it again ([ADR-0001](0001-canonical-text-and-derived-graph.md)).
6. **The canonical text is what Git holds and what `trama_view` returns.** It is explicit and reads with no tool.
7. **The answer to `trama_put` echoes every signature with its row**, so the author sees what was derived without another call.

## Alternatives rejected

- **The row required on input.** Explicit everywhere, at the cost of tokens on every function, and of an iteration each time an effect deep in the call graph changes.
- **Inference with nothing written down.** Cheapest to write; the text cannot be read without the tool.
- **Optional annotations kept as the author wrote them.** Two styles in the same repository, and diffs that depend on who wrote the function.

## Consequences and risks

- There are two forms of input for one stored form, and they differ only in the row. "One way" holds for what is stored and reviewed.
- Adding an effect deep in the call graph rewrites the row of every caller: the review is honest and can be noisy.
- A return type that no longer fits the body is T3010, with a fix that a person or an agent applies; no tool rewrites it unasked.
- A bound that has to survive later edits, such as a function that must stay pure, needs the `only` spelling of decision 4, which the grammar does not have yet (TRAMA-01 §12).
- The formatter needs the results of effect inference. It is part of `trama_put`, not a separate text tool.
