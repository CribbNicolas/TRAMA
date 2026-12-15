#!/usr/bin/env python3
"""Round 7: parse TRAMA text with the reference parser and return a small tree.

The reference parser (tools/check_examples.py) checks syntax and keeps only part of
the tree. This module subclasses it, without changing it, so that each statement
comes back with its shape: what is assigned, which operator joins what, which
statements are bare expressions. It is a reading aid for the round-7 screen, not a
second parser: every accept or reject decision is the reference parser's own.

    python3 r7_tree.py FILE      prints the tree of FILE, or the syntax error
"""
from __future__ import annotations

import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
import check_examples as ce  # noqa: E402

SyntaxProblem = ce.SyntaxProblem


class TreeParser(ce.Parser):
    def span(self, start: int) -> str:
        return " ".join(t.text for t in self.toks[start:self.i])

    def prefix(self):
        start = self.i
        node = super().prefix()
        if node in (("literal",), ("collection",), ("match",), ("if",), ("hole",)):
            return (node[0], self.span(start))
        if node[0] == "unary":
            return ("unary", self.toks[start].text, node[1])
        return node

    def block(self):
        self.expect("{")
        self.push(flat=False)
        while self.at(";"):
            self.next()
        stmts = []
        while not self.at("}"):
            if self.peek().kind == "eof":
                self.fail("unclosed block")
            stmts.append(self.statement())
            self.separator()
        self.pop()
        self.expect("}")
        return ("block", stmts)

    def statement(self):
        tok = self.peek()
        start = self.i
        if self.at("var"):
            self.next()
            name = self.expect_kind("name", "a variable name").text
            self.expect("=")
            return ("var", name, self.expr())
        if self.at("for") or self.at("while"):
            super().statement()
            return ("loop", self.span(start))
        if self.at("return"):
            self.next()
            return ("return", None if self.statement_ends() else self.expr())
        if self.at("break") or self.at("continue"):
            self.next()
            return (tok.text,)
        target = self.expr()
        nxt = self.peek()
        if nxt.kind == "op" and nxt.text in ce.ASSIGN_OPS and not self.starts_new_line(nxt):
            destructures = target[0] == "tuple" and self.is_parameter(target)
            if destructures and nxt.text != "=":
                self.fail("a tuple can only be bound with `=`", tok)
            if not destructures and not self.is_place(target):
                self.fail("the left side of `=` must be a name, a field, an index or a tuple of names", tok)
            self.next()
            return ("assign", nxt.text, target, self.expr())
        return ("expr", target)

    def callable_decl(self, keyword: str):
        start = self.i
        self.next()
        name = self.qname()
        self.expect("(")
        self.params()
        self.expect(")")
        if keyword == "tool":
            self.expect("->")
            self.type()
            self.effects()
            return ("tool", name)
        if keyword == "fn":
            if self.at("->"):
                self.next()
                self.type()
            if self.at("!"):
                self.effects()
        if self.at("="):
            self.next()
            return (keyword, name, ("body", [("expr", self.expr())]))
        if self.at("{"):
            return (keyword, name, self.block())
        self.fail(f"expected `=` or a block after the `{keyword}` header")

    def item(self):
        start = self.i
        node = super().item()
        return node if node is not None else ("decl", self.span(start))

    def program(self):
        items = []
        while self.at(";"):
            self.next()
        while self.peek().kind != "eof":
            items.append(self.item())
            self.separator()
        return items


def tree(src: str):
    """The list of top-level items, or raises SyntaxProblem."""
    return TreeParser(src).program()


def statements(src: str):
    """Statements of the first function's body."""
    items = tree(src)
    for item in items:
        if item and item[0] == "fn":
            body = item[2]
            return body[1]
    return items


if __name__ == "__main__":
    text = pathlib.Path(sys.argv[1]).read_text(encoding="utf-8")
    try:
        for item in tree(text):
            print(item)
    except SyntaxProblem as problem:
        print(f"rejected {problem.line}:{problem.col} {problem.message}")
