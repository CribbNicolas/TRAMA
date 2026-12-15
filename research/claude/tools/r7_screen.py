#!/usr/bin/env python3
"""Round 7: which habits of other languages does TRAMA's reference parser accept, and as what?

Three families of mutants, each put into the same host function and run through the
reference parser (via r7_tree.py, which agrees with it on every sample and probe):

  ops       every operator and punctuation lexeme of Python, Rust, JS/TS, Go and Java
            (data/round-7/lexemes.tsv) in seven positions;
  literals  the literal and comment forms those languages define;
  shapes    one statement per keyword TRAMA shares with one of them, written as that
            language writes it.

Each mutant gets one of: rejected; parses, same reading (the tree is the one the donor
text means, with TRAMA's own operator); parses, other reading. An other reading is
then split by whether it drops a pure value as a statement, which TRAMA-02 §3 makes
error T2007 once a checker exists.

    python3 r7_screen.py > data/round-7/screen.tsv
"""
from __future__ import annotations

import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import r7_tree  # noqa: E402

HOST = "fn f(a: Int, b: Int, xs: [Int]) -> Int {\n  var x = 0\n  x = 1\n%s\n  return x\n}\n"

POSITIONS = {
    "infix": "  x = a {L} b",
    "prefix": "  x = {L} a",
    "postfix": "  x = a {L}",
    "statement": "  x {L} b",
    "line_start": "  x = a\n    {L} b",
    "line_end": "  x = a {L}\n    b",
    "stmt_start": "  {L} a",
}

# Readings TRAMA's own operators give in each position, as the donor text means them.
def expected(pos: str, lex: str):
    a, b, x = ("name", "a"), ("name", "b"), ("name", "x")
    binop = None
    if lex in r7_tree.ce.COMPARISON:
        binop = ("compare", a, b)
    elif lex in r7_tree.ce.BINDING_POWER and lex not in ("|>", "catch", "implies"):
        binop = ("binary", lex, a, b)
    one = ("assign", "=", x, ("literal", "1"))
    if pos in ("infix", "line_end", "line_start") and binop:
        return [one, ("assign", "=", x, binop)]
    if pos == "prefix" and lex in ("-", "!"):
        return [one, ("assign", "=", x, ("unary", lex, a))]
    if pos == "statement" and lex in r7_tree.ce.ASSIGN_OPS:
        return [one, ("assign", lex, x, b)]
    if pos == "stmt_start" and lex in ("-", "!"):
        return [one, ("expr", ("unary", lex, a))]
    if pos == "stmt_start" and binop:
        # A line that starts with a binary operator continues the line before it.
        first = ("literal", "1")
        cont = ("compare", first, a) if binop[0] == "compare" else ("binary", lex, first, a)
        return [("assign", "=", x, cont)]
    return None


# Literal and comment forms, each with the languages that define it and what it means there.
LITERALS = [
    # numbers
    ("0x1F", "py,rs,js,go,java", "hexadecimal 31"),
    ("0o17", "py,rs,js,go", "octal 15"),
    ("0b101", "py,rs,js,go,java", "binary 5"),
    ("017", "go,java,c", "octal 15 (an error in Python 3 and JS modules)"),
    ("08", "go,java,c", "an error (8 is not an octal digit)"),
    ("1e3", "py,rs,js,go,java", "float 1000"),
    ("1E3", "py,rs,js,go,java", "float 1000"),
    ("1.5e-3", "py,rs,js,go,java", "float 0.0015"),
    (".5", "py,js,go,java", "float 0.5"),
    ("5.", "py,js,go,java", "float 5.0"),
    ("1_000", "py,rs,js,go,java", "1000"),
    ("1000_", "rs", "1000"),
    ("5u8", "rs", "5 as u8"),
    ("5i64", "rs", "5 as i64"),
    ("5usize", "rs", "5 as usize"),
    ("2.5f32", "rs", "2.5 as f32"),
    ("5L", "java", "5 as long"),
    ("5l", "java", "5 as long"),
    ("5f", "java", "5.0 as float"),
    ("5d", "java", "5.0 as double"),
    ("5D", "java", "5.0 as double"),
    ("10n", "js", "BigInt 10"),
    ("5j", "py", "imaginary 5j"),
    ("5i", "go", "imaginary 5i"),
    # text
    ("'a'", "rs,go,java", "the character a (a string in Python and JS)"),
    ("'abc'", "py,js", "the string abc"),
    ('"a\\x41"', "py,rs,js,go", "the string aA"),
    ('"\\u0041"', "py,js,go,java", "the string A"),
    ('"\\u{41}"', "rs,js", "the string A"),
    ('"a\\qb"', "-", "an unknown escape: an error in Rust and Go"),
    ('r"a\\d"', "py,rs", "the raw string a\\d"),
    ('b"ab"', "py,rs", "bytes ab"),
    ('f"{a}"', "py", "the string of a"),
    ("`ab`", "js,go", "the string ab"),
    ('"""ab"""', "py,java", "the string ab"),
    ('"a" "b"', "py,c", "the string ab (adjacent literals join)"),
    ('"{a}"', "py,rs,js,go,java", "the text {a}, braces included"),
    ('"${a}"', "js", "inside backticks only; in double quotes the text ${a}"),
]

# A comment after a complete statement, and a comment that ends a line inside one.
COMMENTS = [
    ("# note", "py", "a comment"),
    ("// note", "rs,js,go,java", "a comment"),
    ("/// note", "rs", "a doc comment"),
    ("/* note */", "rs,js,go,java", "a comment"),
    ("/** note */", "js,java", "a doc comment"),
    ("-- note", "sql", "a comment (SQL; not one of the five)"),
]

# One statement per keyword TRAMA shares with a donor, written the donor's way.
SHAPES = [
    ("py", "if", "  if a > b: x = a"),
    ("py", "if", "  x = a if a > b else b"),
    ("py", "while", "  while a > 0: x += 1"),
    ("py", "for", "  for v in xs: x += v"),
    ("py", "with", "  with a as v: x = v"),
    ("py", "match", "  match a:\n    case 1: x = 2"),
    ("py", "in", "  x = a in xs"),
    ("py", "return", "  return a, b"),
    ("py", "-", "  x = not a"),
    ("py", "-", "  x = a and b"),
    ("py", "-", "  x = a or b"),
    ("py", "-", "  x = a is b"),
    ("py", "-", "  x = a ** 2"),
    ("py", "-", "  x = a // b"),
    ("py", "-", "  x = -a ** 2"),
    ("py", "-", "  x = a < b < 9"),
    ("py", "-", "  x = xs[-1]"),
    ("py", "-", "  x = xs[1:]"),
    ("py", "-", "  a, b = b, a"),
    ("py", "-", "  x = (a\n    - b)"),
    ("py", "-", "  x = [v for v in xs]"),
    ("rs", "let", "  let x = a;"),
    ("rs", "if", "  x = if a > b { a } else { b };"),
    ("rs", "match", "  x = match a { 1 => 2, _ => 3 };"),
    ("rs", "for", "  for v in 0..9 { x += v }"),
    ("rs", "return", "  return a;"),
    ("rs", "-", "  x = a as Int"),
    ("rs", "-", "  x = a.max(b)"),
    ("rs", "-", "  x = -a.abs()"),
    ("rs", "-", "  x = xs.len()"),
    ("js", "for", "  for (const v of xs) { x += v }"),
    ("js", "try", "  try { x = a } catch (e) { x = b }"),
    ("js", "-", "  x = a === b ? a : b"),
    ("js", "-", "  x = a ?? b"),
    ("js", "-", "  x = a\n  (b)"),
    ("js", "-", "  x = a\n  [b]"),
    ("js", "-", "  x = a\n  ;[1, 2]"),
    ("js", "-", "  x = typeof a"),
    ("js", "-", "  x++"),
    ("js", "-", "  --x"),
    ("js", "-", "  ++x"),
    ("go", "for", "  for i := 0; i < 9; i++ { x += i }"),
    ("go", "if", "  if v := a; v > b { x = v }"),
    ("go", "-", "  x := a"),
    ("java", "for", "  for (int i = 0; i < 9; i++) { x += i; }"),
    ("java", "-", "  x = (int) a"),
    ("java", "-", "  x = a >>> 1"),
    ("java", "-", "  x = a & 1"),
]


def run(body: str):
    try:
        return "ok", r7_tree.statements(HOST % body)
    except r7_tree.SyntaxProblem as problem:
        return "rejected", problem.message


def middle(stmts):
    """The statements between `var x = 0` and the final `return x`.

    The line `x = 1` is kept in the reading: a mutant that starts a line with an
    operator may join it, which is how TRAMA, Rust and JavaScript read such a line."""
    return stmts[1:-1]


def show(node) -> str:
    if isinstance(node, tuple):
        if node and node[0] == "name":
            return node[1]
        return "(" + " ".join(show(n) for n in node) + ")"
    if isinstance(node, list):
        return "[" + "; ".join(show(n) for n in node) + "]"
    return str(node)


def classify(stmts, want):
    mid = middle(stmts)
    if want is not None and mid == want:
        return "same"
    dropped = any(s[0] == "expr" for s in mid)
    return "other_dropped" if dropped else "other"


def main():
    lexemes = []
    for line in (HERE.parent / "data" / "round-7" / "lexemes.tsv").read_text().splitlines():
        lex, langs = line.split("\t")
        lexemes.append((lex, langs))
    print("family\titem\tlangs\tposition\tresult\treading_or_message")
    for lex, langs in lexemes:
        for pos, tpl in POSITIONS.items():
            status, out = run(tpl.replace("{L}", lex))
            if status == "rejected":
                print(f"ops\t{lex}\t{langs}\t{pos}\trejected\t{out}")
            else:
                print(f"ops\t{lex}\t{langs}\t{pos}\t{classify(out, expected(pos, lex))}\t{show(middle(out))}")
    for lit, langs, meaning in LITERALS:
        status, out = run(f"  x = {lit}")
        want = [("assign", "=", ("name", "x"), ("literal", "1")), ("assign", "=", ("name", "x"), ("literal", lit))]
        res = status if status == "rejected" else classify(out, want)
        print(f"literals\t{lit}\t{langs}\t{meaning}\t{res}\t{out if status == 'rejected' else show(middle(out))}")
    for com, langs, meaning in COMMENTS:
        for pos, tpl in (("end_of_line", "  x = a + b {C}"), ("inside", "  x = a {C}\n    + b")):
            status, out = run(tpl.replace("{C}", com))
            want = [("assign", "=", ("name", "x"), ("literal", "1")),
                    ("assign", "=", ("name", "x"), ("binary", "+", ("name", "a"), ("name", "b")))]
            res = status if status == "rejected" else classify(out, want)
            print(f"comments\t{com}\t{langs}\t{pos}\t{res}\t{out if status == 'rejected' else show(middle(out))}")
    for langs, kw, text in SHAPES:
        status, out = run(text)
        res = status if status == "rejected" else classify(out, None)
        print(f"shapes\t{text.strip()!r}\t{langs}\t{kw}\t{res}\t{out if status == 'rejected' else show(middle(out))}")


if __name__ == "__main__":
    main()
