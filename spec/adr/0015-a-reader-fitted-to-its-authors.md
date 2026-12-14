# ADR-0015 — A reader fitted to its authors: an error census, accepted spellings and tokenizer-neutral lexemes

Date: 2026-12-14 · Status: proposed · Decider: the creator · Based on: annex [H](../../docs/research/annexes/H-Static-cost-targets-and-bootstrapping.md) §4; annex [F](../../docs/research/annexes/F-Tests-holes-and-constraints.md) §6, §8.6 and §8.7; annex [D](../../docs/research/annexes/D-NERD-and-token-measurements.md) §4, §8 and §11; annex [A](../../docs/research/annexes/A-Languages-for-agents.md) §3.3 and §3.4; [second round](../../docs/research/02-Second-round.md) §6.

## Context

[ADR-0002](0002-familiar-single-pass-syntax.md) chose a syntax that models already know in pieces. That choice has a cost that can now be named.

- **In a language a model has not seen, the dominant failure is syntax borrowed from languages it has.** On a language first released in 2024, six models wrote 248 tasks unaided: five passed under 7%, and 83.9% of the failures on description-to-code were invalid syntax that mirrors another language. A syntax reference of 2,146 tokens took one model from 4.8% to 50.4%; retrieval over code or documentation did worse (annex H §4.3). An earlier benchmark across 18 languages found the commonest static error to be an identifier borrowed from elsewhere (annex H §4.1).
- **In a language a model knows, syntax is the small part.** For TypeScript, syntax errors are about 6% of compile errors and the rest fail type checks (annex F §6.1).
- **A grammar mask is not available where TRAMA runs.** One vendor accepts a grammar for raw tool input; the others accept a JSON Schema only; an MCP tool carries a JSON Schema and nothing else, and code travels as a string (annex F §6.2). A mask can also turn a visible error with a fix into a valid program that means something else (annex F §8.6).
- **Tolerance has a known failure.** RFC 9413 describes the hazards of applying the robustness principle too broadly, and its alternative is active maintenance: repair the specification and the implementations instead of tolerating a deviation in silence (Thomson and Schinazi, 2023). ADR-0002 already warns that syntax which looks familiar and behaves differently produces silent errors.
- **Lexemes do not cost the same in every tokenizer.** Symbols for operators are one token in the three tokenizers measured; a name with an underscore is two or three; `|>` is one or two (annex D §4, §8).

TRAMA's reference is about 2,600 tokens (TRAMA-03 §2), the size of the one that worked in the study above, and its canonical text is already produced by a formatter ([ADR-0003](0003-short-input-elaborated-canonical-text.md)).

## Decision

1. **The evaluation keeps an error census**: every diagnostic of every attempt, by model, by code and by the construct that caused it. It is published with each version of the language. Its first run needs nothing but the parser that exists today (stage 0.5, [docs/eval](../../docs/eval/README.md)).
2. **A construct that appears in the census above a stated share of first attempts gets one of three answers**, chosen in the ADR that handles it: a line in the reference, a diagnostic that names the TRAMA form and carries a fix that can be applied without review, or an accepted spelling.
3. **An accepted spelling is in the grammar.** TRAMA-01 lists each one with the language it comes from. The reader accepts it, the formatter writes the canonical form, and the answer names the rewrite. Stored text has one spelling.
   - **Diagnostics for foreign forms do not wait for the census.** The forms already known to be rejected, or to parse with another meaning, are in `docs/research/data/census`; each gets a code that names the TRAMA form and carries a fix, and a form that parses with another meaning becomes an error.
   - A diagnostic for a known foreign form carries the paragraph of the reference for that construct.
4. **A spelling is admitted only if it has exactly the canonical meaning**, leaves the grammar single-pass, and changes the parse of no valid program. A form that means something else in the language it comes from is never accepted; it gets a diagnostic.
5. **Accepted spellings are counted.** One that a model uses more often than the canonical form is a candidate to become the canonical form.
6. **The prelude is named by its authors.** Its names and the order of its arguments are taken from what models write unprompted in the census, and its signatures are in the reference. Between two names that models write equally often, the one that is a single token in every tokenizer of the measurement set wins; a token is never bought with a round trip.
7. **The reference has a token budget and is decided by the census**: what it says first is what models get wrong most.
8. **The grammar is published in the formats constrained decoding accepts only as a by-product**: generated from the tables behind the reference, checked against every example, never written by hand, and tried as one arm of the evaluation.
9. **The JSON envelope of the tools stays within what strict schemas accept.** `trama_put.base` becomes a list of name and hash pairs.

## Spec changes if accepted

- TRAMA-01: a table of accepted spellings, empty until the census fills it; §12 items 3, 4, 8, 9 and 10 are decided by this procedure. `spec/mcp/tools.json`: `base` as a list.
- `docs/eval`: the census, its format and its threshold; an arm with a grammar mask where a vendor offers one.
- `tools/check_repo.py`: the lexeme check of decision 6 over the keyword and prelude lists.
- ADR-0002: its rule against familiar forms with another meaning becomes decision 4. ADR-0003: accepted spellings join the short input.

## Alternatives rejected

- **A strict reader and good diagnostics only.** Each predictable misspelling costs a round trip. Compiler feedback is worth more where the language is unfamiliar: two rounds of errors multiplied tests passed by about 2 in a language the model knew little and by 1.2 in one it knew (annex F §5.2).
- **Accepting whatever parses to something.** That is the tolerance that ends in two readings of one text.
- **Relying on a grammar mask.** It is not reachable through MCP, it sees no name or type, and it hides the error counts this ADR depends on (annex F §8.6). A mask built from the canonical grammar would also forbid the accepted spellings.
- **Tuning lexemes to one vendor's tokenizer.** The counts differ, and no count measured so far is for a current Claude model (annex D §10).
- **Waiting for training data.** For large models a reference in context did better than fine-tuning in the studies found (annex H §4.3).

## Consequences and risks

- **No source measures a tolerant reader for models** (annex F §8.7). The decision rests on adjacent evidence and has to be measured here.
- **Every accepted spelling is grammar to maintain**, and the list can only grow unless decision 5 is applied.
- **A model that is never corrected keeps the habit.** The answer names the rewrite for that reason, at a few tokens each time.
- **The census needs runs across vendors** before it means anything. Its first form needs only a parser; errors of type need the checker.
- **A parse is not a type check.** The first census counts syntax only.

## Prior work, and what is added here

- Evidence that foreign syntax dominates failures in an unseen language, and that a short reference repairs much of it: Cheng et al. (2026) (annex H §4.3); MultiPL-E (annex H §4.1).
- Compilers that recognise a foreign construct and name the local one are common practice; formatters that write one canonical form are older.
- The case against unspecified tolerance: RFC 9413.
- Added: the set of tolerated spellings as a measured, versioned part of the grammar that the formatter erases, and a census that decides it. We found no language that does this for model authors; the search was not exhaustive.
