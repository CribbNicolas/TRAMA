"""trama_front.py - surface B (TRAMA-01) -> named tree.

Reuses the tokenizer, the newline rule and the token helpers of tools/check_examples.py (copied to
vendor/). Everything that builds a tree had to be rewritten: the checker is a recogniser and its
tuples drop operators, arms, parameters, indexes and types (finding F9).
"""
import re
import sys
import pathlib

sys.path.insert(0, str(pathlib.Path(__file__).parent / "vendor"))
from check_examples import Parser, CONTINUATION, BINDING_POWER, ASSIGN_OPS, UNARY_BP  # noqa: E402
from core import UNIT, TRUE, FALSE, to_pat, assign_to  # noqa: E402

MS = {"ms": 1, "s": 1000, "min": 60_000, "h": 3_600_000, "d": 86_400_000}


def call(name, *args):
    return ("call", ("name", name), [(None, a) for a in args])


class TP(Parser):
    def program(self):
        items = []
        while self.at(";"):
            self.next()
        while self.peek().kind != "eof":
            items.append(self.item())
            self.separator()
        return items

    def item(self):
        tok = self.peek()
        if tok.kind == "kw" and tok.text in ("fn", "law", "tool"):
            return self.callable_decl(tok.text)
        if self.at("type"):
            return self.type_decl()
        if self.at("plan"):
            self.fail("plans are stage 3 (T6000)")
        return self.statement()

    def ty(self):
        start = self.i
        Parser.type(self)                       # the checker's recogniser; the type is its token text
        return "".join(t.text for t in self.toks[start:self.i])

    def effects(self):
        self.expect("!"); self.expect("{"); self.push(flat=True)
        row = []
        while not self.at("}"):
            if self.at("fail"):
                self.next(); row.append("fail " + self.ty())
            else:
                row.append(self.qname())
            if not self.at(","):
                break
            self.next()
        self.pop(); self.expect("}")
        return row

    def callable_decl(self, kw):
        self.next()
        name = self.qname()
        self.expect("("); self.push(flat=True)
        params = []
        while not self.at(")"):
            p = self.expect_kind("name", "a parameter name").text
            self.expect(":")
            params.append((p, self.ty()))
            if not self.at(","):
                break
            self.next()
        self.pop(); self.expect(")")
        ret = row = None
        if self.at("->"):
            self.next(); ret = self.ty()
        if self.at("!"):
            row = self.effects()
        if kw == "tool":
            return ("tooldecl", name, params, ret, row)
        if self.at("="):
            self.next(); body = self.expr()
        else:
            body = self.block()
        return ("def", kw, name.split(".")[-1], params, ret, body)

    def fieldlist(self):
        self.push(flat=True)
        out = []
        while not self.at(")"):
            if self.peek().kind == "name" and self.peek(1).text == ":":
                label = self.next().text; self.next()
            else:
                label = str(len(out))
            out.append((label, self.ty()))
            if not self.at(","):
                break
            self.next()
        self.pop()
        return out

    def type_decl(self):
        self.next()
        while self.peek().kind == "name" and self.peek(1).text == ".":
            self.next(); self.next()
        name = self.expect_kind("typename", "a type name").text
        if self.at("("):
            self.next(); f = self.fieldlist(); self.expect(")")
            return ("typedecl", "record", name, [(name, f)])
        self.expect("=")
        if self.at("distinct"):
            self.next()
            return ("typedecl", "distinct", name, self.ty())
        saved = self.i
        if not self.at("|"):
            try:
                t = self.ty()
                if self.statement_ends() and not self.at("|"):
                    return ("typedecl", "alias", name, t)
            except Exception:
                pass
            self.i = saved
        if self.at("|"):
            self.next()
        variants = []
        while True:
            v = self.expect_kind("typename", "a variant name").text
            f = []
            if self.at("(") and not self.starts_new_line(self.peek()):
                self.next(); f = self.fieldlist(); self.expect(")")
            variants.append((v, f))
            if not self.at("|"):
                break
            self.next()
        return ("typedecl", "sum", name, variants)

    # --- statements
    def block(self):
        self.expect("{"); self.push(flat=False)
        stmts = []
        while self.at(";"):
            self.next()
        while not self.at("}"):
            if self.peek().kind == "eof":
                self.fail("unclosed block")
            stmts.append(self.statement())
            self.separator()
        self.pop(); self.expect("}")
        return ("block", stmts)

    def statement(self):
        if self.at("var"):                      # choice C6: `var` adds nothing the core needs
            self.next()
            n = self.expect_kind("name", "a variable name").text
            self.expect("=")
            return ("assign", n, self.expr())
        if self.at("for"):
            self.next(); p = self.pattern(); self.expect("in"); it = self.expr()
            return ("for", p, it, self.block())
        if self.at("while"):
            self.fail("`while` is outside this slice")
        if self.at("return"):
            self.next()
            return ("ret", UNIT if self.statement_ends() else self.expr())
        if self.at("break") or self.at("continue"):
            return (self.next().text,)
        target = self.expr()
        nxt = self.peek()
        if nxt.kind == "op" and nxt.text in ASSIGN_OPS and not self.starts_new_line(nxt):
            self.next()
            value = self.expr()
            if nxt.text != "=":
                value = call(nxt.text[0], target, value)
            return assign_to(target, value)
        return target

    # --- expressions
    def expr(self, min_bp=0):
        if self.at("try"):                      # a derived mark: it is not in the core term
            if min_bp != 0:
                self.fail("`try` must start the expression")
            self.next()
        left = self.prefix()
        while True:
            tok = self.peek()
            text = tok.text
            if tok.kind == "eof" or (self.starts_new_line(tok) and text not in CONTINUATION):
                break
            if tok.kind == "op" and text == "(":
                self.next(); left = ("call", left, self.arguments(")"))
            elif tok.kind == "op" and text == "[":
                self.next(); self.push(flat=True); i = self.expr(); self.pop(); self.expect("]")
                left = call("at", left, i)
            elif tok.kind == "op" and text == ".":
                self.next(); left = ("field", left, self.next().text)
            elif text in BINDING_POWER and tok.kind in ("op", "kw"):
                power = BINDING_POWER[text]
                if power < min_bp:
                    break
                self.next()
                if text == "|>":
                    left = self.pipe_stage(left)
                elif text == "catch":
                    left = ("catch", left, self.arms())
                else:
                    right = self.expr(power if text == "implies" else power + 1)
                    if text == "&&":
                        left = ("if", left, right, FALSE)
                    elif text == "||":
                        left = ("if", left, TRUE, right)
                    else:
                        left = call(text, left, right)
            else:
                break
        return left

    def pipe_stage(self, left):
        tok = self.peek()
        if tok.kind not in ("name", "typename"):
            self.fail("the right side of `|>` must be a function call")
        f = ("name", self.next().text)
        while self.at(".") and self.peek(1).kind in ("name", "typename"):
            self.next(); f = ("field", f, self.next().text)
        args = []
        if self.at("(") and not self.starts_new_line(self.peek()):
            self.next(); args = self.arguments(")")
        return ("call", f, [(None, left)] + args)

    def arguments(self, close):
        out = Parser.arguments(self, close)     # reused: it sets the leading-dot mode
        return [(n, ("lam", [("pbind", "$it")], v[1]) if v[0] == "implicit_lambda" else v) for n, v in out]

    def prefix(self):
        tok = self.peek()
        kind, text = tok.kind, tok.text
        if kind == "name":
            self.next()
            if self.at("=>") and not self.no_lambda[-1]:
                self.next()
                return ("lam", [("pbind", text)], self.expr())
            return ("name", text)
        if kind in ("int", "float", "duration", "string"):
            self.next()
            return self.literal(tok)
        if kind == "typename":
            self.next()
            return ("name", text)
        if kind == "kw":
            if text in ("true", "false"):
                self.next()
                return ("lit", "bool", text == "true")
            if text == "if":
                return self.if_expr()
            if text == "match":
                self.next(); s = self.expr()
                return ("match", s, self.arms())
            if text == "fail":
                self.next()
                return ("fail", self.expr(UNARY_BP))
        if kind == "op":
            if text == "(":
                return self.parenthesised()
            if text == "[":
                return self.list_or_map()
            if text == "{":
                return self.block()
            if text == "-":
                self.next(); x = self.expr(UNARY_BP)
                if x[0] == "lit" and x[1] in ("int", "float"):
                    return ("lit", x[1], -x[2])            # choice C8: a negative literal is a literal
                return call("neg", x)
            if text == "!":
                self.next()
                return call("!", self.expr(UNARY_BP))
            if text == "." and self.implicit[-1]:
                self.next()
                return ("field", ("name", "$it"), self.next().text)
        self.fail(f"expected an expression, found `{text or 'end of input'}`")

    def parenthesised(self):
        self.next(); self.push(flat=True, implicit=self.implicit[-1])
        items = []
        while not self.at(")"):
            items.append(self.expr())
            if not self.at(","):
                break
            self.next()
        self.pop(); self.expect(")")
        if self.at("=>") and not self.no_lambda[-1]:
            self.next()
            return ("lam", [to_pat(i) for i in items], self.expr())
        return items[0] if len(items) == 1 else ("tuple", items) if items else UNIT

    def list_or_map(self):
        self.next(); self.push(flat=True)
        items, is_map = [], False
        if self.at(":"):
            self.next(); is_map = True
        while not self.at("]"):
            k = self.expr()
            if self.at(":"):
                self.next(); is_map = True
                k = ("tuple", [k, self.expr()])
            items.append(k)
            if not self.at(","):
                break
            self.next()
        self.pop(); self.expect("]")
        return call("map_of", ("list", items)) if is_map else ("list", items)

    def if_expr(self):
        self.next()
        c = self.expr(); a = self.block(); b = None
        if self.at("else"):
            self.next()
            b = self.if_expr() if self.at("if") else self.block()
        return ("if", c, a, b)

    def arms(self):
        self.expect("{"); self.push(flat=False)
        out = []
        while not self.at("}"):
            p = self.pattern()
            if self.at("if"):
                self.fail("guards are outside this slice")
            self.expect("=>")
            out.append((p, self.expr()))
            self.separator()
        self.pop(); self.expect("}")
        return out

    def pattern(self):
        tok = self.peek()
        if tok.kind == "name":
            self.next()
            return ("pwild",) if tok.text == "_" else ("pbind", tok.text)
        if tok.kind in ("int", "float", "string", "duration"):
            self.next()
            return ("plit",) + self.literal(tok)[1:]
        if self.at("true") or self.at("false"):
            self.next()
            return ("plit", "bool", tok.text == "true")
        if tok.kind == "typename":
            self.next()
            args = []
            if self.at("(") and not self.starts_new_line(self.peek()):
                self.next(); self.push(flat=True)
                while not self.at(")"):
                    label = None
                    if self.peek().kind == "name" and self.peek(1).text == ":":
                        label = self.next().text; self.next()
                    args.append((label, self.pattern()))
                    if not self.at(","):
                        break
                    self.next()
                self.pop(); self.expect(")")
            return ("pctor", tok.text, args)
        if self.at("("):
            self.next(); self.push(flat=True)
            items = []
            while not self.at(")"):
                items.append(self.pattern())
                if not self.at(","):
                    break
                self.next()
            self.pop(); self.expect(")")
            return ("ptuple", items)
        self.fail("expected a pattern")

    def literal(self, tok):
        k = tok.kind
        if k == "string":
            return self.string(tok.text[1:-1])
        s = tok.text.replace("_", "")
        if k == "int":
            return ("lit", "int", int(s))
        if k == "float":
            return ("lit", "float", float(s))
        m = re.fullmatch(r"(\d+)(ms|min|s|h|d)", s)
        return ("lit", "dur", int(m[1]) * MS[m[2]])         # choice C9: a duration is a count of ms

    def string(self, body):
        parts, buf, i = [], "", 0
        while i < len(body):
            ch = body[i]
            if ch == "\\":
                buf += {"n": "\n", "t": "\t"}.get(body[i + 1], body[i + 1]); i += 2
            elif ch == "{":
                j = body.index("}", i)
                if buf:
                    parts.append(("lit", "str", buf)); buf = ""
                parts.append(TP(body[i + 1:j]).expr()); i = j + 1
            else:
                buf += ch; i += 1
        if buf or not parts:
            parts.append(("lit", "str", buf))
        return parts[0] if len(parts) == 1 and parts[0][0] == "lit" else ("interp", parts)


def parse_trama(src):
    return TP(src).program()
