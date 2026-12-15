# T-003: The tree and the parser

| | |
|---|---|
| Stage | 1 (work that waits for nothing) |
| Depends on | T-002 |
| Needs the creator | nothing; what it finds feeds T-013, which does |
| Size | medium to large: two sessions. If it is cut, cut after step 5 (the parser agrees with the reference) and make the printer a second pull request |

## Why

The reference parser in `tools/check_examples.py` answers one question, "does this text parse", and builds nothing. Every later piece of stage 1 needs a tree: the pass over names, the checker, the translator, and the tool surface that finds, reads and changes one definition at a time ([ADR-0020](../../spec/adr/0020-a-code-first-tool-surface.md)). This task builds that tree and the parser that fills it, and proves two separate things mechanically: that the parser accepts and rejects exactly what the reference does, and that the tree has lost nothing of what was written.

The spelling of every construct is still to be chosen by measurement (TRAMA-00, rule 4). The task is shaped by that: what it knows about spelling is confined to two modules, so that a change of spelling is a change to those two and to nothing built on the tree.

## Read first

- [TRAMA-01](../../spec/TRAMA-01-Grammar.md) §3 to §11, and §12 item 15 (the places where the grammar's text and the reference are known to disagree).
- `tools/check_examples.py`, the class `Parser`: about 700 lines, one method per rule.
- [TRAMA-03](../../spec/TRAMA-03-MCP-Surface.md) §4: the shape of a diagnostic and the codes that begin with `T1`.
- T-002, for `source`, `diagnostic`, `lexer` and the way a piece is compared with the reference.

## What exists today

Checked on `main` at `27b19f3`, by calling `check_examples.parse`.

- The reference is a recursive-descent parser with Pratt parsing for expressions. It stops at the first error and reports a message, a line and a column. It has 28 places that fail.
- Its messages carry no code. The three coded cases of TRAMA-03 §4.2 are there as plain messages: `a < b < c` fails at `1:7` (T1011), `n = xs |> len + 1` at `1:15` (T1012), `x = .f` at `1:5` (T1020). Everything else is T1001.
- It is not quite without backtracking: `type_decl` saves its position, tries to read a type, and on failure reads a sum instead (line 334). TRAMA-01 §11 says the decision takes one token.
- It reads the inside of a string to parse interpolations (`interpolations`), and reads the documented escape `"\u{00A0}"` as an interpolation and fails (TRAMA-01 §12, item 15).
- A program is a sequence of items: `fn`, `law`, `tool`, `type` and `plan` definitions, and statements. Definitions and statements can be mixed in one text.
- Deep nesting ends it with Python's `RecursionError`, not with a syntax error: two thousand opening parentheses do it; a hundred parse.
- With three definitions of which the second is wrong, it reports the second and never looks at the third.
- `docs/eval/census/kit/census_names.py` (870 lines, no tests) carries a second parser that builds a tree, written in review. It can be read for ideas; it is not a reference for anything.
- 66 samples and 58 probes exist; four `.trama` files in `spec/examples` and one in `spec/examples/stage3` are the canonical programs.

## What to deliver

1. **`trama_core::tree`**: definitions (function, law, tool, type as alias, distinct type, sum or record, plan), statements, expressions, patterns, types and effect rows.
   - Every node has an id, unique within one parsed text, and a span.
   - The tree records **what was written, at the level of constructs**: a pipeline is a pipeline, an argument that starts with a dot is that, a return type that was left out is absent, a parenthesised expression is a node. Nothing is rewritten into something else.
   - The tree holds **no spelling**: no braces, separators or keywords, and node names say what a thing means (`Binding { mutable }`, not `VarStatement`).
   - A string is a list of parts: text, with escapes already decoded, and interpolated expressions.
   - Documentation comments (`///`) directly above a definition belong to it. Other comments stay in the lexer's list, found by position.
2. **`trama_core::parser`**: tokens in; a tree and diagnostics out. One function per rule of the reference, with the same name.
   - A diagnostic has its code (T1011, T1012 and T1020 where TRAMA-03 names them, T1001 otherwise), what was found, and what was expected.
   - **It goes on after an error, at definitions only.** When an item fails, the parser skips to the next token that starts a line at column 1 and is `fn`, `type`, `law`, `tool` or `plan`, records a hole for the failed item, and continues. At most twenty diagnostics are kept, with a count of the rest (TRAMA-03 §4.1).
   - **Nesting is bounded** at 256 levels, with a new code, T1002, "nesting deeper than the limit". The row is added to TRAMA-03 §4.2 in the same pull request.
3. **`trama_core::print`**: a plain printer from a tree to text. One fixed layout, no choices, no line fitting. It is not the formatter; it exists so that item 6 can be checked, and it is what the formatter will grow from.
4. **`trama parse`**: diagnostics in the shape of TRAMA-03 §4.1 and exit code 1 if there are any. `--tree` prints the tree as indented text, one node per line with its kind and span. `--print` prints the plain printer's output. `--batch` as in T-002.
5. **`tools/check_parser.py`**, the sixth check: over the 66 samples, the 58 probes and 10,000 mutants, the parser and the reference agree on accept or reject, and on a reject the first diagnostic is at the same line and column.
   - Mutants are made with a fixed seed at the level of tokens, from the reference's token list of every sample and probe that parses: delete a token, duplicate one, swap two neighbours, replace one with a token drawn from another sample, move a line break to before or after a token. The text is rebuilt with the original spacing.
6. **Nothing is lost**, checked by the same script: for every sample, probe and mutant that parses, the tokens of `print(parse(text))` equal the tokens of `text`, ignoring only `newline_before`, `;` and a comma before a closing bracket. And parsing the printed text gives a tree equal to the first, ids and spans aside.
7. **Trees a person has read**: `crates/core/tests/trees/<name>.tree` for the five canonical programs, compared in `cargo test`. They are the only check that the tree means the right thing, so the pull request asks the reviewer to read one of them in full.
8. **`crates/core/REFERENCE.md`**: every place where the parser follows the reference against the text of TRAMA-01, with the input, what the text says and what the reference does. The two known today are the saved position in `type_decl` and `\u{…}` in strings.
9. **CI and texts**: the two new checks in the job `rust`; "Checks" in AGENTS.md and README.md; the status in [the list](README.md).

## Choices made here, and why

- **Ported from the reference rule by rule, not written from the grammar's text.** "Every example parses" is defined by the reference, and the text of TRAMA-01 is known to differ from it. Keeping the same rule names makes a difference found by the check a matter of reading two functions side by side.
- **A tree of owned values with an id on every node.** Later passes attach what they learn (the definition a name refers to, a type, an effect row) in tables keyed by id, and leave the tree alone. Set aside: a lossless tree that keeps every token and space, which is what an editor needs to work on half-typed text one keystroke at a time. TRAMA's author sends whole definitions and its reader of errors is a model; comments, the one thing such a tree would keep that this one does not, are kept by the lexer.
- **Parentheses are a node.** Without them the printed text cannot be compared token for token with the original, and that comparison is the only mechanical proof that the tree is complete. A formatter that later drops redundant parentheses can do so knowingly.
- **A printer in this task, although nothing asks for formatted text yet.** The reference can say whether a text parses; it cannot say whether the tree holds what the text said. A tree that silently drops an effect row would pass every other check here and fail somewhere in the checker, weeks later. A few hundred lines of printer turn that into a failure today.
- **Mutants at the level of tokens.** T-002 covered the edges between tokens with single characters. A parser goes wrong on sequences: a missing operand, a doubled keyword, a line break in a new place, which is exactly TRAMA-01 §3. Character edits rarely produce those; token edits produce nothing else.
- **Recovery at definitions and no finer.** The leading pillar is the cost of the correction loop: a model that sends five definitions with two mistakes should hear of both in one answer, not in two round trips. Recovery inside a definition is where parsers start reporting errors that are consequences of the first one, and a false error costs a model more than a missing one. Definitions start at column 1 with a keyword, so the place to resume is unambiguous.
- **A limit on nesting, set at 256.** Bounded execution is a floor of this project, and a parser that can be made to overflow its stack by a text is unbounded. No program a person will review is 256 levels deep; the number is one constant.
- **The parser reads the inside of strings.** The reference does, and an interpolated expression is part of the program: names in it must be resolved and typed.
- **The reference's mistake with `\u{…}` is copied, and written down.** Unlike the Unicode digit of T-002, this one is on the list the creator has reserved for himself (TRAMA-01 §12, item 15), and fixing it changes what the reference accepts. The gate stays mechanical; T-013 settles it.

## Out of scope

- Names, types, effects: T-005 and after.
- Rewriting one construct into another (a pipeline into calls, a leading dot into a lambda). That is the checker's first step and needs decisions this task does not have.
- The formatter: canonical layout, line width, the derived parts of a signature.
- Any change to what the language accepts, including the items of TRAMA-01 §12 and the syntax already decided by the creator (`let`, the return type): T-012 changes the grammar, the reference and the examples together, and this parser follows.
- Fix handles, the fixes themselves, an incremental parser.
- Retiring `tools/check_examples.py`. It stays the reference until T-013 has reconciled the two and the creator says the Rust parser is the definition.

## Steps

1. Branch from `main` with T-002 merged. Run the existing checks.
2. Write the tree for definitions and types only, and the parser for them, with the rest of an item skipped by a placeholder. Get the canonical programs' signatures into `--tree`.
3. Statements, expressions (the Pratt loop with the binding powers of the reference, the continuation rule of §3 as one check in that loop), patterns, strings.
4. The three coded diagnostics; found and expected on every failure.
5. `tools/check_parser.py`, first without recovery so that every difference is a difference of parsing. Work the differences to zero. Each is a mistake in the port or an entry for `REFERENCE.md`.
6. Recovery at definitions and the limit on nesting; the row in TRAMA-03 §4.2. Rerun step 5: neither may change the first diagnostic.
7. The printer, then item 6 of the deliverables. Expect it to find things the tree dropped.
8. The five `.tree` files. Read each against its source before committing it.
9. Show the gates refuse: change one binding power, confirm `check_parser.py` fails; make the printer drop the effect row, confirm the comparison of tokens fails; revert both. Say so in the pull request.
10. CI, the texts, the status.

## Done when

- `python3 tools/check_parser.py .` prints, for 66 samples, 58 probes and 10,000 mutants: 0 differences of verdict, 0 differences of position, 0 texts whose tokens changed through the printer, 0 trees that changed; under thirty seconds after the release build.
- `printf 'fn f() -> Int = 1\nfn g( = 2\nfn h( = 3\nfn k() -> Int = 4' | cargo run -q -- parse -` prints two diagnostics, at `2:7` and `3:7`, and `--tree` on the same text shows `f`, two holes and `k`.
- A text of two thousand opening parentheses gives T1002 and exit code 1, in well under a second, and no crash.
- `cargo test` includes the five trees and a test that feeds the parser the 10,000 random strings of T-002 without a panic.
- `cargo tree -p trama_core` still shows no dependency, and the WebAssembly build still succeeds.
- `grep` for a brace, a keyword or the name of a token kind in `tree.rs` finds none outside comments.
- `REFERENCE.md` exists and has at least the two entries known today.
- The earlier checks print what they printed before.

## Risks

- **A difference of position that is not a mistake on either side**, for instance the reference pointing at the token after the problem where the port naturally points at the problem. Follow the reference: its positions are what the samples tagged `trama-invalid` were written against. If a position of the reference is plainly useless to a model, write it in `REFERENCE.md`; do not improve it here.
- **Recovery changes a verdict**: a text the reference rejects once and the parser, having skipped ahead, also rejects later, is fine; a text where skipping hides the first error is a bug. The check compares the first diagnostic for that reason.
- **The comparison of tokens fails on a form the printer cannot print the way it was written**, two spellings of one construct. That is a finding: either the tree lacks something that distinguishes them, or the language has two ways to say one thing, which the fourth priority of TRAMA-00 counts against it. Record it in `REFERENCE.md` under its own heading and let the check ignore that one difference by a named rule, visible in the script.
- **The task grows.** The tree is tempting to get perfect. It is right when the checks pass and the five trees read correctly; what the checker will want from it is learned by writing the checker.

## Report

The pull request says: the commands run and their output; how many differences the first run of `check_parser.py` showed and their classes; what the printer found missing in the tree; the contents of `REFERENCE.md`; lines of code per module; which `.tree` file the reviewer should read.
