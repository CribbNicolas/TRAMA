# The lexer and the parser against the reference and TRAMA-01

The Rust lexer and parser and the reference in `tools/check_examples.py` together define what TRAMA accepts, until the grammar chosen by measurement lands ([TRAMA-01](../../spec/TRAMA-01-Grammar.md) §11). `tools/check_lexer.py` and `tools/check_parser.py` hold them to each other, codes and positions included ([T-002](../../docs/tasks/T-002-rust-workspace-and-lexer.md), [T-003](../../docs/tasks/T-003-tree-and-parser.md)), and `tools/grammar_cases.py` holds both to what each row of [T-013](../../docs/tasks/T-013-reconcile-the-grammar-and-the-reference.md) decided.

This file recorded where the two ports found the reference deciding what TRAMA-01 did not say, or saying the opposite. T-013 put each place to the creator, and each is now written in TRAMA-01 and done by both parsers. Every behaviour below is MEASURED by both parsers on the case named.

## What each finding became

| Found by the ports | Decided (T-013 row) | TRAMA-01 | Case |
|---|---|---|---|
| `x = ٣`: the reference's `\d` took every Unicode digit | corrected by T-002 | §2, Integer | `x = ٣`: T1001 |
| `5minx`, `5ms_`, `3hd`: a number then a name, no error | an error (1) | §2, End of a number | T1017 at the letter |
| `@abcdx`, `@abcd_`: `@` then a name, no error | an error (2) | §2, Hash | T1018 at the letter |
| `1e5`: an integer and a name; `1.e5`, `1.5e`: no error | `1e5` is a float; the other two are errors (3) | §2, Float | `1e5` parses; T1017 |
| `x.5s`, `x.1e5`: a duration after a dot; a float broken up | an error (4) | §2, End of a number | T1017 |
| `1_`, `1_s`, `1__`: accepted | an error (5) | §2, Integer | T1017 at the `_` |
| a lone `\r`: whitespace | `\r\n` is a line break; a lone `\r` is T1001 (6) | §2, Encoding | `a\rb`: T1001 at 1:2 |
| U+00A0, a form feed: T1001 | the same, now stated (7) | §2, Whitespace | T1001 |
| a text that starts with U+FEFF: T1001 with no message of its own | the same, with a message that says to remove it (8) | §2, Encoding | T1001 at 1:1 |
| `////`: a plain comment in Rust, nothing in the reference | stated (9) | §2, Comments | |
| any character in a string, a NUL or U+2028 included | every character of Cc, Cf, Zl and Zp is written as an escape (10) | §2, String | T1019, with the escape as the fix |
| the characters that reorder text, in a string or a comment | refused anywhere (11) | §2, Text that reorders | T1019, named by its code |
| a comment held any character | Zl, Zp, Cc but the tab, and row 11 are refused; the rest of Cf is allowed (21) | §2, Comments | T1019; U+200D in a comment parses |
| `type T = Map[Str, Int] \| B`: the reference saved its position and read a sum | two tokens decide, and nothing is saved (12) | §4, §11 | T1001 at the `\|`, 1:24 |
| `a catch { e => b } \|> f`: accepted against §7's EBNF | the reading is the only one, and stated (13) | §7, After `catch` | parses |
| `a \|> f[0]`, `a \|> f(b).g`, `a \|> f(b)(c)`, `a \|> f with (c: d)`: applied to the whole pipeline | an error with the parentheses as its fix (14) | §7, Pipeline | T1021; `a \|> f.g` parses |
| `(a,)`: the grouping `(a)` | an error (15) | §7, Collections | T1022 at the comma |
| a string in a pattern was not read for interpolations | one rule for every string (16) | §9 | `"{x}"` in a pattern: T1023 |
| an error inside an interpolation: at line 1 of the inner text in the reference, at the string in Rust | at the character, with the string's start as a note (17) | §2, String | `\nx = "{a $}"`: T1001 at 2:9 |
| deep nesting: Python's `RecursionError` in the reference, T1002 past 256 levels in Rust; a link of a chain counts | the limit, as Rust had it, in both; the message names a chain (18) | §11 | T1002 at the same place in both |
| `"A"` and `"\u{41}"`; a leading `\|` on a sum of two variants or more | both stay valid input; the formatter writes one (19). The leading bar goes to [T-011](../../docs/tasks/T-011-spellings-candidates-and-first-two-screens.md) | §2, String; §4 | parses |
| which is the definition | both, until T-015 (20) | §11 | |

A qualified name in a pipeline stage now stays on its line, as `qname` does: `a |> f` followed by a line that starts with `.g` is T1021, not the stage `f.g`. It was found while writing the cases of row 14 and follows from the same rule.

## The rules of `check_parser.py`

Of the three named rules, one is gone and two remain, each because TRAMA-01 gives two spellings of one thing and the printer writes one:

| Rule | Now |
|---|---|
| interpolation positions | removed: both parsers report an error inside an interpolation at its character |
| strings by value | kept for `"A"` against `"\u{41}"`, and for a character the printer writes as an escape. The part for strings in patterns is removed: a string in a pattern is read as any string is |
| leading bar | kept, while both spellings are valid input (row 19) |

`check_parser.py` now also compares the codes of two rejections, and compares T1002 as any other error.

## What is still open

Nothing found by the ports is left undecided.
