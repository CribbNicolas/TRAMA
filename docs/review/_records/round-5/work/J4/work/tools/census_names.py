#!/usr/bin/env python3
"""Prototype of the census pass over names (docs/eval, stage 0.5). Reviewer J4, round 5.

check_examples.py recognises; it builds no tree (blocks, arms, patterns, pipeline stages,
types and lambda parameters are discarded). So this file first re-derives a tree-building
parser (TreeParser) and only then resolves names (Resolver).

Usage: python3 census_names.py [--strict] path...
"""
from __future__ import annotations

import collections
import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
from check_examples import (ASSIGN_OPS, ARITHMETIC, BINDING_POWER, COMPARISON, CONTINUATION,  # noqa: E402
                            LITERAL_KINDS, UNARY_BP, Parser, SyntaxProblem, markdown_blocks)


class TreeParser(Parser):
    """Same grammar, but every rule returns a node. Positions are (line, col)."""

    def __init__(self, src):
        super().__init__(src)
        self.ctors, self.fieldnames = [], []

    # ---- declarations
    def item(self):
        tok = self.peek()
        if tok.kind == "kw" and tok.text in ("fn", "law", "tool"):
            return self.callable_decl(tok.text)
        if self.at("type"):
            return self.type_decl()
        if self.at("plan"):
            i0 = self.i
            super().plan_decl()
            return ("plan", self.toks[i0 + 1].text)
        return self.statement()

    def program(self):
        items = []
        while self.at(";"):
            self.next()
        while self.peek().kind != "eof":
            items.append(self.item())
            self.separator()
        return items

    def type(self):
        i0 = self.i
        super().type()
        return [t for t in self.toks[i0:self.i] if t.kind == "typename"]

    def params(self):
        out = []
        self.push(flat=True)
        while not self.at(")"):
            name = self.expect_kind("name", "a parameter name")
            self.expect(":")
            out.append((name, self.type()))
            if self.at(","):
                self.next()
            else:
                break
        self.pop()
        return out

    def callable_decl(self, keyword):
        head = self.next()
        qname = self.qname()
        self.expect("(")
        params = self.params()
        self.expect(")")
        ret, body = [], None
        if keyword == "tool":
            self.expect("->")
            ret = self.type()
            self.effects()
            return ("def", keyword, qname, params, ret, None, head)
        if keyword == "fn":
            if self.at("->"):
                self.next()
                ret = self.type()
            if self.at("!"):
                self.effects()
        if self.at("="):
            self.next()
            body = self.expr()
        elif self.at("{"):
            body = self.block()
        else:
            self.fail(f"expected `=` or a block after the `{keyword}` header")
        return ("def", keyword, qname, params, ret, body, head)

    def variant(self):
        tok = self.peek()
        n0 = len(self.fieldnames)
        i0 = self.i
        super().variant()
        positional = sum(1 for _ in ()) if False else None
        self.ctors.append((tok.text, [f for f in self.fieldnames[n0:]], (i0, self.i)))

    def fields(self):
        self.push(flat=True)
        while not self.at(")"):
            self.fieldnames.append(self.expect_kind("name", "a field name").text)
            self.expect(":")
            self.type()
            if self.at(","):
                self.next()
            else:
                break
        self.pop()

    def type_decl(self):
        i0 = self.i
        self.ctors, self.fieldnames = [], []
        super().type_decl()
        toks = self.toks[i0:self.i]
        ns = [t.text for t in toks[1:] if t.kind == "name"]
        k = 1
        while toks[k].kind != "typename":
            k += 1
        name = toks[k]
        prefix = ".".join(t.text for t in toks[1:k] if t.kind == "name")
        ctors = {c[0]: c[1] for c in self.ctors}
        if k + 1 < len(toks) and toks[k + 1].text == "(":
            ctors[name.text] = list(self.fieldnames)      # record: built the way it is declared
        if any(t.text == "distinct" for t in toks):
            ctors[name.text] = []
        refs = [t for t in toks[k + 1:] if t.kind == "typename" and t.text not in ctors]
        tyvars = set()
        if k + 1 < len(toks) and toks[k + 1].text == "[":
            j = k + 2
            while toks[j].text != "]":
                if toks[j].kind == "name":
                    tyvars.add(toks[j].text)
                j += 1
        return ("type", prefix, name, ctors, refs)

    # ---- statements
    def block(self):
        self.expect("{")
        self.push(flat=False)
        stmts = []
        while self.at(";"):
            self.next()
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
        if self.at("var"):
            self.next()
            name = self.expect_kind("name", "a variable name")
            self.expect("=")
            return ("var", name, self.expr())
        if self.at("for"):
            self.next()
            pat = self.pattern()
            self.expect("in")
            return ("for", pat, self.expr(), self.block())
        if self.at("while"):
            self.next()
            return ("while", self.expr(), self.block())
        if self.at("return"):
            self.next()
            return ("return", None if self.statement_ends() else self.expr())
        if self.at("break") or self.at("continue"):
            self.next()
            return ("jump",)
        target = self.expr()
        nxt = self.peek()
        if nxt.kind == "op" and nxt.text in ASSIGN_OPS and not self.starts_new_line(nxt):
            destructures = target[0] == "tuple" and self.is_parameter(target)
            if destructures and nxt.text != "=":
                self.fail("a tuple can only be bound with `=`", tok)
            if not destructures and not self.is_place(target):
                self.fail("the left side of `=` must be a name, a field, an index or a tuple of names", tok)
            self.next()
            return ("assign", nxt.text, target, self.expr(), tok)
        return ("expr", target, tok)

    # ---- expressions
    def expr(self, min_bp=0):
        marked = self.at("try")
        if marked:
            if min_bp != 0:
                self.fail("`try` must start the expression; put the operand in parentheses")
            self.next()
        left = self.prefix()
        after_pipe = False
        while True:
            tok = self.peek()
            if tok.kind == "eof":
                break
            text = tok.text
            if self.starts_new_line(tok) and text not in CONTINUATION:
                break
            if tok.kind == "op" and text == "(":
                self.next()
                left = ("call", left, self.arguments(")"), tok)
            elif tok.kind == "op" and text == "[":
                self.next()
                self.push(flat=True)
                inner = self.expr()
                self.pop()
                self.expect("]")
                left = ("index", left, inner)
            elif tok.kind == "op" and text == ".":
                self.next()
                member = self.peek()
                if member.kind not in ("name", "typename", "int"):
                    self.fail("expected a field name or a tuple index after `.`")
                self.next()
                left = ("field", left, member)
            elif tok.kind == "kw" and text == "with":
                self.next()
                self.expect("(")
                named = self.arguments(")")
                if not named or any(name is None for name, _ in named):
                    self.fail("`with` takes named fields: `value with (field: expr)`", tok)
                left = ("with", left, named)
            elif text in BINDING_POWER and tok.kind in ("op", "kw"):
                power = BINDING_POWER[text]
                if power < min_bp:
                    break
                if after_pipe and text in ARITHMETIC:
                    self.fail("arithmetic after a pipeline stage needs parentheses", tok)
                self.next()
                if text == "|>":
                    left = ("pipe", left, self.pipe_stage())
                    after_pipe = True
                    continue
                if text == "catch":
                    left = ("catch", left, self.arms())
                elif text == "implies":
                    left = ("binary", left, self.expr(power))
                elif text in COMPARISON:
                    left = ("binary", left, self.expr(power + 1))
                    follow = self.peek()
                    if follow.text in COMPARISON and follow.kind == "op" and not (
                        self.starts_new_line(follow) and follow.text not in CONTINUATION
                    ):
                        self.fail("comparisons do not chain; combine them with `&&`", follow)
                else:
                    left = ("binary", left, self.expr(power + 1))
            else:
                break
            after_pipe = False
        return left

    def pipe_stage(self):
        tok = self.peek()
        if tok.kind == "hole":
            self.next()
            return ("hole",)
        if tok.kind not in ("name", "typename"):
            self.fail("the right side of `|>` must be a function call")
        parts = [self.next()]
        while self.at(".") and self.peek(1).kind in ("name", "typename"):
            self.next()
            parts.append(self.next())
        args = None
        if self.at("(") and not self.starts_new_line(self.peek()):
            self.next()
            args = self.arguments(")")
        return ("stage", parts, args)

    def prefix(self):
        tok = self.peek()
        kind, text = tok.kind, tok.text
        if kind == "name":
            if self.peek(1).text == "=>" and self.peek(1).kind == "op" and not self.no_lambda[-1]:
                self.next()
                self.next()
                return ("lambda", [("name", tok)], self.expr())
            self.next()
            return ("name", tok)
        if kind in LITERAL_KINDS:
            self.next()
            if kind == "string":
                return ("string", self.interpolations(tok))
            return ("literal",)
        if kind == "typename":
            self.next()
            return ("ctor", tok)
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
                return ("match", self.expr(), self.arms())
            if text == "fail":
                self.next()
                return ("unary", self.expr(UNARY_BP))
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
                    self.fail("a leading `.` is only valid at the start of a call argument")
                self.next()
                member = self.peek()
                if member.kind not in ("name", "int"):
                    self.fail("expected a field name or a tuple index after `.`")
                self.next()
                return ("field", ("implicit",), member)
        self.fail(f"expected an expression, found `{text or 'end of input'}`")

    def parenthesised(self):
        opening = self.next()
        self.push(flat=True, implicit=self.implicit[-1])
        items = []
        while not self.at(")"):
            items.append(self.expr())
            if self.at(","):
                self.next()
            else:
                break
        self.pop()
        self.expect(")")
        if self.at("=>") and not self.no_lambda[-1]:
            if not all(self.is_parameter(item) for item in items):
                self.fail("lambda parameters must be names or tuples of names", opening)
            self.next()
            return ("lambda", items, self.expr())
        if len(items) == 1:
            return items[0]
        return ("tuple", items)

    def list_or_map(self):
        self.next()
        self.push(flat=True)
        items = []
        if self.at(":"):
            self.next()
        elif not self.at("]"):
            items.append(self.expr())
            is_map = self.at(":")
            if is_map:
                self.next()
                items.append(self.expr())
            while self.at(","):
                self.next()
                if self.at("]"):
                    break
                items.append(self.expr())
                if is_map:
                    self.expect(":")
                    items.append(self.expr())
        self.pop()
        self.expect("]")
        return ("tuple", items)

    def if_expr(self):
        self.next()
        cond = self.expr()
        then = self.block()
        other = None
        if self.at("else"):
            self.next()
            other = self.if_expr() if self.at("if") else self.block()
        return ("if", cond, then, other)

    def arms(self):
        self.expect("{")
        self.push(flat=False)
        out = []
        while not self.at("}"):
            if self.peek().kind == "eof":
                self.fail("unclosed arms")
            pat = self.pattern()
            guard = None
            if self.at("if"):
                self.next()
                self.no_lambda[-1] = True
                guard = self.expr()
                self.no_lambda[-1] = False
            self.expect("=>")
            out.append((pat, guard, self.expr()))
            self.separator()
        self.pop()
        if not out:
            self.fail("at least one arm is required")
        self.expect("}")
        return out

    def pattern(self):
        tok = self.peek()
        if tok.kind == "name":
            self.next()
            return ("pname", tok)
        if tok.kind in LITERAL_KINDS or self.at("true") or self.at("false"):
            self.next()
            return ("plit",)
        if self.at("-") and self.peek(1).kind in ("int", "float", "duration"):
            self.next()
            self.next()
            return ("plit",)
        if tok.kind == "typename":
            self.next()
            last = tok
            if self.at(".") and self.peek(1).kind == "typename":
                self.next()
                last = self.next()
            subs = []
            if self.at("(") and not self.starts_new_line(self.peek()):
                self.next()
                self.push(flat=True)
                while not self.at(")"):
                    label = None
                    if self.peek().kind == "name" and self.peek(1).text == ":":
                        label = self.next().text
                        self.next()
                    subs.append((label, self.pattern()))
                    if self.at(","):
                        self.next()
                    else:
                        break
                self.pop()
                self.expect(")")
            return ("pctor", last, subs)
        if self.at("("):
            self.next()
            self.push(flat=True)
            subs = []
            while not self.at(")"):
                subs.append((None, self.pattern()))
                if self.at(","):
                    self.next()
                else:
                    break
            self.pop()
            self.expect(")")
            if len(subs) < 2:
                self.fail("a tuple pattern needs at least two items", tok)
            return ("ptuple", subs)
        self.fail(f"expected a pattern, found `{tok.text or 'end of input'}`")

    def interpolations(self, tok):
        body, i, out = tok.text[1:-1], 0, []
        while i < len(body):
            ch = body[i]
            if ch == "\\":
                i += 2
                continue
            if ch == "}":
                self.fail("unescaped `}` in a string; write `\\}`", tok)
            if ch == "{":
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
                    self.fail("unclosed `{` in a string; write `\\{` for a literal brace", tok)
                inner = TreeParser(body[i + 1:j - 1])
                try:
                    node = inner.expr()
                    if inner.peek().kind != "eof":
                        inner.fail("unexpected text after the interpolated expression")
                except SyntaxProblem as problem:
                    self.fail(f"in string interpolation: {problem.message}", tok)
                for t in inner.toks:              # positions of the inner parse are those of the string
                    t.line, t.col = tok.line, tok.col
                out.append(node)
                i = j
                continue
            if ch == "$" and i + 1 < len(body) and body[i + 1] == "{":
                out.append(("foreign", "${", tok))
            i += 1
        return out


# --------------------------------------------------------------------------------------------
def load_prelude(spec: pathlib.Path):
    """The prelude exists only as a `text` block in TRAMA-02 §3. Arity = commas + 1."""
    text = spec.read_text(encoding="utf-8")
    block = text.split("```text", 1)[1].split("```", 1)[0]
    prelude = collections.defaultdict(set)
    for name, args in re.findall(r"\b([a-z_][a-z0-9_]*)\(([^()]*)\)", block):
        prelude[name].add(len([a for a in args.split(",") if a.strip()]))
    return prelude


BUILTIN_TYPES = set("Bool Str Int Nat Float I8 I16 I32 I64 U8 U16 U32 U64 F32 F64 Duration Time Map Set "
                    "Option Json ToolError Never Eq Ord Hash Num".split())
BUILTIN_CTORS = {"Some": 1, "None": 0, "Timeout": None, "Refused": None, "NotFound": None,
                 "InvalidResult": None, "RateLimited": None, "Other": None}


class Resolver:
    def __init__(self, prelude, items):
        self.prelude, self.items = prelude, items
        self.out = []                                 # (code, line, col, message)
        self.fns, self.types, self.ctors = {}, set(BUILTIN_TYPES), dict(BUILTIN_CTORS)
        self.namespaces = set()
        for it in items:
            if it[0] == "def":
                self.fns[it[2]] = len(it[3])
                if "." in it[2]:
                    self.namespaces.add(it[2].rsplit(".", 1)[0])
            elif it[0] == "type":
                self.types.add(it[2].text)
                for c, fields in it[3].items():
                    self.ctors[c] = fields
        self.ns = ""

    def note(self, code, tok, message):
        self.out.append((code, getattr(tok, "line", 0), getattr(tok, "col", 0), message))

    # ---- scopes: a list of blocks; each block maps name -> [kind, tok, read]
    def run(self):
        script = [it for it in self.items if it[0] not in ("def", "type", "plan")]
        for it in self.items:
            if it[0] == "type":
                for t in it[4]:
                    self.type_ref(t)
            elif it[0] == "def":
                _, kw, qname, params, ret, body, head = it
                self.ns = qname.rsplit(".", 1)[0] if "." in qname else ""
                for _, ty in params:
                    for t in ty:
                        self.type_ref(t)
                for t in ret:
                    self.type_ref(t)
                if body is not None:
                    self.function([p for p, _ in params], body)
        if script:
            self.ns = ""
            self.function([], ("block", script))
        return self.out

    def type_ref(self, tok):
        if tok.text not in self.types:
            self.note("T2002-type", tok, f"unknown type `{tok.text}`")

    def function(self, params, body):
        self.scopes, self.ever = [{}], {}
        for p in params:
            self.bind(p, "param")
        self.walk(body)
        self.close()

    def open(self):
        self.scopes.append({})

    def close(self):
        for name, (kind, tok, read) in self.scopes.pop().items():
            if not read and not name.startswith("_"):
                if kind in ("let", "var"):
                    self.note("T2006", tok, f"`{name}` is bound and never read")
                else:
                    self.note("unspecified:unused-" + kind, tok, f"`{name}` ({kind}) is never read; T2006 does not say")

    def lookup(self, name):
        for scope in reversed(self.scopes):
            if name in scope:
                return scope[name]
        return None

    def bind(self, tok, kind):
        name = tok.text
        if name == "_":
            return
        if name in self.scopes[-1]:
            self.note("T2004", tok, f"`{name}` is bound again in the same block")
        elif self.lookup(name):
            self.note("contradiction:T2004-shadow", tok,
                      f"`{name}` shadows an enclosing binding: T2004 by TRAMA-01 §6, unstated in TRAMA-02 §3")
        elif name in self.ever:
            self.note("contradiction:T2004-after-block", tok,
                      f"`{name}` was bound in a block that ended: T2004 by TRAMA-01 §6, legal by TRAMA-02 §3")
        if name in self.prelude or self.global_fn(name):
            self.note("unspecified:local-named-like-function", tok,
                      f"local `{name}` hides a prelude name or a definition; only tool namespaces are covered (T2009)")
        self.scopes[-1][name] = [kind, tok, False]
        self.ever[name] = True

    def global_fn(self, name):
        if self.ns and f"{self.ns}.{name}" in self.fns:
            return f"{self.ns}.{name}"
        if name in self.fns:
            return name
        hits = [q for q in self.fns if q.rsplit(".", 1)[-1] == name]
        if len(hits) == 1:
            return hits[0]
        if len(hits) > 1:
            return "ambiguous"
        return None

    def use_fn(self, tok, nargs, qualified=None):
        name = qualified or tok.text
        if qualified and qualified in self.fns:
            target, arities = qualified, {self.fns[qualified]}
        else:
            target = None if qualified else self.global_fn(name)
            arities = {self.fns[target]} if target and target != "ambiguous" else None
            if target == "ambiguous":
                return self.note("T2001", tok, f"`{name}` is ambiguous")
            if target is None and name in self.prelude and not qualified:
                arities = self.prelude[name]
            elif target is None:
                return self.note("T2002", tok, f"unknown name `{name}`")
        if nargs is not None and nargs not in arities:
            self.note("arity", tok, f"`{name}` takes {sorted(arities)} arguments, found {nargs}")

    def use_name(self, tok):
        hit = self.lookup(tok.text)
        if hit:
            hit[2] = True
            return True
        return False

    def qualified(self, node):
        """a.b.c with a not local: a qualified name, as text; else None."""
        parts = []
        while node[0] == "field":
            parts.append(node[2].text)
            node = node[1]
        if node[0] == "name" and not self.lookup(node[1].text):
            parts.append(node[1].text)
            return ".".join(reversed(parts)), node[1]
        return None, None

    def ctor(self, tok, args):
        if tok.text not in self.ctors:
            return self.note("T2002-ctor", tok, f"unknown constructor `{tok.text}`")
        fields = self.ctors[tok.text]
        if args and fields:
            for label, _ in args:
                if label is not None and label not in fields:
                    self.note("T2002-field", tok, f"`{tok.text}` has no field `{label}`")

    def pattern(self, pat):
        if pat[0] == "pname":
            self.bind(pat[1], "pattern")
        elif pat[0] == "pctor":
            self.ctor(pat[1], [(label, None) for label, _ in pat[2]])
            for _, sub in pat[2]:
                self.pattern(sub)
        elif pat[0] == "ptuple":
            for _, sub in pat[1]:
                self.pattern(sub)

    def args(self, args, named_ok, tok):
        for label, value in args:
            if label is not None and not named_ok:
                self.note("named-arg", tok, f"named argument `{label}:` outside a constructor")
            self.walk(value)

    def walk(self, n):
        if n is None:
            return
        k = n[0]
        if k == "block":
            self.open()
            for s in n[1]:
                self.walk(s)
            self.close()
        elif k == "var":
            self.walk(n[2])
            self.bind(n[1], "var")
        elif k == "assign":
            _, op, target, value, tok = n
            self.walk(value)
            self.assign(op, target, tok)
        elif k == "expr":
            self.walk(n[1])
        elif k == "for":
            self.walk(n[2])
            self.open()
            self.pattern(n[1])
            self.walk(n[3])
            self.close()
        elif k == "while":
            self.walk(n[1])
            self.walk(n[2])
        elif k == "return":
            self.walk(n[1])
        elif k == "name":
            if not self.use_name(n[1]):
                self.use_fn(n[1], None)           # a function used as a value
        elif k == "ctor":
            self.ctor(n[1], [])
        elif k == "call":
            callee, args, tok = n[1], n[2], n[3]
            if callee[0] == "ctor":
                self.ctor(callee[1], args)
                self.args(args, True, tok)
            elif callee[0] == "name" and not self.lookup(callee[1].text):
                self.use_fn(callee[1], len(args))
                self.args(args, False, tok)
            elif callee[0] == "field":
                qname, head = self.qualified(callee)
                if qname and callee[2].kind == "typename":
                    self.ctor(callee[2], args)      # Type.Variant(...)
                    self.args(args, True, tok)
                elif qname:
                    self.use_fn(head, len(args), qualified=qname)
                    self.args(args, False, tok)
                else:
                    self.note("foreign:method-call", callee[2],
                              f"`.{callee[2].text}(…)` on a value: a field access then a call (TRAMA-01 §12 item 21)")
                    self.walk(callee[1])
                    self.args(args, False, tok)
            else:
                self.walk(callee)
                self.args(args, False, tok)
        elif k == "pipe":
            self.walk(n[1])
            stage = n[2]
            if stage[0] == "stage":
                parts, args = stage[1], stage[2] or []
                if parts[-1].kind == "typename":
                    self.ctor(parts[-1], [])
                elif len(parts) == 1 and self.lookup(parts[0].text):
                    self.use_name(parts[0])
                else:
                    q = ".".join(p.text for p in parts)
                    self.use_fn(parts[0], len(args) + 1, qualified=q if len(parts) > 1 else None)
                self.args(args, False, parts[0])
        elif k == "field":
            if n[1][0] == "implicit":
                return
            qname, head = self.qualified(n)
            if qname and (qname in self.fns or qname.rsplit(".", 1)[0] in self.namespaces):
                return
            self.walk(n[1])
        elif k == "index":
            self.walk(n[1])
            self.walk(n[2])
        elif k == "with":
            self.walk(n[1])
            for _, value in n[2]:
                self.walk(value)
        elif k in ("binary",):
            self.walk(n[1])
            self.walk(n[2])
        elif k == "unary":
            self.walk(n[1])
        elif k == "implicit_lambda":
            self.walk(n[1])
        elif k == "lambda":
            self.open()
            for p in n[1]:
                self.lparam(p)
            self.walk(n[2])
            self.close()
        elif k == "tuple":
            for item in n[1]:
                self.walk(item)
        elif k == "string":
            for item in n[1]:
                if item[0] == "foreign":
                    self.note("foreign:${", item[2], "`${` in a string keeps the `$` (TRAMA-01 §12 item 14)")
                else:
                    self.walk(item)
        elif k == "if":
            self.walk(n[1])
            self.walk(n[2])
            self.walk(n[3])
        elif k in ("match", "catch"):
            self.walk(n[1])
            for pat, guard, body in n[2]:
                self.open()
                self.pattern(pat)
                self.walk(guard)
                self.walk(body)
                self.close()

    def lparam(self, p):
        if p[0] == "name":
            self.bind(p[1], "lambda-param")
        else:
            for item in p[1]:
                self.lparam(item)

    def assign(self, op, target, tok):
        if target[0] == "tuple":
            for item in target[1]:
                self.assign(op, item, tok)
            return
        root = target
        while root[0] in ("field", "index"):
            if root[0] == "index":
                self.walk(root[2])
            root = root[1]
        name_tok = root[1]
        hit = self.lookup(name_tok.text)
        if target[0] == "name" and op == "=":
            if hit is None:
                return self.bind(name_tok, "let")
            if hit[0] == "var":
                return
            return self.note("T2004", name_tok, f"`{name_tok.text}` ({hit[0]}) is immutable and bound again")
        if hit is None:
            return self.note("T2002", name_tok, f"unknown name `{name_tok.text}` on the left of `{op}`")
        hit[2] = hit[2] or op != "="
        if hit[0] != "var":
            self.note("no-code:update-of-immutable", name_tok,
                      f"`{op}` updates `{name_tok.text}` ({hit[0]}), which is not a `var`; no T code covers it")


def samples(paths):
    for raw in paths:
        root = pathlib.Path(raw)
        files = [root] if root.is_file() else sorted(list(root.rglob("*.trama")) + list(root.rglob("*.md")))
        for path in files:
            if path.suffix == ".md":
                for lang, line, text in markdown_blocks(path):
                    if lang == "trama":
                        yield f"{path}:{line}", text
            else:
                yield str(path), path.read_text(encoding="utf-8")


def main(argv):
    here = pathlib.Path(__file__).resolve().parent.parent
    prelude = load_prelude(here / "spec" / "TRAMA-02-Semantics.md")
    totals = collections.Counter()
    for label, text in samples([a for a in argv[1:] if not a.startswith("--")]):
        try:
            items = TreeParser(text).program()
        except SyntaxProblem as exc:
            print(f"{label}: does not parse: {exc.line}:{exc.col} {exc.message}")
            totals["does-not-parse"] += 1
            continue
        found = Resolver(prelude, items).run()
        totals["samples"] += 1
        totals["clean"] += not found
        for code, line, col, message in sorted(found, key=lambda f: (f[1], f[2])):
            totals[code] += 1
            if "--quiet" not in argv:
                print(f"{label}: {line}:{col} {code}: {message}")
    print("---")
    for code, n in sorted(totals.items()):
        print(f"{n:5d}  {code}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
