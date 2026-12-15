# ADR-0002 — Familiar syntax that parses in one pass

Date: 2026-12-13 · Status: working assumption · Decider: the creator · Based on: annex [A](../../docs/research/annexes/A-Languages-for-agents.md) §2 and §3; annex [H](../../docs/research/annexes/H-Static-cost-targets-and-bootstrapping.md) §4; annex [D](../../docs/research/annexes/D-NERD-and-token-measurements.md) §4 and §8.

## Context

The first idea for TRAMA was a notation that did not have to be readable by people, as compact as possible in tokens. The evidence points the other way:

- **Glyphs cost more tokens, not fewer.** In a comparison over Rosetta Code tasks APL scored 110 tokens against 70 for J, an array language written in ASCII, because each glyph splits into several tokens (annex A §3.2).
- **The cost of an unfamiliar language is in the process.** Final files are about the same size across languages; the extra tokens go to code that does not compile, identical re-emissions and revisions after success (annex A §3.3).
- **The terse-syntax projects have no end-to-end data.** ilo reports micro-measurements; KARN's numbers come with no method (annex A §2).
- **Significant whitespace and long runs of closing parentheses** are the two syntax traits named as hard for models (annex A §3.1).
- **What models propose when asked** to design their own language is not evidence: two of them proposed S-expressions, against the tokenisation concern above (annex A §2).

## Decision

1. **ASCII only.** Keywords and operators come from the languages models know best, where the meaning is the same: `fn`, `match`, `=>`, `|>`, `if` and `else`, `for … in`.
2. **Indentation never means anything.** A line break ends a statement, and a short, fixed list of tokens continues a line (TRAMA-01 §3).
3. **Two kinds of delimiters, each with one separator.** `{ }` holds lines; `( )` and `[ ]` hold comma lists.
4. **Pipelines instead of nested calls.**
5. **One way to write each thing.** No ternary operator, no optional separators, no user-defined operators, and one signature per name.
6. **Records and variants are built the way they are declared.**
7. **Every construct starts with a keyword or with `name =`.** The grammar is parsed by recursive descent with Pratt parsing for expressions, two tokens of lookahead, two cover grammars and no backtracking (TRAMA-01 §11).

`tools/check_examples.py` is that parser, and every example in the repository goes through it.

**Scope.** "Familiar" does not mean "like one language". The creator has decided that the spelling of each construct is the best one that exists in any language, chosen by measurement: that it cannot silently mean something else, how reliably models write and read it, and what it costs in tokens (TRAMA-00, rule 4; a first table in `docs/research/data/tokens/SPELLINGS.md`). The grammar of today is the starting point of that work and is frozen until the first measurements have run.

## Alternatives rejected

- **A compact notation with glyphs or prefix operators.** See the context.
- **S-expressions.** Uniform to parse, and the closing-parenthesis problem at its worst.
- **Significant indentation.** Fewer tokens on paper; a documented failure class for models, and fragile under partial edits.
- **A strict subset of TypeScript or Rust.** It would keep the priors of models intact. It was set aside because the semantics TRAMA needs (no aliasing, inferred effects, plans) are not what that syntax means to a model, and code that looks like a known language but behaves slightly differently is where silent errors come from: in a language first released in 2024, most failures were syntax that mirrors another language (annex H §4.3). That argument is not a measurement, and the failures in that study were loud: invalid syntax, which a subset of a known language would remove. A checked subset was then examined in review and rejected for another reason: over TRAMA's meanings it accepts programs that run and differ from the language they look like ([ADR-0018](0018-one-notation-translated.md)). The evaluation compares TRAMA with real languages through one scaffold, and with the fast one written to a page of plain advice ([docs/eval](../../docs/eval/README.md)).

## Consequences and risks

- Most constructs read as something a model has seen. Three rules do not, and the server instructions state them first: the argument that starts with a dot, line continuation, and `var`.
- The grammar is small enough to state in one document and to check mechanically.
- Formatting is about a quarter of the input tokens in brace languages (annex A §3.2). Because indentation means nothing, the tools may serve text without it; that is left open in TRAMA-01 §12.
- The evaluation has to report syntax errors per construct, so that a rule models keep getting wrong is removed and not defended.
