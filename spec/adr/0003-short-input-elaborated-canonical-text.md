# ADR-0003 — Short input, elaborated canonical text

Date: 2026-12-13 · Status: working assumption · Decider: the creator · Based on: annex [A](../../docs/research/annexes/A-Languages-for-agents.md) §3.1 and §6.1.

**To be revised.** The creator has decided that a named definition states its return type and that `try` marks are not kept in stored text. What remains of this record is that the effect row is derived and written by the formatter.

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
4. **Derived text is derived again; an author's claim has its own spelling.** A row or a `try` in the text is never a claim: the body may have changed, and the derived parts follow it. A written return type is an annotation the body is checked against (T3010, with a fix). A bound on effects that has to last is written `! only {…}`, and an effect outside it is T4001. An unnecessary `try` is only a warning (T4004). The meaning of a text never depends on the version before it.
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
- A bound that has to survive later edits, such as a function that must stay pure, needs the `only` spelling of decision 4, which the grammar does not have yet (TRAMA-01 §12).
- The formatter needs the results of type and effect inference. It is part of `trama_put`, not a separate text tool.
