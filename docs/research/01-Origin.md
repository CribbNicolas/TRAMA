# 01 — Origin of TRAMA

TRAMA started in December 2026 as a question from its creator: how feasible is a language made for an AI to write, as low-level and as cheap in tokens as possible. This document keeps the brief as it was given, what the research changed in it, and what the first sketch of an answer got wrong. It exists so that nobody has to ask twice why TRAMA is not what it first set out to be.

## The creator's brief

- A language of very low level, oriented to AI as far as possible, and very fast.
- Not necessarily lexical or readable for people: something a model can produce with few tokens.
- It lets the model iterate quickly.
- An improvement over what exists, and easy for a model to adopt.
- It comes with an MCP "Code Mode" in the style of Cloudflare's.
- It gives the model enough tools to produce highly optimised code.

Decided later by the creator: the name TRAMA; all documentation in English; a private repository first, public once there is something worth showing.

## What the research changed

| The brief | What v0.1 proposes | Why |
|---|---|---|
| Very low level | The model writes the plain version. The low level moves to a `plan`, a separate layer that cannot change a result ([ADR-0004](../../spec/adr/0004-value-semantics-and-plans.md)) | Lower-level code takes more tokens for the same work (C about 2.6 times Clojure on the same tasks, annex A §3.2). Zero tried the limit, programs as machine code, and its own runs had models 3.2 times slower per accepted edit in hex than in C (annex A §1.5) |
| Not lexical for people | Familiar ASCII syntax, and canonical text that people review in Git ([ADR-0001](../../spec/adr/0001-canonical-text-and-derived-graph.md), [ADR-0002](../../spec/adr/0002-familiar-single-pass-syntax.md)) | Glyphs split into several tokens each. Zero made a binary store canonical and re-admitted text four days later. Someone has to review what agents write |
| Few tokens | Cost per solved task, counted over the whole trajectory ([docs/eval](../eval/README.md)) | Final files are about the same size in every language. The extra cost of a less familiar one is repeated compile failures, identical re-emissions and polishing after success (annex A §3.3) |
| Fast iteration | Answers that are enough for the next step, fixes applied by handle, an explicit end to a change, no build step in the first executor ([ADR-0007](../../spec/adr/0007-fixed-stateless-mcp-surface.md), [ADR-0008](../../spec/adr/0008-implementation-and-back-end.md)) | The length of the reply mattered more than the level of the language in Zero's re-run, and lookup tools made edits to machine code slower (annex A §1.5) |
| A Code Mode like Cloudflare's | Five fixed tools; effects known before a script runs; external tools pinned by interface ([ADR-0005](../../spec/adr/0005-inferred-effects-and-pinned-tools.md)) | Today's Code Modes learn what a script touches when it reaches the call, and nothing in MCP pins a tool definition (annex B §1.4 and §4.3) |
| Tools for highly optimised code | Plans stated by class, and a `bench` that reports deterministic counters and the reason for each missed optimisation (TRAMA-02 §7, TRAMA-03 §3.5) | A condensed profile helped a model more than a timing, and the compiler's reason for a missed vectorisation turned failed attempts into successful ones (annex C §6) |

## What the first sketch got wrong

The first answer to the brief was written before the research. These are the points the annexes corrected:

1. **It described Zero as a working graph-first language.** By December 2026 Zero had abandoned that design; its history is now the main evidence for keeping text canonical (annex A §1.1).
2. **It put the program "in a graph, not in files".** The graph is the interface of agents; the source of truth is text in Git (ADR-0001).
3. **It left return types and effects out of the text.** Text that cannot be read without a tool is what Ronacher and MoonBit warn against. The formatter now writes what the compiler derives ([ADR-0003](../../spec/adr/0003-short-input-elaborated-canonical-text.md)).
4. **It let failures propagate with no trace in the text.** Every comparable language marks the call site. The mark is now `try`, placed by the formatter (ADR-0005).
5. **It promised that a plan "never changes the result", with no qualification.** That holds by construction for representation, under conditions for reordering, and not at all for a change of algorithm (annex C §8.1).
6. **It returned structured results next to a text line.** The protocol asks for the structure to be repeated as text, and a client that forwards both makes the model pay twice; results are now text only (ADR-0007).
7. **It assumed the server instructions could hold the whole reference.** Claude Code cuts them at 4,096 characters (annex B §3.6). The instructions hold the rules that differ from other languages, and the reference is a resource.
8. **It told the model to search before every call.** Every lookup is a round trip, and in Zero's runs lookup tools made edits slower (annex A §1.5). A wrong name answered with the closest matches costs that round trip only when the guess was wrong.

## Method

- Research first, a decision record for every decision, the specification before the code, golden tests for everything.
- Diagnostics with a stable code, an exact position and a fix with a stated applicability.
- A command line and an MCP server over one core, with nothing implemented twice.
- An evaluation suite whose checks look at the effect of an answer and never at its text.
- The annexes feed the ADRs; each ADR names the sections it rests on.

The method was first used in KEDO, an earlier language by the same creator. Nothing else is taken from that project: no code, and no evidence that is not also in the annexes here.
