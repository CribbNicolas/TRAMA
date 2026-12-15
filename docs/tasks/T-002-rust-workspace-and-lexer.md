# T-002: The Rust workspace and the lexer

| | |
|---|---|
| Stage | 1 (work that waits for nothing) |
| Depends on | T-001 (the workflow this task adds a job to) |
| Needs the creator | nothing |
| Size | small to medium: one session |

## Why

Everything in stage 1 is Rust code that does not exist yet ([ADR-0008](../../spec/adr/0008-implementation-and-back-end.md): Rust is the language of the tools). This task lays the ground the parser, the pass over names and the checker are built on, and proves it with the smallest piece that can be checked completely: the lexer, compared token by token with the reference in `tools/check_examples.py`.

It is cut this small on purpose. The spelling of every construct is still to be chosen by measurement (TRAMA-00, rule 4), so the grammar will change; what must not change with it is the workspace, the way a diagnostic is represented, and the habit that every piece of the implementation is compared mechanically with a reference before it is trusted. Those are what this task delivers. The lexer is the part most likely to survive a change of spelling unchanged, and the cheapest to redo if it does not.

## Read first

- [TRAMA-01](../../spec/TRAMA-01-Grammar.md) §2 (lexical rules), §3 (line ends) and §11 (the parser the grammar is meant for).
- `tools/check_examples.py`, lines 1 to 103: the reference lexer.
- [ADR-0008](../../spec/adr/0008-implementation-and-back-end.md), "Question 2": a core library with no input or output of its own, built natively and as WebAssembly from one source.
- [TRAMA-03](../../spec/TRAMA-03-MCP-Surface.md) §4.1: the shape of a diagnostic.

## What exists today

Checked on `main` at `27b19f3`.

- No Rust code, no `Cargo.toml`. The machine this file was written on has cargo 1.97.0.
- The reference lexer is one regular expression, `TOKEN_RE`, tried at each position, and its alternatives are **ordered**: duration before float before integer; hash before hole before name. The token kinds it gives the parser are `duration`, `float`, `int`, `string`, `hash`, `hole`, `name`, `typename`, `op`, `kw` (a `name` found in `KEYWORDS`) and a final `eof`. Whitespace, line breaks and comments give no token.
- Each token has `kind`, `text`, `line`, `col` and `newline_before`. Lines and columns start at 1; a column counts characters (Unicode scalar values), not bytes. `eof` always has `newline_before` set.
- Three behaviours a port can miss (MEASURED by calling `check_examples.tokenize`):
  - a float is not read directly after a `.`: `a.0.1` is `name . int . int`;
  - a duration and a hash must not be followed by a letter, a digit or `_`, and when they are the lexer falls through to the next alternative without an error: `5min` is one token, `5minx` is `int` then `name`, `@abcx` is `op` then `name`;
  - `1e5` is `int` then `name` (an exponent needs a fractional part), `1.` is `int` then `op`, and a lone `\r` is whitespace;
  - `/// doc` is discarded like any comment, so the reference keeps no documentation.
- One place where the reference is wrong against the specification: its `\d` accepts every Unicode digit, so `x = ٣` gives an `int` token, while TRAMA-01 §2 says an integer is `[0-9][0-9_]*`.
- Lexical errors. A character that starts no token is `unexpected character` with its line and column; a string left open is such an error at its opening quote (`x = "abc` fails at `1:5`). Since T-012 the reference refuses three more forms, each with its own message ([TRAMA-01](../../spec/TRAMA-01-Grammar.md) §2; [T-016](T-016-what-the-research-rounds-change.md), part A): two adjacent `-` (T1013); a number, float or duration that starts with `0` followed by a digit or `_` (T1014), except after a `.`; and an escape in a string that is not `\" \\ \n \t \r \{ \} \u{…}` with one to six hexadecimal digits naming a Unicode scalar value (T1015). A `law` followed by `->` is refused with a message of its own. `let` is a keyword.
- The four checks see `.trama` files and fenced blocks in Markdown: 66 samples. `docs/research/data/census/probes` holds 58 more inputs.

## What to deliver

1. **A Cargo workspace at the root**: `Cargo.toml` (workspace only), `rust-toolchain.toml` pinning one stable release, `Cargo.lock` committed, `target/` ignored. Two members:
   - `crates/core`, a library named `trama_core`: no dependencies, no input or output, `#![forbid(unsafe_code)]`.
   - `crates/cli`, a binary named `trama`: reads files and standard input, prints, sets the exit code. It depends on `trama_core` and on nothing else.
2. **In `trama_core`, three modules:**
   - `source`: a source text with a name, and positions. A position is a byte offset; line and column (in characters, from 1) are computed from it when something is printed. A span is two offsets.
   - `diagnostic`: one type for everything the tools will ever report: level, code (`T` and four digits), span, what was found, what was expected, notes, and an optional fix (a span, the replacement text and an applicability). One function renders it in the shape of TRAMA-03 §4.1. This task fills no fix.
   - `lexer`: text in; tokens and diagnostics out. A token has a kind, a span and `newline_before`. Comments are not tokens but are kept, in order, with their spans and whether each is documentation (`///`): the formatter and the tool surface need them later and the reference throws them away.
3. **`trama lex`**: for each path given (or `-` for standard input), one line per token, `kind text line:col newline_before`, then the diagnostics. `trama lex --batch` reads one JSON object per line (`{"id": ..., "text": ...}`) and writes one per line with the tokens or the error, so that thousands of inputs cost one process. Exit code 1 if any input had an error.
4. **`tools/check_lexer.py`**, the fifth check. It collects the 66 samples, the 58 probes and 10,000 mutants of them, runs the reference lexer in process and `trama lex --batch` once, and compares: the same tokens with the same kind, text, line, column and `newline_before`, or the same error at the same line and column. It prints the three counts and exits with 1 on any difference, showing the first twenty.
   - Mutants are made with a fixed seed from the texts of the samples and probes, at the level of characters: delete one, duplicate one, swap two neighbours, insert one drawn from the set of every character that appears in any sample plus `"`, `\`, `@`, `?`, `.`, a digit, a line break, `é` and `٣`.
5. **The reference corrected in one place**: `TOKEN_RE` and `INT_RE` read ASCII digits only, as TRAMA-01 §2 says. The four existing checks print the same figures afterwards.
6. **A job `rust` in `.github/workflows/checks.yml`**: `cargo fmt --check`; `cargo clippy --all-targets -- -D warnings`; `cargo test`; `cargo build -p trama_core --target wasm32-unknown-unknown`; `cargo build --release`; `python3 tools/check_lexer.py .`.
7. **AGENTS.md and README.md, "Checks"**: the fifth check and the cargo commands. This task's status in [the list](README.md).

## Choices made here, and why

- **One library crate and one binary crate, not a crate per pass.** The split that matters is the one ADR-0008 asks for: a core that takes text and returns data, and a shell that touches the machine. The compiler enforces it when they are two crates. Splitting the core further (syntax, names, types) would be layering decided before there is anything to layer; modules do that at no cost and become crates the day a build time or a dependency asks for it.
- **The core builds for WebAssembly from the first day, in the gate.** ADR-0008 rests on one source running next to an agent and inside a host. It costs one line of CI now; found late, a dependency that reads a clock or a file costs a rewrite.
- **No dependencies in the core, and a lexer written by hand.** The reference is a regular expression, and a `regex` crate would port it in a few lines. It was set aside because what the lexer has to be good at is not matching: it has to say what was found and what was expected at any character, keep comments, and later recover; those are easier in forty lines of explicit code per token kind than around an opaque match. The risk of a hand port, a missed ordering between alternatives, is what item 4 exists to catch.
- **Positions are byte offsets; columns are characters.** Offsets make spans cheap and slicing exact. Columns in characters agree with the reference and with the language, which indexes text by Unicode scalar values ([TRAMA-00, "Decisions"](../../spec/TRAMA-00-Principles-and-Scope.md)). Columns in bytes would point a model at the wrong place in any line with an accent before the error.
- **One diagnostic type now, although the lexer has one error.** The answers of the tools are where the leading pillar is won or lost (found, expected, a fix, a bounded size). Every later pass must report through the same type; adding it after two passes exist means rewriting both.
- **The lexer's one error keeps the code T1001** (unexpected token) from TRAMA-03 §4.2, with what was found being the character. A new code would be a change to the specification that nothing here needs.
- **Mutants at the level of characters, ten thousand, fixed seed.** 121 texts written by the authors of the grammar exercise what the authors thought of. A lexer goes wrong at the edges between token kinds, and single-character edits of real programs land exactly there. Ten thousand run in seconds; the seed makes a failure reproducible.
- **The comparison is driven from Python.** The reference is Python and is imported as a module; a Rust test that shells out to Python would need the same plumbing plus a way to find the interpreter. The Rust side has ordinary unit tests of its own.
- **Follow the reference, except where the specification plainly says otherwise.** "Every example parses" is defined by the reference, so agreement with it is the only gate a machine can apply. The Unicode digit is the exception: the specification gives the character class, the reference departs from it by accident, and copying a known bug into new code would be choosing by convenience. Any other disagreement between the two found on the way is not settled here (see "Risks").

## Out of scope

- The parser and the tree: T-003.
- Any change to what the language accepts. The comment lexeme (TRAMA-01 §12, item 17) and every spelling are decided by measurement, not here.
- Interpolation inside strings: the reference lexer gives a string as one token and its parser reads the inside. Keep it one token.
- Error recovery, fix handles, the JSON contract of ADR-0016, an MCP server, publishing a crate.
- Speed. Nothing here is measured for time; avoid only what is quadratic in the length of the text.

## Steps

1. Branch from `main` after T-001 is merged. Run the four checks.
2. Fix the Unicode digit in the reference (`re.ASCII` on both expressions changes the meaning of `\d` and nothing else they use). Rerun the four checks; the figures must not move.
3. Create the workspace and the two crates; pin the current stable toolchain; add the `wasm32-unknown-unknown` target to `rust-toolchain.toml`.
4. Write `source` and `diagnostic` with unit tests: line and column of an offset in a text with multi-byte characters and at the ends of lines; the rendering of one diagnostic against the shape of TRAMA-03 §4.1.
5. Write the lexer, one function per kind of token, in the order of the reference's alternatives. Unit tests for the three behaviours listed under "What exists today" and for each kind.
6. Write `trama lex` and `--batch`.
7. Write `tools/check_lexer.py`. Expect differences on the first run; each is a mistake in the port, or a second place where the reference departs from TRAMA-01 §2.
8. Add the CI job and update the texts of item 7.
9. Show the gate refuses: change one alternative's order in the lexer locally, confirm `check_lexer.py` fails, and revert. Say so in the pull request.

## Done when

- `python3 tools/check_lexer.py .` prints 66 samples, 58 probes and 10,000 mutants compared, 0 different, and takes under ten seconds after the release build exists.
- The four earlier checks print the figures they printed before.
- `cargo fmt --check`, `cargo clippy --all-targets -- -D warnings` and `cargo test` pass; `cargo build -p trama_core --target wasm32-unknown-unknown` succeeds.
- `cargo tree -p trama_core` shows no dependency.
- `printf 'x = ٣' | cargo run -q -- lex -` prints one diagnostic in the shape of TRAMA-03 §4.1, with code T1001 at `1:5`, and exits with 1; `python3 -c` calling the reference on the same text now fails at the same place.
- The lexer cannot panic: a unit test feeds it 10,000 strings of random bytes decoded leniently, from a fixed seed, and every call returns.
- The job `rust` is green on the pull request.

## Risks

- **The reference and TRAMA-01 §2 disagree somewhere else.** Do not choose a side quietly. Make the lexer follow the reference so that the gate stays mechanical, and write each case in `crates/core/REFERENCE.md`: the input, what the specification says, what the reference does. That file is the input of the reconciliation TRAMA-01 §12 item 15 asks for (T-013), which is the creator's.
- **A toolchain newer than the one on the runner image.** `rust-toolchain.toml` makes the runner install the pinned one; confirm in the log that it did.
- **The mutants hit Python behaviour that has no counterpart**, for instance a character Python's `str` treats as a line boundary. The reference splits lines on `\n` only; if a difference comes from anything else, it is a finding for `REFERENCE.md`, not a reason to weaken the comparison.

## Report

The pull request says: the commands run and their output lines; the count of differences on the first run of `check_lexer.py` and what the classes were; the toolchain pinned; the contents of `REFERENCE.md` if it exists; the size of the lexer in lines.
