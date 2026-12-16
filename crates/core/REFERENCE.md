# The lexer and the parser against the reference and TRAMA-01

The Rust lexer and parser follow the reference in `tools/check_examples.py`, and `tools/check_lexer.py` and `tools/check_parser.py` hold them to it ([T-002](../../docs/tasks/T-002-rust-workspace-and-lexer.md), [T-003](../../docs/tasks/T-003-tree-and-parser.md)). This file records what each port found about the reference against [TRAMA-01](../../spec/TRAMA-01-Grammar.md). It is input for the reconciliation of TRAMA-01 §12, item 15 ([T-013](../../docs/tasks/README.md)), which is the creator's. Every behaviour below is MEASURED by calling `check_examples.tokenize` or `check_examples.parse`, and `trama parse`.

## The lexer, against §2

### Where they disagreed

| Input | TRAMA-01 §2 | The reference | Now |
|---|---|---|---|
| `x = ٣` | an integer is `[0-9][0-9_]*` | read `٣` as an `int`: its `\d` took every Unicode digit | corrected in the reference by T-002 (`re.ASCII`); both lexers give T1001 at `1:5`. No sample, probe or task changed its result |

No other disagreement was found. The comparison ran over the 66 samples, the 58 probes, 95 edge texts and 10,000 mutants. A trial with 200,000 mutants from another seed also gave none.

### Where the reference decides what §2 leaves open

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

## The parser, against §3 to §11

### Where they disagree

| Input | TRAMA-01 | The reference | The Rust parser |
|---|---|---|---|
| deep nesting: 300 nested parentheses; 250 nested `if`s | §11 sets no limit | stops with Python's `RecursionError`, which is a crash and not a syntax error, at a depth that depends on the construct: from 199 nested `if`s, 248 blocks, 331 parentheses or 986 `else if`s, with Python's default limit of 1,000 frames. It accepts the 300 parentheses and crashes on the 250 `if`s | T1002 past 256 levels, decided by T-003 because bounded execution is a floor ([TRAMA-03](../../spec/TRAMA-03-MCP-Surface.md) §4.2). It rejects the 300 parentheses and accepts the 250 `if`s |
| long chains: `a.b.b…`, `a + a + …`, `a(b)(c)…`, `a \|> f \|> f…` or `… else if … else if …`, 300 links | as above | builds them in a loop, so it accepts any length: a chain of 100,000 `.b` parses | counts each link as one level, because each wraps the tree built so far and every pass over the tree recurses as deep as it is: 300 links are T1002. Without this, 130,000 `else if`s or 5,000,000 `.b` overflowed the stack of `trama parse` (the fresh review of T-003) |
| `\nx = "{a $}"`, a lexical error inside an interpolation, on a string not on line 1 | [TRAMA-03](../../spec/TRAMA-03-MCP-Surface.md) §4.1: the position is the one in the text sent | reports it at line 1 and the column within the interpolated text, here `1:3`: no place in this text, and when line 1 is shorter, none in any | reports it at the string's first character, `2:5`, where both parsers report a syntax error inside an interpolation. `check_parser.py` moves the reference's position there by the rule "interpolation positions" |

No sample, probe, edge or mutant comes near the first two, so `check_parser.py` does not see them; where both parsers stop it counts them as agreeing, whatever the position. No other disagreement was found. The comparison ran over the 66 samples, the 58 probes, 582 edges and 10,000 mutants, of which 4,659 texts parse. A trial with 100,000 mutants from another seed, and the fresh review's fuzzer of 180,000 texts with one to four mutations each, also gave none.

### Where the parser follows the reference against the text

| Input | TRAMA-01 | The reference, and the Rust parser with it |
|---|---|---|
| `type T = Map[Str, Int] \| B` | §11: "`type X =` is decided by the next token", and after a type name "anything else means an alias" | saves its position, tries to read a type, and unless a type is read and the statement ends there, goes back and reads a sum (`type_decl`). Here the rule of §11 would read the alias `Map[Str, Int]` and stop at the `\|`, at `1:24`; the reference reports "a sum type with one variant needs a leading `\|`" at the `[`, `1:13`. The reference restores only its position, and the stacks keep what the failed attempt pushed; the Rust parser restores its next id, its depth and its stacks too, and lets a T1002 through instead of reading a sum |
| `x = a catch { e => b } \|> f` | §7: `catch_expr = implies_expr { "catch" arms }`, so nothing but another `catch` follows the arms | accepts it as `(a catch { e => b }) \|> f` |
| `x = a \|> f[0]`, `a \|> f(b).g`, `a \|> f(b)(c)`, `a \|> f with (c: d)` | §7: a stage is a name with its arguments, and "after a stage only another stage, a comparison, `&&`, `\|\|`, `implies` or `catch` may follow" | accepts them, and applies the index, field, call or `with` to the whole pipeline: `(a \|> f)[0]`, `(a \|> f(b)).g`. A dot before the arguments is part of the stage: `a \|> f.g` is the qualified stage `f.g`, as §7's `stage` says |
| `x = (a,)` | §7: `"(" [ expr { "," expr } ] ")"` has no trailing comma | accepts it as the grouping `(a)`, where Python and Rust read a tuple of one. `(a, b,)` is a tuple of two, and `(a,) => a` a lambda of one parameter |
| `match s { "{x}" => 1 }`, `match s { "}" => 1 }` | §9: a pattern may be a `literal`, and §2 reads `{` in a string as the start of an interpolation | does not read a string in a pattern for interpolations: every brace in it is text, so `"}"` is a valid pattern and an error in an expression ("unescaped `}`") |
| `x = "{a +}"` on line 2 | [TRAMA-03](../../spec/TRAMA-03-MCP-Surface.md) §4.1: the position is the one in the text sent | reports a syntax error inside an interpolation at the string's first character, `2:5`, and not at the place inside it |

The entry known before the port, `"\u{00A0}"` read as an interpolation, no longer holds: [T-012](../../docs/tasks/T-012-the-decided-syntax.md) taught the reference to step over `\u{…}` in a string, and both parsers accept it.

### Two spellings of one thing

The comparison of tokens in `check_parser.py` ignores the line breaks, `;` and a comma before a closing bracket, which T-003 counts as layout. It found two more places where the language has two spellings for one construct; the tree keeps one, the printer writes that one, and the script names a rule for each.

| Spellings | What the tree keeps | Rule in `check_parser.py` |
|---|---|---|
| `type T = A \| B` and `type T = \| A \| B`; the leading `\|` is required only for a sum of one variant | the variants, not the bar; the printer always writes it | "leading bar" |
| `"A"`, `"\u{41}"`; `"\{"` and, in a pattern, `"{"` | the decoded text and the interpolated expressions. The printer escapes only `"`, `\`, a line break, a tab, `\r` and the braces, and writes every other character as itself, a NUL or U+2028 included: the lexer accepts any character inside a string | "strings by value". The script cannot tell a pattern from an expression, so two strings are equal by either reading; an interpolation printed as text is caught by the counts of shape and tree instead |
