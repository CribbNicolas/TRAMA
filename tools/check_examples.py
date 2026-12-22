#!/usr/bin/env python3
"""Provisional syntax checker for the TRAMA grammar of spec/TRAMA-01-Grammar.md: v0.1 with the
syntax the creator decided for a first implementation (T-012): `let`, a required return type on
`fn`, and three lexical forms refused (`--`, a number with a leading zero, an unknown escape).

It parses, and does not type-check, every `.trama` file in the repository and every
fenced block tagged `trama` in the repository's Markdown files. Blocks tagged
`trama-invalid` must fail to parse. Every case of tools/grammar_cases.py must give what it
says, and every rule used in the EBNF of TRAMA-01 must be defined there exactly once. It is a single-pass recursive-descent and Pratt
parser, written the way the real one is meant to be (ADR-0002), so that the grammar
in the spec is known to be parseable that way.

Usage: python3 tools/check_examples.py [repo_root]
Exit code: 0 if every sample behaves as tagged, 1 otherwise.
"""
from __future__ import annotations

import pathlib
import re
import sys

KEYWORDS = {
    "fn", "type", "law", "plan", "tool", "let", "var", "if", "else", "match", "for", "in",
    "while", "break", "continue", "return", "fail", "try", "catch", "with", "implies",
    "distinct", "true", "false",
}

TOKEN_RE = re.compile(
    r"""
    (?P<ws>[ \t]+)
  | (?P<nl>\r?\n)
  | (?P<comment>//[^\n]*)
  | (?P<dminus>--)
  | (?P<string>"(?:\\.|[^"\\\n])*")
  | (?P<hole>\?(?:[a-z_][a-z0-9_]*)?)
  | (?P<name>[a-z_][a-z0-9_]*)
  | (?P<typename>[A-Z][A-Za-z0-9]*)
  | (?P<op>\|>|=>|->|==|!=|<=|>=|&&|\|\||\+=|-=|\*=|/=|[()\[\]{},:.=+\-*/%<>!|;\#@])
    """,
    re.X | re.ASCII,
)
INT_RE = re.compile(r"\d[\d_]*", re.ASCII)
LEADING_ZERO_RE = re.compile(r"0[\d_]", re.ASCII)
DIGITS = set("0123456789")
WORD = set("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_")
HEX = set("0123456789abcdef")
UNITS = ("ms", "min", "s", "h", "d")
UNIT_LIST = "`ms`, `s`, `min`, `h` and `d`"
ESCAPES = {'"', "\\", "n", "t", "r", "{", "}"}
ESCAPE_LIST = '`\\"` `\\\\` `\\n` `\\t` `\\r` `\\{` `\\}` `\\u{XXXX}`'

# Unicode's category Cf, as of Unicode 16.0, as ranges; the Rust lexer holds the same table
# (crates/core/src/lexer.rs), and tools/check_lexer.py compares the two on every one of them.
FORMAT = [
    (0x00AD, 0x00AD), (0x0600, 0x0605), (0x061C, 0x061C), (0x06DD, 0x06DD), (0x070F, 0x070F),
    (0x0890, 0x0891), (0x08E2, 0x08E2), (0x180E, 0x180E), (0x200B, 0x200F), (0x202A, 0x202E),
    (0x2060, 0x2064), (0x2066, 0x206F), (0xFEFF, 0xFEFF), (0xFFF9, 0xFFFB), (0x110BD, 0x110BD),
    (0x110CD, 0x110CD), (0x13430, 0x1343F), (0x1BCA0, 0x1BCA3), (0x1D173, 0x1D17A),
    (0xE0001, 0xE0001), (0xE0020, 0xE007F),
]
UNICODE_VERSION = "16.0.0"


def is_control(c: str) -> bool:
    """Unicode's category Cc."""
    return ord(c) < 0x20 or 0x7F <= ord(c) <= 0x9F


def is_format(c: str) -> bool:
    """Unicode's category Cf."""
    return any(low <= ord(c) <= high for low, high in FORMAT)


def reorders(c: str) -> bool:
    """The characters that reorder text on screen (TRAMA-01 §2, "Text that reorders")."""
    return 0x202A <= ord(c) <= 0x202E or 0x2066 <= ord(c) <= 0x2069


def hidden_in_string(c: str) -> bool:
    """A character a string holds only as an escape: Cc, Cf, Zl and Zp (TRAMA-01 §2)."""
    return is_control(c) or is_format(c) or c in "  "


def refused_in_comment(c: str) -> bool:
    """Cc but the tab, Zl, Zp, and the characters that reorder text (TRAMA-01 §2)."""
    return (is_control(c) and c != "\t") or c in "  " or reorders(c)


def why_refused(c: str) -> str:
    if reorders(c):
        return "it reorders the text a reviewer sees"
    if c in "  ":
        return "an editor shows it as a line break"
    return "a reviewer cannot see it"


def escape_of(c: str) -> str:
    return {"\t": "\\t", "\r": "\\r", "\n": "\\n"}.get(c, f"\\u{{{ord(c):X}}}")


def check_number(text: str, line: int, col: int):
    """An integer, float or duration may not start with `0` followed by a digit or `_` (T1014)."""
    if LEADING_ZERO_RE.match(text):
        digits = INT_RE.match(text).group()
        decimal = str(int(digits.replace("_", "")))
        octal = digits.replace("_", "")
        octal = (f", or {int(octal, 8)} as the octal number some languages read"
                 if set(octal) <= set("01234567") and int(octal, 8) != int(decimal) else "")
        meaning = f"could mean {decimal}{octal}" if octal else f"reads as {decimal}"
        rest = text[len(digits):]
        raise SyntaxProblem(f"a number cannot start with `0` followed by a digit or `_`: `{digits}` {meaning}; "
                            f"write `{decimal}{rest}`", line, col, "T1014")


def scan_digits(src: str, pos: int) -> int:
    """The end of `[0-9][0-9_]*` from `pos`, where a digit is."""
    end = pos + 1
    while end < len(src) and (src[end] in DIGITS or src[end] == "_"):
        end += 1
    return end


def read_number(src: str, pos: int, after_dot: bool, line: int, line_start: int) -> tuple[str, int]:
    """The kind and end of the number at `pos` (TRAMA-01 §2), or T1014 or T1017."""
    def col(at: int) -> int:
        return at - line_start + 1

    if after_dot:
        end = pos
        while end < len(src) and src[end] in DIGITS:
            end += 1
        if end < len(src) and src[end] in WORD:
            raise SyntaxProblem(f"after `.` only a field name or a plain integer is read, and `{src[pos:end]}` "
                                f"is followed by `{src[end]}`: a tuple index is digits only", line, col(end), "T1017")
        return "int", end
    kind, end = "int", scan_digits(src, pos)
    unit = next((u for u in UNITS if src.startswith(u, end)), None)
    if unit:
        kind, end = "duration", end + len(unit)
    else:
        if src[end : end + 1] == "." and src[end + 1 : end + 2] in DIGITS and end + 1 < len(src):
            kind, end = "float", scan_digits(src, end + 1)
        if src[end : end + 1] in ("e", "E") and end < len(src):
            k = end + 1
            if src[k : k + 1] in ("+", "-") and k < len(src):
                k += 1
            if k < len(src) and src[k] in DIGITS:
                while k < len(src) and src[k] in DIGITS:
                    k += 1
                kind, end = "float", k
    text = src[pos:end]
    check_number(text, line, col(pos))
    for k in range(pos, end):
        if src[k] == "_" and not (k + 1 < len(src) and src[k + 1] in DIGITS):
            raise SyntaxProblem("`_` stands only between two digits in a number: `1_000`", line, col(k), "T1017")
    if end < len(src) and src[end] in WORD:
        c = src[end]
        if kind == "float" and src.startswith(UNITS, end):
            why = "a duration is an integer with a unit: `1500ms`, not `1.5s`"
        elif c in "eE":
            why = "an exponent is `e` and digits: `1.5e3`"
        else:
            why = f"put a space or an operator between them; the units of a duration are {UNIT_LIST}"
        raise SyntaxProblem(f"a number cannot be followed by `{c}`: {why}", line, col(end), "T1017")
    if (kind == "int" and src[end : end + 1] == "." and src[end + 1 : end + 2] in ("e", "E")
            and src[end + 2 : end + 3] and src[end + 2] in "0123456789+-"):
        raise SyntaxProblem(f"an exponent needs digits before it, not `.`: write `{text}.0{src[end + 1]}` or "
                            f"`{text}{src[end + 1]}`", line, col(end), "T1017")
    return kind, end


def check_string(text: str, line: int, col: int):
    """Every escape is on the list of TRAMA-01 §2 (T1015), and no character is raw that must be an
    escape (T1019)."""
    i = 1
    while i < len(text) - 1:
        if text[i] != "\\":
            if hidden_in_string(text[i]):
                c = text[i]
                raise SyntaxProblem(f"U+{ord(c):04X} cannot be written raw in a string: {why_refused(c)}; "
                                    f"write `{escape_of(c)}`", line, col + i, "T1019")
            i += 1
            continue
        nxt = text[i + 1]
        if nxt == "u":
            m = re.match(r"u\{[0-9A-Fa-f]{1,6}\}", text[i + 1 :])
            if not m:
                raise SyntaxProblem("`\\u` takes one to six hexadecimal digits in braces: `\\u{41}`", line, col + i,
                                    "T1015")
            value = int(m.group()[2:-1], 16)
            if value > 0x10FFFF or 0xD800 <= value <= 0xDFFF:
                raise SyntaxProblem(f"`\\{m.group()}` is not a Unicode scalar value: text holds U+0000 to U+D7FF "
                                    f"and U+E000 to U+10FFFF", line, col + i, "T1015")
            i += 1 + len(m.group())
            continue
        if nxt not in ESCAPES:
            fix = ""
            hexa = re.match(r"x([0-9A-Fa-f]{2})", text[i + 1 :])
            if hexa:
                fix = f"; for this character write `\\u{{{hexa.group(1).upper()}}}`"
            raise SyntaxProblem(f"unknown escape `\\{nxt}` in a string: the escapes are {ESCAPE_LIST}{fix}",
                                line, col + i, "T1015")
        i += 2


def check_comment(text: str, line: int, col: int):
    """A comment holds no character that TRAMA-01 §2 refuses there (T1019)."""
    for i, c in enumerate(text):
        if refused_in_comment(c):
            raise SyntaxProblem(f"U+{ord(c):04X} cannot be in a comment: {why_refused(c)}; remove it",
                                line, col + i, "T1019")

# A token that starts a line continues the previous expression only if it is one of these.
CONTINUATION = {
    "|>", ".", "&&", "||", "==", "!=", "<", "<=", ">", ">=", "+", "*", "/", "%",
    "catch", "implies", "with",
}
BINDING_POWER = {
    "catch": 1, "implies": 2, "||": 3, "&&": 4,
    "==": 5, "!=": 5, "<": 5, "<=": 5, ">": 5, ">=": 5,
    "|>": 6, "+": 7, "-": 7, "*": 8, "/": 8, "%": 8,
}
COMPARISON = {"==", "!=", "<", "<=", ">", ">="}
ARITHMETIC = {"+", "-", "*", "/", "%"}
UNARY_BP = 9
MAX_NESTING = 256  # TRAMA-01 §11
# The limit is reached long before Python's own, which a deep text would otherwise hit first.
sys.setrecursionlimit(max(sys.getrecursionlimit(), 50_000))
POSTFIX_BP = 10
ASSIGN_OPS = {"=", "+=", "-=", "*=", "/="}
LITERAL_KINDS = {"int", "float", "string", "duration"}


class SyntaxProblem(Exception):
    """An error, with its code of TRAMA-03 §4.2 and its position."""

    def __init__(self, message: str, line: int, col: int, code: str = "T1001"):
        super().__init__(message)
        self.message, self.line, self.col, self.code = message, line, col, code


class Token:
    __slots__ = ("kind", "text", "line", "col", "newline_before")

    def __init__(self, kind: str, text: str, line: int, col: int, newline_before: bool):
        self.kind, self.text, self.line, self.col = kind, text, line, col
        self.newline_before = newline_before

    def __repr__(self) -> str:
        return f"{self.kind}:{self.text!r}@{self.line}:{self.col}"


def tokenize(src: str) -> list[Token]:
    tokens: list[Token] = []
    pos, line, line_start, newline = 0, 1, 0, False
    if src.startswith("﻿"):
        raise SyntaxProblem("the text starts with a byte order mark (U+FEFF): remove it; TRAMA text is UTF-8 "
                            "without one", 1, 1)
    while pos < len(src):
        col = pos - line_start + 1
        ch = src[pos]
        after_dot = bool(tokens) and tokens[-1].text == "." and tokens[-1].kind == "op"
        if ch in DIGITS:
            kind, end = read_number(src, pos, after_dot, line, line_start)
            text = src[pos:end]
        elif ch == "@" and len(src) - pos > 4 and all(c in HEX for c in src[pos + 1 : pos + 5]):
            end = pos + 1
            while end < len(src) and src[end] in HEX:
                end += 1
            if end < len(src) and src[end] in WORD:
                raise SyntaxProblem(f"a hash is `@` and four or more lowercase hexadecimal digits, and `{src[end]}` "
                                    f"follows them", line, end - line_start + 1, "T1018")
            kind, text = "hash", src[pos:end]
        elif ch == "\r" and src[pos + 1 : pos + 2] != "\n":
            raise SyntaxProblem("a carriage return (U+000D) not followed by a line feed: a line ends with `\\n` "
                                "or `\\r\\n`", line, col)
        else:
            m = TOKEN_RE.match(src, pos)
            if not m:
                c = src[pos]
                named = "" if c.isascii() and c.isprintable() else f" (U+{ord(c):04X})"
                raise SyntaxProblem(f"unexpected character `{c}`{named}", line, col)
            kind, text = m.lastgroup, m.group()
        if kind == "dminus":
            raise SyntaxProblem("`--` is not an operator: TRAMA has no decrement, prefix or postfix, and `--` "
                                "is not a comment as in SQL; write `x -= 1` or `x - 1`, or `-(-x)` for a "
                                "double negation", line, col, "T1013")
        if kind == "comment":
            if text.endswith("\r") and src[pos + len(text) : pos + len(text) + 1] == "\n":
                text = text[:-1]  # the `\r` of a `\r\n`
            check_comment(text, line, col)
        if kind == "string":
            check_string(text, line, col)
        end = pos + len(text)
        if kind == "nl":
            newline, line, line_start = True, line + 1, end
        elif kind not in ("ws", "comment"):
            if kind == "name" and text in KEYWORDS:
                kind = "kw"
            tokens.append(Token(kind, text, line, col, newline))
            newline = False
        pos = end
    tokens.append(Token("eof", "", line, pos - line_start + 1, True))
    return tokens


class Parser:
    def __init__(self, src: str, depth: int = 0, links: int = 0):
        self.toks = tokenize(src)
        self.i = 0
        self.depth = depth        # levels of nesting, counted as TRAMA-01 §11 says
        self.links = links        # how many of them are links of a chain
        self.flat = [False]       # newlines are insignificant inside ( ) and [ ]
        self.implicit = [False]   # inside an argument that started with `.`
        self.no_lambda = [False]  # inside a match guard

    # --- token helpers -------------------------------------------------------------------
    def peek(self, k: int = 0) -> Token:
        return self.toks[min(self.i + k, len(self.toks) - 1)]

    def next(self) -> Token:
        tok = self.toks[self.i]
        if tok.kind != "eof":
            self.i += 1
        return tok

    def at(self, text: str) -> bool:
        tok = self.peek()
        return tok.kind in ("op", "kw") and tok.text == text

    def fail(self, message: str, tok: Token | None = None, code: str = "T1001"):
        tok = tok or self.peek()
        raise SyntaxProblem(message, tok.line, tok.col, code)

    def enter(self, link: bool = False):
        """One more level of nesting, or T1002. A link of a chain wraps what was read before it."""
        self.depth += 1
        self.links += link
        if self.depth > MAX_NESTING:
            if self.links:
                self.fail(f"nesting deeper than the limit of {MAX_NESTING} levels, {self.links} of them the links "
                          f"of a chain, each of which wraps what is before it; bind part of the chain with `let`",
                          code="T1002")
            self.fail(f"nesting deeper than the limit of {MAX_NESTING} levels; lift the inner part into a "
                      f"binding or a function", code="T1002")

    def expect(self, text: str) -> Token:
        if not self.at(text):
            found = self.peek().text or "end of input"
            self.fail(f"expected `{text}`, found `{found}`")
        return self.next()

    def expect_kind(self, kind: str, what: str) -> Token:
        if self.peek().kind != kind:
            found = self.peek().text or "end of input"
            self.fail(f"expected {what}, found `{found}`")
        return self.next()

    def push(self, flat: bool, implicit: bool = False):
        self.flat.append(flat)
        self.implicit.append(implicit)
        self.no_lambda.append(False)

    def pop(self):
        self.flat.pop()
        self.implicit.pop()
        self.no_lambda.pop()

    def starts_new_line(self, tok: Token) -> bool:
        return tok.newline_before and not self.flat[-1]

    def statement_ends(self) -> bool:
        tok = self.peek()
        return tok.kind == "eof" or self.at(";") or self.at("}") or self.starts_new_line(tok)

    def separator(self):
        if self.at(";"):
            while self.at(";"):
                self.next()
            return
        tok = self.peek()
        if tok.kind == "eof" or self.at("}") or self.starts_new_line(tok):
            return
        self.fail(f"expected a new line or `;`, found `{tok.text}`")

    # --- program and declarations --------------------------------------------------------
    def program(self):
        while self.at(";"):
            self.next()
        while self.peek().kind != "eof":
            self.item()
            self.separator()

    def item(self):
        tok = self.peek()
        if tok.kind == "hash" or (tok.kind == "op" and tok.text == "@"):
            self.fail("annotations (`@name`) are reserved and not part of v0.1")
        if tok.kind == "kw" and tok.text in ("fn", "law", "tool"):
            return self.callable_decl(tok.text)
        if self.at("type"):
            return self.type_decl()
        if self.at("plan"):
            return self.plan_decl()
        return self.statement()

    def qname(self) -> str:
        parts = [self.expect_kind("name", "a name").text]
        while self.at(".") and self.peek(1).kind == "name" and not self.starts_new_line(self.peek()):
            self.next()
            parts.append(self.next().text)
        return ".".join(parts)

    def callable_decl(self, keyword: str):
        self.next()
        self.qname()
        self.expect("(")
        self.params()
        self.expect(")")
        if keyword == "tool":
            self.expect("->")
            self.type()
            self.effects()
            return
        if keyword == "fn":
            if not self.at("->"):
                found = self.peek().text or "end of input"
                self.fail(f"a `fn` needs its return type after the parameters, found `{found}`: write "
                          f"`-> Type`, or `-> ()` when it returns nothing", code="T1016")
            self.next()
            self.type()
            if self.at("!"):
                self.effects()
        if keyword == "law" and self.at("->"):
            self.fail("a `law` has no return type: it is a `Bool`; remove `-> ...`")
        if self.at("="):
            self.next()
            self.expr()
        elif self.at("{"):
            self.block()
        else:
            self.fail(f"expected `=` or a block after the `{keyword}` header")

    def params(self):
        self.push(flat=True)
        while not self.at(")"):
            self.expect_kind("name", "a parameter name")
            self.expect(":")
            self.type()
            if self.at(","):
                self.next()
            else:
                break
        self.pop()

    def effects(self):
        self.expect("!")
        self.expect("{")
        self.push(flat=True)
        while not self.at("}"):
            if self.at("fail"):
                self.next()
                self.type()
            else:
                self.qname()
            if self.at(","):
                self.next()
            else:
                break
        self.pop()
        self.expect("}")

    def type(self):
        self.enter()
        self.type_inner()
        self.depth -= 1

    def type_inner(self):
        tok = self.peek()
        if self.at("("):
            self.next()
            self.push(flat=True)
            count = 0
            while not self.at(")"):
                self.type()
                count += 1
                if self.at(","):
                    self.next()
                else:
                    break
            self.pop()
            self.expect(")")
            if self.at("->"):
                self.next()
                self.type()
                if self.at("!") and self.peek(1).text == "{":
                    self.effects()
            elif count == 1:
                self.fail("a parenthesised type needs `->` (function) or at least two items (tuple)", tok)
            return
        if self.at("["):
            self.next()
            self.push(flat=True)
            self.type()
            self.pop()
            self.expect("]")
            return
        if tok.kind == "name":
            self.next()                      # type variable, or a namespace prefix
            while self.at(".") and self.peek(1).kind in ("name", "typename"):
                self.next()
                last = self.next()
                if last.kind == "typename":
                    self.type_args()
                    return
            return
        self.expect_kind("typename", "a type")
        self.type_args()

    def type_args(self):
        if self.at("[") and not self.starts_new_line(self.peek()):
            self.next()
            self.push(flat=True)
            while True:
                self.type()
                if self.at(","):
                    self.next()
                else:
                    break
            self.pop()
            self.expect("]")

    def type_decl(self):
        self.next()
        while self.peek().kind == "name" and self.peek(1).text == ".":
            self.next()                      # namespace prefix: `type shop.Order(...)`
            self.next()
        self.expect_kind("typename", "a type name")
        if self.at("["):
            self.next()
            self.push(flat=True)
            while True:
                self.expect_kind("name", "a type variable")
                if self.at(","):
                    self.next()
                else:
                    break
            self.pop()
            self.expect("]")
        if self.at("("):
            self.next()
            self.fields()
            self.expect(")")
            return
        self.expect("=")
        if self.at("distinct"):
            self.next()
            self.type()
            return
        first, second = self.peek(), self.peek(1)
        if self.at("|") or (first.kind == "typename" and second.kind == "op" and (
                second.text == "|" or (second.text == "(" and not self.starts_new_line(second)))):
            return self.sum_type()
        self.type()
        if self.at("|"):
            self.fail("a variant of a sum is a type name, with its fields in `( )`, and what is before this `|` "
                      "is a type: give it a variant, as in `| V(Map[Str, Int])`")
        if not self.statement_ends():
            self.fail(f"an alias ends after its type, and `{self.peek().text}` follows it: a sum separates its "
                      f"variants with `|`, as in `type T = A | B`")

    def fields(self):
        self.push(flat=True)
        while not self.at(")"):
            self.expect_kind("name", "a field name")
            self.expect(":")
            self.type()
            if self.at(","):
                self.next()
            else:
                break
        self.pop()

    def sum_type(self):
        bars = 0
        if self.at("|"):
            self.next()
            bars += 1
        self.variant()
        while self.at("|"):
            self.next()
            bars += 1
            self.variant()
        if bars == 0:
            self.fail("a sum type with one variant needs a leading `|`")

    def variant(self):
        self.expect_kind("typename", "a variant name")
        if self.at("(") and not self.starts_new_line(self.peek()):
            self.next()
            if self.peek().kind == "name" and self.peek(1).text == ":":
                self.fields()
            else:
                self.push(flat=True)
                while not self.at(")"):
                    self.type()
                    if self.at(","):
                        self.next()
                    else:
                        break
                self.pop()
            self.expect(")")

    def plan_decl(self):
        self.next()
        self.qname()
        self.expect("{")
        self.push(flat=False)
        while not self.at("}"):
            while True:
                self.expect_kind("name", "a plan target")
                if self.at("#"):
                    self.next()
                    self.expect_kind("int", "an occurrence number")
                if self.at(","):
                    self.next()
                else:
                    break
            self.expect(":")
            self.expect_kind("name", "a plan directive")
            self.directive_args()
            while self.peek().kind == "name" and not self.starts_new_line(self.peek()):
                self.next()
                self.directive_args()
            self.separator()
        self.pop()
        self.expect("}")

    def directive_args(self):
        if self.at("(") and not self.starts_new_line(self.peek()):
            self.next()
            self.arguments(")")

    # --- statements ----------------------------------------------------------------------
    def block(self):
        self.expect("{")
        self.push(flat=False)
        while self.at(";"):
            self.next()
        while not self.at("}"):
            if self.peek().kind == "eof":
                self.fail("unclosed block")
            self.statement()
            self.separator()
        self.pop()
        self.expect("}")
        return ("block",)

    def statement(self):
        tok = self.peek()
        if self.at("let"):
            self.next()
            self.pattern()
            self.expect("=")
            self.expr()
        elif self.at("var"):
            self.next()
            self.expect_kind("name", "a variable name")
            self.expect("=")
            self.expr()
        elif self.at("for"):
            self.next()
            self.pattern()
            self.expect("in")
            self.expr()
            self.block()
        elif self.at("while"):
            self.next()
            self.expr()
            self.block()
        elif self.at("return"):
            self.next()
            if not self.statement_ends():
                self.expr()
        elif self.at("break") or self.at("continue"):
            self.next()
        else:
            target = self.expr()
            nxt = self.peek()
            if nxt.kind == "op" and nxt.text in ASSIGN_OPS and not self.starts_new_line(nxt):
                destructures = target[0] == "tuple" and self.is_parameter(target)
                if destructures and nxt.text != "=":
                    self.fail("a tuple can only be bound with `=`", tok)
                if not destructures and not self.is_place(target):
                    self.fail("the left side of `=` must be a name, a field, an index or a tuple of names", tok)
                self.next()
                self.expr()

    def is_place(self, node) -> bool:
        if node[0] == "name":
            return True
        if node[0] in ("field", "index"):
            return self.is_place(node[1])
        return False

    # --- expressions ---------------------------------------------------------------------
    def expr(self, min_bp: int = 0):
        self.enter()
        marked = self.at("try")
        if marked:
            if min_bp != 0:
                self.fail("`try` must start the expression; put the operand in parentheses")
            self.next()
        left = self.prefix()
        depth, links = self.depth, self.links
        after_pipe = False
        while True:
            tok = self.peek()
            if tok.kind == "eof":
                break
            text = tok.text
            if self.starts_new_line(tok) and text not in CONTINUATION:
                break
            if after_pipe and ((tok.kind == "op" and text in ("(", "[", ".")) or (tok.kind == "kw" and text == "with")):
                example = {"(": "(c)", "[": "[0]", ".": ".len()", "with": " with (c: d)"}[text]
                self.fail(f"`{text}` after a pipeline stage would apply to the whole pipeline, not to the stage: "
                          f"put the pipeline in parentheses, as in `(a |> f(b)){example}`", tok, "T1021")
            if tok.kind == "op" and text == "(":
                self.next()
                left = ("call", left, self.arguments(")"))
            elif tok.kind == "op" and text == "[":
                self.next()
                self.push(flat=True)
                self.expr()
                self.pop()
                self.expect("]")
                left = ("index", left)
            elif tok.kind == "op" and text == ".":
                self.next()
                member = self.peek()
                if member.kind not in ("name", "typename", "int"):
                    self.fail("expected a field name or a tuple index after `.`")
                self.next()
                left = ("field", left, member.text)
            elif tok.kind == "kw" and text == "with":
                self.next()
                self.expect("(")
                named = self.arguments(")")
                if not named or any(name is None for name, _ in named):
                    self.fail("`with` takes named fields: `value with (field: expr)`", tok)
                left = ("with", left)
            elif text in BINDING_POWER and tok.kind in ("op", "kw"):
                power = BINDING_POWER[text]
                if power < min_bp:
                    break
                if after_pipe and text in ARITHMETIC:
                    self.fail("arithmetic after a pipeline stage needs parentheses", tok, "T1012")
                self.next()
                if text == "|>":
                    left = ("pipe", left, self.pipe_stage())
                    after_pipe = True
                    self.enter(link=True)
                    continue
                if text == "catch":
                    self.arms()
                    left = ("catch", left)
                elif text == "implies":
                    left = ("implies", left, self.expr(power))
                elif text in COMPARISON:
                    left = ("compare", left, self.expr(power + 1))
                    follow = self.peek()
                    if follow.text in COMPARISON and follow.kind == "op" and not (
                        self.starts_new_line(follow) and follow.text not in CONTINUATION
                    ):
                        self.fail("comparisons do not chain; combine them with `&&`", follow, "T1011")
                else:
                    left = ("binary", text, left, self.expr(power + 1))
            else:
                break
            after_pipe = False
            self.enter(link=True)
        self.depth, self.links = depth - 1, links
        return ("try", left) if marked else left

    def pipe_stage(self):
        tok = self.peek()
        if tok.kind == "hole":
            self.next()
            return ("stage",)
        if tok.kind not in ("name", "typename"):
            self.fail("the right side of `|>` must be a function call")
        self.next()
        while (self.at(".") and self.peek(1).kind in ("name", "typename")
               and not self.starts_new_line(self.peek())):  # a qualified name stays on its line, as `qname`
            self.next()
            self.next()
        if self.at("(") and not self.starts_new_line(self.peek()):
            self.next()
            self.arguments(")")
        return ("stage",)

    def arguments(self, close: str):
        self.push(flat=True)
        out = []
        while not self.at(close):
            name = None
            if self.peek().kind == "name" and self.peek(1).text == ":" and self.peek(1).kind == "op":
                name = self.next().text
                self.next()
            if self.at("."):
                self.implicit[-1] = True
                value = ("implicit_lambda", self.expr())
                self.implicit[-1] = False
            else:
                value = self.expr()
            out.append((name, value))
            if self.at(","):
                self.next()
            else:
                break
        self.pop()
        self.expect(close)
        return out

    def prefix(self):
        tok = self.peek()
        kind, text = tok.kind, tok.text
        if kind == "name":
            if self.peek(1).text == "=>" and self.peek(1).kind == "op" and not self.no_lambda[-1]:
                self.next()
                self.next()
                return ("lambda", self.expr())
            self.next()
            return ("name", text)
        if kind in LITERAL_KINDS:
            self.next()
            if kind == "string":
                self.interpolations(tok)
            return ("literal",)
        if kind == "typename":
            self.next()
            return ("ctor", text)
        if kind == "hole":
            self.next()
            return ("hole",)
        if kind == "kw":
            if text in ("true", "false"):
                self.next()
                return ("literal",)
            if text == "if":
                return self.if_expr()
            if text == "match":
                self.next()
                self.expr()
                self.arms()
                return ("match",)
            if text == "fail":
                self.next()
                return ("fail", self.expr(UNARY_BP))
            self.fail(f"`{text}` cannot start an expression")
        if kind == "op":
            if text == "(":
                return self.parenthesised()
            if text == "[":
                return self.list_or_map()
            if text == "{":
                return self.block()
            if text in ("-", "!"):
                self.next()
                return ("unary", self.expr(UNARY_BP))
            if text == ".":
                if not self.implicit[-1]:
                    self.fail("a leading `.` is only valid at the start of a call argument", code="T1020")
                self.next()
                member = self.peek()
                if member.kind not in ("name", "int"):
                    self.fail("expected a field name or a tuple index after `.`")
                self.next()
                return ("field", ("name", "<implicit>"), member.text)
        self.fail(f"expected an expression, found `{text or 'end of input'}`")

    def parenthesised(self):
        opening = self.next()
        self.push(flat=True, implicit=self.implicit[-1])
        items, comma = [], None
        while not self.at(")"):
            items.append(self.expr())
            comma = None
            if self.at(","):
                comma = self.next()
            else:
                break
        self.pop()
        self.expect(")")
        if self.at("=>") and not self.no_lambda[-1]:
            if not all(self.is_parameter(item) for item in items):
                self.fail("lambda parameters must be names or tuples of names", opening)
            self.next()
            return ("lambda", self.expr())
        if len(items) == 1:
            if comma:
                self.fail("`(a,)` is not a tuple: TRAMA has no tuple of one, where Python and Rust read one; "
                          "remove the comma", comma, "T1022")
            return items[0]
        return ("tuple", items)

    def is_parameter(self, node) -> bool:
        if node[0] == "name":
            return True
        return node[0] == "tuple" and all(self.is_parameter(item) for item in node[1])

    def list_or_map(self):
        self.next()
        self.push(flat=True)
        if self.at(":"):
            self.next()                      # [:] is the empty map
        elif not self.at("]"):
            self.expr()
            is_map = self.at(":")
            if is_map:
                self.next()
                self.expr()
            while self.at(","):
                self.next()
                if self.at("]"):
                    break
                self.expr()
                if is_map:
                    self.expect(":")
                    self.expr()
        self.pop()
        self.expect("]")
        return ("collection",)

    def if_expr(self):
        self.next()
        self.expr()
        self.block()
        if self.at("else"):
            self.next()
            if self.at("if"):
                self.enter(link=True)
                self.if_expr()
                self.depth -= 1
                self.links -= 1
            else:
                self.block()
        return ("if",)

    def arms(self):
        self.expect("{")
        self.push(flat=False)
        count = 0
        while not self.at("}"):
            if self.peek().kind == "eof":
                self.fail("unclosed arms")
            self.pattern()
            if self.at("if"):
                self.next()
                self.no_lambda[-1] = True
                self.expr()
                self.no_lambda[-1] = False
            self.expect("=>")
            self.expr()
            count += 1
            self.separator()
        self.pop()
        if count == 0:
            self.fail("at least one arm is required")
        self.expect("}")

    def pattern(self):
        self.enter()
        self.pattern_inner()
        self.depth -= 1

    def pattern_inner(self):
        tok = self.peek()
        if tok.kind == "name":
            self.next()
            return
        if tok.kind in LITERAL_KINDS or self.at("true") or self.at("false"):
            self.next()
            if tok.kind == "string":
                self.interpolations(tok, in_pattern=True)
            return
        if self.at("-") and self.peek(1).kind in ("int", "float", "duration"):
            self.next()
            self.next()
            return
        if tok.kind == "typename":
            self.next()
            if self.at(".") and self.peek(1).kind == "typename":
                self.next()
                self.next()
            if self.at("(") and not self.starts_new_line(self.peek()):
                self.next()
                self.push(flat=True)
                while not self.at(")"):
                    if self.peek().kind == "name" and self.peek(1).text == ":":
                        self.next()
                        self.next()
                    self.pattern()
                    if self.at(","):
                        self.next()
                    else:
                        break
                self.pop()
                self.expect(")")
            return
        if self.at("("):
            self.next()
            self.push(flat=True)
            count = 0
            while not self.at(")"):
                self.pattern()
                count += 1
                if self.at(","):
                    self.next()
                else:
                    break
            self.pop()
            self.expect(")")
            if count < 2:
                self.fail("a tuple pattern needs at least two items", tok)
            return
        self.fail(f"expected a pattern, found `{tok.text or 'end of input'}`")

    def interpolations(self, tok: Token, in_pattern: bool = False):
        """Reads the interpolations of a string. An error inside it is reported at its character."""
        body = tok.text[1:-1]

        def at(i: int) -> Token:  # a token for the character `i` of the body, for its position
            return Token("op", body[i], tok.line, tok.col + 1 + i, False)

        i = 0
        while i < len(body):
            ch = body[i]
            if ch == "\\":
                if body[i + 1 : i + 3] == "u{":
                    i = body.index("}", i) + 1
                else:
                    i += 2
                continue
            if ch == "}":
                self.fail("unescaped `}` in a string; write `\\}`", at(i))
            if ch == "{":
                if in_pattern:
                    self.fail("a pattern cannot compute, so a string in it has no interpolation: write `\\{` "
                              "for a brace, or bind the value and compare it in a guard, `s if s == \"{x}\" =>`",
                              at(i), "T1023")
                depth, j = 1, i + 1
                while j < len(body) and depth:
                    if body[j] == "\\":
                        j += 1
                    elif body[j] == "{":
                        depth += 1
                    elif body[j] == "}":
                        depth -= 1
                    j += 1
                if depth:
                    self.fail("unclosed `{` in a string; write `\\{` for a literal brace", at(i))
                try:
                    inner = Parser(body[i + 1 : j - 1], self.depth, self.links)
                    inner.expr()
                    if inner.peek().kind != "eof":
                        inner.fail("unexpected text after the interpolated expression")
                except SyntaxProblem as problem:
                    # Inside a string there is one line, so the inner column is moved by where it starts.
                    message = problem.message if problem.code in ("T1013", "T1014", "T1015", "T1017", "T1018") \
                        else f"in string interpolation: {problem.message}"
                    raise SyntaxProblem(message, tok.line, tok.col + 1 + i + problem.col, problem.code) from problem
                i = j
                continue
            i += 1


def parse(src: str):
    parser = Parser(src)
    parser.program()


FENCE_RE = re.compile(r"^(?P<indent>[ \t]*)```(?P<lang>[A-Za-z0-9_-]*)[ \t]*$")
SKIP_DIRS = {".git", "node_modules", ".trama", "_records"}
# The reference of a trial whose language is not the grammar's (T-027, part 3): a run records its hash, so
# it stays as the model saw it. `trama-lean.md` is not here: what it shows is in the grammar.
SKIP_FILES = {"docs/eval/variants/trama-typed.md"}


def markdown_blocks(path: pathlib.Path):
    lang, start, lines = None, 0, []
    for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        m = FENCE_RE.match(line)
        if m and lang is None:
            lang, start, lines = m.group("lang"), number, []
        elif m and lang is not None and m.group("lang") == "":
            yield lang, start, "\n".join(lines)
            lang = None
        elif lang is not None:
            lines.append(line)


def collect_samples(root: pathlib.Path) -> list[tuple[str, str, bool]]:
    """Every `.trama` file and every Markdown block tagged `trama` or `trama-invalid`:
    (label, source, must_parse)."""
    samples = []
    for path in sorted(root.rglob("*.trama")):
        if not SKIP_DIRS.intersection(path.parts):
            samples.append((str(path.relative_to(root)), path.read_text(encoding="utf-8"), True))
    for path in sorted(root.rglob("*.md")):
        if SKIP_DIRS.intersection(path.parts) or path.relative_to(root).as_posix() in SKIP_FILES:
            continue
        for lang, line, text in markdown_blocks(path):
            if lang in ("trama", "trama-invalid"):
                samples.append((f"{path.relative_to(root)}:{line}", text, lang == "trama"))
    return samples


# The names of §2's lexical table that the EBNF uses as terminals.
LEXICAL = {"name", "TypeName", "integer", "float", "duration", "string", "hole", "newline"}


def check_ebnf(root: pathlib.Path) -> list[str]:
    """Every rule used in the EBNF of TRAMA-01 is defined there exactly once."""
    text = (root / "spec/TRAMA-01-Grammar.md").read_text(encoding="utf-8")
    source = "\n".join(re.findall(r"```ebnf\n(.*?)```", text, re.S))
    source = re.sub(r'"[^"]*"', "", re.sub(r"\(\*.*?\*\)", "", source, flags=re.S))
    defined = re.findall(r"^\s*([A-Za-z_]+)\s*=", source, re.M)
    used = set(re.findall(r"\b([A-Za-z_]+)\b", source))
    problems = [f"the EBNF defines `{rule}` {defined.count(rule)} times" for rule in sorted(set(defined))
                if defined.count(rule) > 1]
    problems += [f"the EBNF uses `{rule}` and does not define it" for rule in sorted(used - set(defined) - LEXICAL)]
    problems += [f"the EBNF defines `{rule}`, a lexical class of §2" for rule in sorted(set(defined) & LEXICAL)]
    return problems


def check_cases() -> list[str]:
    """Each case of tools/grammar_cases.py gives what it says."""
    import grammar_cases
    problems = []
    for row, text, expected in grammar_cases.CASES:
        try:
            parse(text)
            got = "parses"
        except SyntaxProblem as problem:
            got = f"{problem.code} {problem.line}:{problem.col}"
        if got != expected and not (expected == "T1002" and got.startswith("T1002 ")):
            problems.append(f"row {row}: {text[:60]!r} gives {got}, and the row says {expected}")
    return problems


def main(argv: list[str]) -> int:
    root = pathlib.Path(argv[1] if len(argv) > 1 else ".").resolve()
    samples = collect_samples(root)
    failures = 0
    for label, text, must_parse in samples:
        try:
            parse(text)
            problem = None
        except SyntaxProblem as exc:
            problem = exc
        if must_parse and problem:
            failures += 1
            print(f"FAIL {label}: {problem.line}:{problem.col} {problem.message}")
        elif not must_parse and not problem:
            failures += 1
            print(f"FAIL {label}: tagged trama-invalid but it parses")
    valid = sum(1 for _, _, must in samples if must)
    print(f"{len(samples)} samples ({valid} valid, {len(samples) - valid} invalid), {failures} failed")
    import grammar_cases
    cases = check_cases()
    for line in cases:
        print(f"FAIL {line}")
    print(f"{len(grammar_cases.CASES)} decided cases, {len(cases)} failed")
    rules = check_ebnf(root)
    for line in rules:
        print(f"FAIL {line}")
    print(f"the EBNF of TRAMA-01: {len(rules)} problems")
    return 1 if failures or cases or rules else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
