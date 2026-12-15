# The lexer against the reference and TRAMA-01 §2

The Rust lexer follows the reference lexer in `tools/check_examples.py`, and `tools/check_lexer.py` holds it to that ([T-002](../../docs/tasks/T-002-rust-workspace-and-lexer.md)). This file records what the port found about the reference against [TRAMA-01](../../spec/TRAMA-01-Grammar.md) §2. It is input for the reconciliation of TRAMA-01 §12, item 15 ([T-013](../../docs/tasks/README.md)), which is the creator's. Every behaviour below is MEASURED by calling `check_examples.tokenize`.

## Where they disagreed

| Input | TRAMA-01 §2 | The reference | Now |
|---|---|---|---|
| `x = ٣` | an integer is `[0-9][0-9_]*` | read `٣` as an `int`: its `\d` took every Unicode digit | corrected in the reference by T-002 (`re.ASCII`); both lexers give T1001 at `1:5`. No sample, probe or task changed its result |

No other disagreement was found. The comparison ran over the 66 samples, the 58 probes, 95 edge texts and 10,000 mutants. A trial with 200,000 mutants from another seed also gave none.

## Where the reference decides what §2 leaves open

§2 does not contradict any of these, and it does not say them either. The Rust lexer does as the reference does.

| Input | The reference | What §2 says |
|---|---|---|
| `5minx`, `5ms_`, `3hd` | `int` then `name`: a unit followed by a letter, digit or `_` is not a duration, and there is no error | "an integer followed without a space by `ms`, `s`, `min`, `h` or `d`" |
| `@abcx`, `@abcd_` | `op` `@` then `name`: a hash followed by a letter, digit or `_` is not a hash, and there is no error | "`@` followed by four or more lowercase hexadecimal digits" |
| `1e5`, `1.e5`, `1.5e` | `int` `name`; `int` `.` `name`; `float` `name`: an exponent needs a fractional part and at least one digit | "an optional exponent (`1.0e-5`)" |
| `x.5s`, `x.1e5` | after a `.`, a duration is still a duration; a float becomes an integer, and the rest is read again | "a tuple index after a `.`"; a float is "not recognised after a `.`" |
| `1_s`, `1__` | a duration and an integer may end in `_` | "`[0-9][0-9_]*`", which allows it |
| `a\rb` | a lone `\r` is whitespace | "line breaks are `\n` (the formatter normalises `\r\n`)" |
| `a b` with U+00A0, `a\fb` | T1001: only space, tab and `\r` are whitespace | "whitespace" is not listed |
| a text that starts with U+FEFF | T1001 at `1:1` | "UTF-8 without BOM", with no code for a BOM |
| `//// section ////` | a comment. The reference keeps no comments, so it says nothing of documentation. The Rust lexer, by the creator's decision, takes only exactly three slashes as documentation: four or more are a plain comment, as in Rust, where they are used as separators and would otherwise end up attached to the definition below | "`// line` and `/// documentation`" |
