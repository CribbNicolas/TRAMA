# ADR-0020 — A code-first tool surface

Date: 2026-12-14 · Status: accepted in direction by the creator; the design is open · Decider: the creator · Based on: the pillars of [TRAMA-00](../TRAMA-00-Principles-and-Scope.md) as the creator reads them; [TRAMA-03](../TRAMA-03-MCP-Surface.md); annex [B](../../docs/research/annexes/B-Code-Mode-MCP-and-sandboxed-execution.md) §1 and §2; annex [G](../../docs/research/annexes/G-Edits-context-and-code-actions.md); the reviews of rounds 3 and 5 (`docs/review/_records`).

## Context

- **The gain is in the input.** What leads the project is the cost of the correction loop: what is added to an agent's context at each iteration, and how many iterations there are. In a repository most of what an agent spends is spent reading: with mini-SWE-agent on SWE-bench Verified, operations that inspect files and directories took 76.1% of tokens for Claude Sonnet 4.5 and 67.5% for GLM-4.6 (Wang et al., *SWE-Pruner*, arXiv 2601.16746 v4, Fig. 2 and appendix A; VERIFIED, read at source in [T-007](../../docs/tasks/T-007-study-the-ceiling-of-reading-less.md)). The paper does not say whether it counts input, output or all tokens.
- **Most of that reading was not needed for the change.** On 100 public trajectories of Claude Opus 4.8 that resolved Python tasks, in two scaffolds, a surface that knew each change in advance would have shown a tenth or less of what was read. That surface would show the edited definitions in full, the signatures of what they name and the last test output. The median ceiling by token-turns is 89.1% and 93.2% (MEASURED, [annex K](../../docs/research/annexes/K-The-ceiling-of-reading-less.md)). It is a ceiling: an agent has to look before it knows where to look. Code viewed is the largest part of the reading. In one scaffold, a fifth is a file printed back after an edit and a fifth is text read again, which decision 3 below addresses. The lowest ceilings come from changes inside very large definitions.
- **Reading files to learn where to write is the expensive way.** An agent that opens files receives whole bodies it does not need, again and again.
- **A round trip costs more than almost anything it fetches**: each turn sends the conversation again (round 3 of review).
- **Code Modes showed the alternative for external tools**: the model writes a short piece of code against a typed interface, and only the result comes back (annex B §1).
- **TRAMA-03 already has four tools** for finding, viewing, changing and running definitions. They are fixed calls: a question that needs three of them is three round trips.
- **A language of its own can make such a surface exact**, which a tool over an existing language cannot promise: names are a closed world, there is no dynamic dispatch, a signature carries effects and failures, and canonical text means that an edit of a definition always applies.

## Decision

1. **The language ships with a surface through which an agent finds, reads and changes a program by writing code, and not by reading files.**
2. **One tool, and the same thing as a command.** The agent sends a short expression in TRAMA; the program itself is available to that expression as values: definitions, their signatures, who uses them, their laws.
3. **Answers are built for a model and bounded in size.** Signatures before bodies; what was already shown is answered as unchanged; a diagnostic names what was found, what was expected and the fix; a fix that is certain is applied and reported.
4. **The unit of change is a definition**, never a region of a file.
5. **The reference of the language is served through the same surface**, a piece at a time, so that the fixed cost in context is small.

A sketch of the kind of exchange meant, in a notation that is not decided:

```text
ask:    who calls shop.total, signatures only
answer: three definitions, one line each, with effects and failures
ask:    replace the body of shop.total with …; run its laws and those of its callers
answer: saved; 4 laws pass; shop.receipt changed its row: + clock
```

**How much of stage 1** (decided by the creator, after [annex K](../../docs/research/annexes/K-The-ceiling-of-reading-less.md)):
- The surface is the main work of stage 1.
- It comes after the tree and the resolution of names, which its answers need. The card comes after the checker, which infers the effects and failures it shows (decided by the creator after the review of the whole project).
- The smallest surface comes first (search, the card, reading a definition), and it is measured before it grows.
- Annex K's figure is a ceiling: it decides where the effort goes and promises no saving.

## Open

- **The interface itself**: the names and types of what an expression can ask of the program; whether the four tools of TRAMA-03 become functions of it.
- **What a definition shows so that its body is not opened**: the card raised in review (signature, effects, failures, its laws as written, one filled example, a hash of that interface apart from the hash of the body). Laws in full cost more than they save on the examples: over their five functions such cards take 12% more tokens than the definitions, and with the laws listed by name 48% fewer ([round 12](../../research/claude/round-12.md), MEASURED; a small set). Names against full text is to be measured.
- **Where the program lives while it is being changed**: the store and the working tree (TRAMA-02 §1).
- **Prior work to read before designing**: code execution against tool interfaces (annex B), interfaces built for agents and edit formats (annex G), language servers, query languages over code, image-based environments in which code is browsed by definition. None of it has been read for this purpose yet.

## Consequences and risks

- **The benefit shows in a repository, not on a small task**, so it is measured there: tokens read per change.
- **Such a surface can be built over any language.** What TRAMA adds is exactness; whether that is worth a language is what stage 2 measures.
- **It is the part that was cut for size in review** and it comes back to the front. It has to stay small: one tool.
- **The closed world of names still holds for programs.** The values that describe the program exist in a tool session only; a program cannot inspect itself at run time.
