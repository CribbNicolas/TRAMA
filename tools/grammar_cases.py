"""What the grammar decided, case by case: one or more texts for each row of T-013.

Each case is (row, text, expected), where expected is "parses" or "<code> <line>:<column>". The
reference must give exactly that (`tools/check_examples.py` checks it), and the texts are edges of
`tools/check_lexer.py` and `tools/check_parser.py`, so the Rust lexer and parser must give the same.
Row 18, the limit of nesting, is held by texts built at the limit and one past it, of every kind of
level the limit counts; the expected T1002 has no position, which the comparison with Rust holds.
"""
from __future__ import annotations

LIMIT = 256


# Each kind of level, as a text with `n` of them, and the most that parses. An `else if` reaches
# the limit one link sooner: its condition is an expression inside the link.
DEEP = {
    "parentheses": (lambda n: "x = " + "(" * n + "a" + ")" * n, LIMIT - 1),
    "lists": (lambda n: "x = " + "[" * n + "a" + "]" * n, LIMIT - 1),
    "blocks": (lambda n: "x = " + "{ " * n + "a" + " }" * n, LIMIT - 1),
    "ifs": (lambda n: "x = " + "if a { " * n + "1" + " } else { 2 }" * n, LIMIT - 1),
    "negations": (lambda n: "x = " + "!" * n + "a", LIMIT - 1),
    "operators": (lambda n: "x = a" + " + a" * n, LIMIT - 1),
    "fields": (lambda n: "x = a" + ".b" * n, LIMIT - 1),
    "calls": (lambda n: "x = a" + "(b)" * n, LIMIT - 1),
    "stages": (lambda n: "x = a" + " |> f" * n, LIMIT - 1),
    "else ifs": (lambda n: "x = if a { 1 }" + " else if a { 1 }" * n + " else { 2 }", LIMIT - 2),
    "types": (lambda n: "fn f(x: " + "[" * n + "Int" + "]" * n + ") -> () = ()", LIMIT - 1),
    "patterns": (lambda n: "let " + "(" * n + "a" + ", b)" * n + " = x", LIMIT - 1),
}


def _deep() -> list[tuple[str, str, str]]:
    """For each kind of level, the deepest text that parses and one level more, which is T1002 at a
    place `check_parser.py` holds the two parsers to."""
    cases = []
    for build, most in DEEP.values():
        cases.append(("18", build(most), "parses"))
        cases.append(("18", build(most + 1), "T1002"))
    return cases


CASES: list[tuple[str, str, str]] = [
    # 1. a number directly followed by a letter or `_` that is not a unit
    ("1", "x = 5minx", "T1017 1:9"),
    ("1", "x = 5ms_", "T1017 1:8"),
    ("1", "x = 3hd", "T1017 1:7"),
    ("1", "x = 7m", "T1017 1:6"),
    ("1", "x = 0x10", "T1017 1:6"),
    ("1", "x = 1.5s", "T1017 1:8"),
    ("1", "x = 250ms + 30min + 2h + 1s + 30d", "parses"),
    # 2. a hash followed by something that is not part of it
    ("2", "x = @abcdx", "T1018 1:10"),
    ("2", "x = @abcd_", "T1018 1:10"),
    ("2", "x = @abcx", "T1001 1:5"),  # three digits: never a hash, and `@` starts nothing
    # 3. an exponent without a fraction is a float
    ("3", "x = 1e5", "parses"),
    ("3", "x = 2E-3 + 1.5e+3", "parses"),
    ("3", "x = 1.e5", "T1017 1:6"),
    ("3", "x = 1.5e", "T1017 1:8"),
    ("3", "x = 1.5e+", "T1017 1:8"),
    # 4. after a `.`, only a name or a plain integer
    ("4", "x = a.5s", "T1017 1:8"),
    ("4", "x = a.1e5", "T1017 1:8"),
    ("4", "x = a.1_0", "T1017 1:8"),
    ("4", "x = a.0.1", "parses"),
    # 5. `_` only between digits
    ("5", "x = 1_", "T1017 1:6"),
    ("5", "x = 1__0", "T1017 1:6"),
    ("5", "x = 1_s", "T1017 1:6"),
    ("5", "x = 1.5_", "T1017 1:8"),
    ("5", "x = 1_000 + 1_000.000_1", "parses"),
    # 6. `\r\n` is a line break; a lone `\r` is an error
    ("6", "a\rb", "T1001 1:2"),
    ("6", "x = 1\r\ny = 2\r\n", "parses"),
    ("6", "x = 1\r\ny = 017", "T1014 2:5"),
    # 7. whitespace is a space or a tab
    ("7", "x = 1", "T1001 1:4"),
    ("7", "x = 1\f", "T1001 1:6"),
    ("7", "x =\t1", "parses"),
    # 8. a byte order mark
    ("8", "﻿x = 1", "T1001 1:1"),
    # 9. only exactly `///` is documentation; the reference keeps no comments, so this only parses
    ("9", "//// section ////\nx = 1", "parses"),
    # 10. in a string, every character of Cc, Cf, Zl and Zp is written as an escape
    ("10", 'x = "a‍b"', "T1019 1:7"),
    ("10", 'x = "a\tb"', "T1019 1:7"),
    ("10", 'x = "a\u0000b"', "T1019 1:7"),
    ("10", 'x = "a\u007fb"', "T1019 1:7"),
    ("10", 'x = "a\u0085b"', "T1019 1:7"),
    ("10", 'x = "a b"', "T1019 1:7"),
    ("10", 'x = "­"', "T1019 1:6"),
    ("10", 'x = "\U000e0001"', "T1019 1:6"),
    ("10", 'x = "a\rb"', "T1019 1:7"),
    ("10", 'x = "a b é 😀"', "parses"),
    ("10", 'x = "a\\u{200D}b\\t\\u{0}"', "parses"),
    # 11. the characters that reorder text, anywhere
    ("11", 'x = "a‮b"', "T1019 1:7"),
    ("11", 'x = "⁦"', "T1019 1:6"),
    ("11", "// a‮b\nx = 1", "T1019 1:5"),
    ("11", "x = 1 ‮", "T1001 1:7"),
    # 21. in a comment: Zl, Zp, Cc but the tab, and row 11 are errors; the rest of Cf is allowed
    ("21", "// a b\nx = 1", "T1019 1:5"),
    ("21", "// a b", "T1019 1:5"),
    ("21", "// a\u0000b", "T1019 1:5"),
    ("21", "// a\rb\nx = 1", "T1019 1:5"),
    ("21", "// a‍b ­﻿\nx = 1", "parses"),
    ("21", "// a\tb\r\nx = 1", "parses"),
    ("21", "// سلام‌دنیا\nx = 1", "parses"),
    # 12. `type T =` decided by two tokens, with no saved position
    ("12", "type T = Map[Str, Int] | B", "T1001 1:24"),
    ("12", "type T = A | B", "parses"),
    ("12", "type T = A(x: Int) | B", "parses"),
    ("12", "type T = A\n  | B", "parses"),
    ("12", "type T = A", "parses"),
    ("12", "type T = Map[Str, Int]", "parses"),
    ("12", "type T = | A", "parses"),
    ("12", "type T = A(x: Int)", "T1001 1:19"),
    # 13. what follows the arms of `catch` applies to all of it
    ("13", "x = a catch { e => b } |> f", "parses"),
    ("13", "x = a catch { e => b } + 1", "parses"),
    # 14. a call, an index, a field or `with` after a pipeline stage
    ("14", "x = a |> f[0]", "T1021 1:11"),
    ("14", "x = a |> f(b).g", "T1021 1:14"),
    ("14", "x = a |> f(b).len()", "T1021 1:14"),
    ("14", "x = a |> f(b)(c)", "T1021 1:14"),
    ("14", "x = a |> f with (c: d)", "T1021 1:12"),
    ("14", "x = a |> f\n  .g", "T1021 2:3"),
    ("14", "x = a |> f.g", "parses"),
    ("14", "x = orders |> shop.top(3)", "parses"),
    ("14", "x = (a |> f(b)).len()", "parses"),
    ("14", "x = a |> f + 1", "T1012 1:12"),
    # 15. no tuple of one
    ("15", "x = (a,)", "T1022 1:7"),
    ("15", "x = (a, b,)", "parses"),
    ("15", "x = (a,) => a", "parses"),
    # 16. one rule for every string, patterns included
    ("16", 'match s { "{x}" => 1 }', "T1023 1:12"),
    ("16", 'match s { "}" => 1 }', "T1001 1:12"),
    ("16", 'match s { "\\{x\\}" => 1 }', "parses"),
    ("16", 'match s { "\\u{7B}" => 1 }', "parses"),
    # 17. an error inside a string is at its character
    ("17", '\nx = "{a $}"', "T1001 2:9"),
    ("17", 'x = "{a +}"', "T1001 1:10"),
    ("17", 'x = "{017}"', "T1014 1:7"),
    ("17", 'x = "{a < b < c}"', "T1011 1:13"),
    ("17", 'x = "a}"', "T1001 1:7"),
    ("17", 'x = "a{b"', "T1001 1:7"),
    # 19. two spellings stay valid input
    ("19", 'x = "\\u{41}" + "A"', "parses"),
    ("19", "type T = | A | B", "parses"),
] + _deep()
