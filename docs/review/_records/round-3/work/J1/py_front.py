"""py_front.py - surface A (a checked subset of Python, ADR-0018 decision 3) -> named tree.

Parsed by the standard `ast` module. Every rejected form has a code and a message that names the
accepted form. "TODO" marks forms the surface would accept and this slice does not lower.
"""
import ast
from core import UNIT, TRUE, FALSE

BINOPS = {ast.Add: "+", ast.Sub: "-", ast.Mult: "*", ast.Div: "/", ast.Mod: "%", ast.FloorDiv: "//"}
CMP = {ast.Eq: "==", ast.NotEq: "!=", ast.Lt: "<", ast.LtE: "<=", ast.Gt: ">", ast.GtE: ">="}
DUR = {"ms": 1, "seconds": 1000, "minutes": 60_000, "hours": 3_600_000, "days": 86_400_000}
PYT = {"str": "Str", "int": "Int", "float": "Float", "bool": "Bool"}
MUTATORS = {"append": "push", "extend": "concat", "add": "insert", "update": "merge"}
PANICS = {"IndexError", "KeyError", "ZeroDivisionError", "OverflowError", "RecursionError", "AssertionError",
          "TypeError", "AttributeError", "NameError"}
REJECT_STMT = {
    ast.Import: ("A001", "import: there is no ambient access; tools come from the catalogue"),
    ast.ImportFrom: ("A001", "import: there is no ambient access; tools come from the catalogue"),
    ast.ClassDef: ("A041", "a class inside a function; declare the type at the top level"),
    ast.FunctionDef: ("A041", "a function inside a function; write a lambda or a top-level function"),
    ast.AsyncFunctionDef: ("A040", "async code; there is no concurrency in v0.1"),
    ast.With: ("A021", "`with`: there are no resources to manage; call the tool"),
    ast.AsyncWith: ("A040", "async code"), ast.AsyncFor: ("A040", "async code"),
    ast.Global: ("A012", "`global`: a function cannot assign outside itself"),
    ast.Nonlocal: ("A012", "`nonlocal`: a lambda holds a copy (T2008)"),
    ast.Delete: ("A012", "`del`: bind a new value instead"),
    ast.Assert: ("A024", "`assert`: state it as a law, or `if not c: unreachable()`"),
}
REJECT_EXPR = {
    ast.NamedExpr: ("A060", "`:=`; bind on its own line"), ast.Starred: ("A033", "`*x` unpacking"),
    ast.Await: ("A040", "async code"), ast.Yield: ("A040", "generators; return a list"),
    ast.YieldFrom: ("A040", "generators; return a list"),
}


def call(name, *args):
    return ("call", ("name", name), [(None, a) for a in args])


def pyty(n):
    if isinstance(n, ast.Name):
        return PYT.get(n.id, n.id)
    if isinstance(n, ast.Constant) and n.value is None:
        return "()"
    if isinstance(n, ast.Subscript) and isinstance(n.value, ast.Name):
        args = [pyty(e) for e in (n.slice.elts if isinstance(n.slice, ast.Tuple) else [n.slice])]
        b = n.value.id
        if b == "list":
            return f"[{args[0]}]"
        if b == "tuple":
            return "(" + ",".join(args) + ")"
        return {"dict": "Map", "set": "Set", "Optional": "Option"}.get(b, b) + "[" + ",".join(args) + "]"
    return "?"


def join_named(branches):
    """Python's `if`, `match` and `try` are statements. When every branch ends in `x = e` for one x,
    the statement is the expression form bound to x (choice C4)."""
    xs = {b[1][-1][1] if b[1] and b[1][-1][0] == "assign" else None for b in branches}
    if len(xs) != 1 or None in xs:
        return None, branches
    return xs.pop(), [("block", b[1][:-1] + [b[1][-1][2]]) for b in branches]


class Py:
    def __init__(self):
        self.diags, self.mutated, self.aliases = [], set(), []

    def rej(self, node, code, msg):
        self.diags.append((code, getattr(node, "lineno", 0), msg))
        return ("name", "$rejected")

    def todo(self, node, what):
        return self.rej(node, "TODO", what)

    # --- module
    def module(self, src):
        items, sums = [], {}
        for s in ast.parse(src).body:
            if isinstance(s, (ast.Import, ast.ImportFrom)):
                mod = s.module if isinstance(s, ast.ImportFrom) else s.names[0].name
                if mod not in ("dataclasses", "typing", "__future__"):
                    self.rej(s, *REJECT_STMT[ast.Import])
            elif isinstance(s, ast.ClassDef):
                items.append(self.classdef(s))
            elif isinstance(s, ast.TypeAlias):
                names, v = [], s.value
                while isinstance(v, ast.BinOp) and isinstance(v.op, ast.BitOr) and isinstance(v.right, ast.Name):
                    names.append(v.right.id); v = v.left
                if isinstance(v, ast.Name) and names:
                    # choice C10: `X = V | Never` spells a sum with one variant
                    sums[s.name.id] = [n for n in [v.id] + names[::-1] if n != "Never"]
                    items.append(("typedecl", "sum", s.name.id, None))
                else:
                    items.append(("typedecl", "alias", s.name.id, pyty(s.value)))
            elif (isinstance(s, ast.Assign) and isinstance(s.value, ast.Call)
                  and getattr(s.value.func, "id", "") == "NewType" and len(s.value.args) == 2):
                items.append(("typedecl", "distinct", s.targets[0].id, pyty(s.value.args[1])))
            elif isinstance(s, ast.FunctionDef):
                items.append(self.funcdef(s))
            else:
                items.append(self.stmt(s))
        records = {it[2]: it[3][0][1] for it in items if it[0] == "typedecl" and it[1] == "record"}
        variants = {v for vs in sums.values() for v in vs}
        out = []
        for it in items:
            if it[0] == "typedecl" and it[1] == "record" and it[2] in variants:
                continue                        # a class named in a union is a variant, not a type (F6)
            if it[0] == "typedecl" and it[1] == "sum":
                it = ("typedecl", "sum", it[2], [(v, records.get(v, [])) for v in sums[it[2]]])
            out.append(it)
        return out

    def classdef(self, c):
        fields = []
        if c.bases or c.keywords:
            self.rej(c, "A002", "base classes: a type has no inheritance; a failure type needs no `Exception`")
        for d in c.decorator_list:
            if "dataclass" not in ast.dump(d):
                self.rej(d, "A003", "decorator on a class")
        for k, s in enumerate(c.body):
            if isinstance(s, ast.AnnAssign) and s.value is None and isinstance(s.target, ast.Name):
                fields.append((s.target.id, pyty(s.annotation)))
            elif isinstance(s, ast.Pass) or (k == 0 and isinstance(s, ast.Expr) and isinstance(s.value, ast.Constant)):
                pass
            else:
                self.rej(s, "A002", "a class only declares fields; write a method as a function over the record")
        return ("typedecl", "record", c.name, [(c.name, fields)])

    def funcdef(self, f):
        kind = "fn"
        for d in f.decorator_list:
            if isinstance(d, ast.Name) and d.id == "law":
                kind = "law"
            else:
                self.rej(d, "A003", "decorator: only `@law` has a meaning")
        a = f.args
        if a.defaults or a.vararg or a.kwarg or a.kwonlyargs or a.posonlyargs:
            self.rej(f, "A042", "default, variadic or keyword-only parameters; a name has one signature")
        params = []
        for x in a.args:
            if x.annotation is None:
                self.rej(x, "A043", f"parameter `{x.arg}` needs a type")
            params.append((x.arg, pyty(x.annotation) if x.annotation else "?"))
        self.mutated, self.aliases = set(), []
        body = self.block(f.body)
        for p, _ in params:
            if p in self.mutated:
                self.rej(f, "A010", f"`{p}` is a parameter and is updated in place: the caller would not see it; "
                                    "copy it into a local or return the new value")
        for x, y in self.aliases:
            if x in self.mutated or y in self.mutated:
                self.rej(f, "A015", f"`{x} = {y}` and one of them is updated later: values are copies here")
        return ("def", kind, f.name, params, pyty(f.returns) if f.returns else None, body)

    # --- statements
    def block(self, stmts):
        out = []
        for k, s in enumerate(stmts):
            if isinstance(s, ast.Pass):
                continue
            if k == 0 and isinstance(s, ast.Expr) and isinstance(s.value, ast.Constant) and isinstance(s.value.value, str):
                continue                        # docstring
            out.append(self.stmt(s))
        return ("block", out)

    def assign(self, tgt, value, node):
        if isinstance(tgt, ast.Name):
            return ("assign", tgt.id, value)
        if isinstance(tgt, ast.Tuple) and all(isinstance(e, ast.Name) for e in tgt.elts):
            return ("bind", ("ptuple", [("pbind", e.id) for e in tgt.elts]), value)
        if isinstance(tgt, ast.Subscript) and isinstance(tgt.value, ast.Name) and not isinstance(tgt.slice, ast.Slice):
            x = tgt.value.id
            self.mutated.add(x)
            return ("assign", x, call("put", ("name", x), self.expr(tgt.slice), value))
        if isinstance(tgt, ast.Attribute):
            return self.rej(node, "A011", "assignment to a field; write `a = replace(a, f=v)`")
        return self.rej(node, "A014", "assignment target")

    def stmt(self, s):
        E = self.expr
        if isinstance(s, ast.Expr):
            v = s.value
            if (isinstance(v, ast.Call) and isinstance(v.func, ast.Attribute) and v.func.attr in MUTATORS
                    and isinstance(v.func.value, ast.Name) and not v.keywords):
                x = v.func.value.id            # `xs.append(v)` is `xs = push(xs, v)`
                self.mutated.add(x)
                return ("assign", x, call(MUTATORS[v.func.attr], ("name", x), *[E(a) for a in v.args]))
            return E(v)
        if isinstance(s, ast.Assign):
            if len(s.targets) != 1:
                return self.rej(s, "A013", "`a = b = e`; write two statements")
            if isinstance(s.targets[0], ast.Name) and isinstance(s.value, ast.Name):
                self.aliases.append((s.targets[0].id, s.value.id))
            return self.assign(s.targets[0], E(s.value), s)
        if isinstance(s, ast.AnnAssign) and s.value is not None and isinstance(s.target, ast.Name):
            return ("assign", s.target.id, E(s.value))      # the annotation has no place in the core yet
        if isinstance(s, ast.AugAssign):
            op = BINOPS.get(type(s.op))
            if not op:
                return self.rej(s, "A032", f"operator `{type(s.op).__name__}`")
            return self.assign(s.target, call(op, E(s.target), E(s.value)), s)
        if isinstance(s, ast.For):
            if s.orelse:
                self.rej(s, "A020", "`for ... else`")
            return ("for", self.target_pat(s.target), E(s.iter), self.block(s.body))
        if isinstance(s, ast.While):
            self.block(s.body)
            return self.todo(s, "while")
        if isinstance(s, ast.If):
            a, b = self.block(s.body), self.block(s.orelse) if s.orelse else None
            x, bs = join_named([a, b]) if b else (None, [a, b])
            t = ("if", E(s.test), bs[0], bs[1])
            return ("assign", x, t) if x else t
        if isinstance(s, ast.Match):
            pats, bodies = [], []
            for c in s.cases:
                if c.guard:
                    self.todo(c.guard, "match guard")
                pats.append(self.pat(c.pattern)); bodies.append(self.block(c.body))
            x, bodies = join_named(bodies)
            t = ("match", E(s.subject), list(zip(pats, bodies)))
            return ("assign", x, t) if x else t
        if isinstance(s, ast.Try):
            if s.finalbody or s.orelse:
                self.rej(s, "A022", "`finally` and `try ... else`")
            pats = []
            for hd in s.handlers:
                name = getattr(hd.type, "id", None)
                if hd.type is None or name in ("Exception", "BaseException"):
                    p = ("pbind", hd.name) if hd.name else ("pwild",)
                elif name:
                    if name in PANICS:
                        self.rej(hd, "A025", f"`{name}` is a panic and cannot be caught; test before the operation")
                    p = ("pctor", name, [])
                    if hd.name:
                        p = ("pas", hd.name, p)     # needs an as-pattern, which surface B cannot write (F5)
                else:
                    self.rej(hd, "A026", "`except (A, B)`; one handler for each failure type")
                    p = ("pwild",)
                pats.append(p)
            x, bodies = join_named([self.block(s.body)] + [self.block(hd.body) for hd in s.handlers])
            t = ("catch", bodies[0], list(zip(pats, bodies[1:])))
            return ("assign", x, t) if x else t
        if isinstance(s, ast.Return):
            return ("ret", E(s.value) if s.value else UNIT)
        if isinstance(s, ast.Raise):
            if s.exc is None or s.cause:
                return self.rej(s, "A023", "bare `raise` and `raise ... from`; a failure is a value: `raise V(...)`")
            return ("fail", E(s.exc))
        if isinstance(s, (ast.Break, ast.Continue)):
            return (type(s).__name__.lower(),)
        if type(s) in REJECT_STMT:
            return self.rej(s, *REJECT_STMT[type(s)])
        return self.rej(s, "A099", f"statement `{type(s).__name__}`")

    def target_pat(self, t):
        if isinstance(t, ast.Name):
            return ("pwild",) if t.id == "_" else ("pbind", t.id)
        if isinstance(t, ast.Tuple):
            return ("ptuple", [self.target_pat(e) for e in t.elts])
        self.rej(t, "A014", "loop target")
        return ("pwild",)

    def pat(self, p):
        if isinstance(p, ast.MatchAs):
            if p.pattern is not None:
                return ("pas", p.name, self.pat(p.pattern))
            if p.name is None:
                return ("pwild",)
            if p.name[0].isupper():
                self.rej(p, "A051", f"`case {p.name}:` binds a new variable in Python; write `case {p.name}():`")
            return ("pbind", p.name)
        if isinstance(p, ast.MatchClass) and isinstance(p.cls, ast.Name):
            return ("pctor", p.cls.id, [(None, self.pat(q)) for q in p.patterns]
                    + [(l, self.pat(q)) for l, q in zip(p.kwd_attrs, p.kwd_patterns)])
        if isinstance(p, ast.MatchSingleton):
            return ("pctor", "None", []) if p.value is None else ("plit", "bool", p.value)
        if isinstance(p, ast.MatchValue) and isinstance(p.value, ast.Constant):
            v = p.value.value
            return ("plit", {int: "int", float: "float", str: "str"}[type(v)], v)
        if isinstance(p, ast.MatchSequence) and not any(isinstance(q, ast.MatchStar) for q in p.patterns):
            return ("ptuple", [self.pat(q) for q in p.patterns])
        self.rej(p, "A052", f"pattern `{type(p).__name__}`; one constructor in each case")
        return ("pwild",)

    # --- expressions
    def expr(self, e):
        E = self.expr
        if isinstance(e, ast.Constant):
            v = e.value
            if v is None:
                return ("name", "None")
            if isinstance(v, bool):
                return ("lit", "bool", v)
            if isinstance(v, int):
                return ("lit", "int", v) if -2**63 <= v < 2**64 else self.rej(e, "A035", "integer literal outside 64 bits")
            if isinstance(v, float):
                return ("lit", "float", v)
            if isinstance(v, str):
                return ("lit", "str", v)
            return self.rej(e, "A035", f"literal of type {type(v).__name__}")
        if isinstance(e, ast.Name):
            return ("name", e.id)
        if isinstance(e, ast.Attribute):
            return ("field", E(e.value), e.attr)
        if isinstance(e, ast.Call):
            return self.call(e)
        if isinstance(e, ast.Lambda):
            a = e.args
            if a.defaults or a.vararg or a.kwarg or a.kwonlyargs:
                return self.rej(e, "A042", "default or variadic lambda parameters")
            return ("lam", [("pbind", x.arg) for x in a.args], E(e.body))
        if isinstance(e, ast.IfExp):
            return ("if", E(e.test), E(e.body), E(e.orelse))
        if isinstance(e, ast.Tuple):
            return ("tuple", [E(x) for x in e.elts]) if e.elts else UNIT
        if isinstance(e, ast.List):
            return ("list", [E(x) for x in e.elts])
        if isinstance(e, ast.Dict):
            if None in e.keys:
                return self.rej(e, "A033", "`**d` in a dict")
            return call("map_of", ("list", [("tuple", [E(k), E(v)]) for k, v in zip(e.keys, e.values)]))
        if isinstance(e, ast.JoinedStr):
            parts = []
            for p in e.values:
                if isinstance(p, ast.Constant):
                    parts.append(("lit", "str", p.value))
                elif p.conversion != -1 or p.format_spec:
                    parts.append(self.rej(p, "A034", "format spec or `!r` in an f-string; call a function"))
                else:
                    parts.append(E(p.value))
            return ("interp", parts)
        if isinstance(e, ast.BoolOp):               # choice C5: left-nested, as surface B parses
            vals = [E(v) for v in e.values]
            t = vals[0]
            for v in vals[1:]:
                t = ("if", t, v, FALSE) if isinstance(e.op, ast.And) else ("if", t, TRUE, v)
            return t
        if isinstance(e, ast.UnaryOp):
            if isinstance(e.op, ast.Not):
                return call("!", E(e.operand))
            if isinstance(e.op, ast.USub):
                x = E(e.operand)
                return ("lit", x[1], -x[2]) if x[0] == "lit" and x[1] in ("int", "float") else call("neg", x)
            return self.rej(e, "A032", "unary `+` or `~`")
        if isinstance(e, ast.BinOp):
            op = BINOPS.get(type(e.op))
            if not op:
                return self.rej(e, "A032", f"operator `{type(e.op).__name__}` has no core meaning")
            return call(op, E(e.left), E(e.right))
        if isinstance(e, ast.Compare):
            if len(e.ops) != 1:
                return self.rej(e, "A030", "chained comparison; write `a < b and b < c`")
            l, r, op = E(e.left), E(e.comparators[0]), e.ops[0]
            if isinstance(op, (ast.In, ast.NotIn)):
                t = call("contains", r, l)
                return t if isinstance(op, ast.In) else call("!", t)
            if isinstance(op, (ast.Is, ast.IsNot)):
                c = e.comparators[0]
                if not (isinstance(c, ast.Constant) and c.value is None):
                    return self.rej(e, "A031", "`is` compares identity, which values do not have; write `==`")
                op = ast.Eq() if isinstance(op, ast.Is) else ast.NotEq()
            return call(CMP[type(op)], l, r)
        if isinstance(e, ast.Subscript):
            if isinstance(e.slice, ast.Slice):
                return self.todo(e, "slice")
            if isinstance(e.slice, ast.UnaryOp) and isinstance(e.slice.op, ast.USub):
                return self.rej(e, "A036", "negative index: it counts from the end in Python; write `last(xs)`")
            if isinstance(e.slice, ast.Constant) and isinstance(e.slice.value, int):
                return ("field", E(e.value), str(e.slice.value))    # guess: tuple index. Needs types (F2)
            return call("at", E(e.value), E(e.slice))
        if isinstance(e, (ast.ListComp, ast.GeneratorExp)):
            return self.comp(e)
        if isinstance(e, (ast.DictComp, ast.SetComp, ast.Set)):
            return self.todo(e, type(e).__name__)
        if type(e) in REJECT_EXPR:
            return self.rej(e, *REJECT_EXPR[type(e)])
        return self.rej(e, "A099", f"expression `{type(e).__name__}`")

    def call(self, e):
        E = self.expr
        if any(isinstance(a, ast.Starred) for a in e.args) or any(k.arg is None for k in e.keywords):
            return self.rej(e, "A033", "`*args` or `**kwargs` in a call")
        args = [(None, E(a)) for a in e.args]
        kw = {k.arg: k.value for k in e.keywords}
        if isinstance(e.func, ast.Name):
            n = e.func.id
            if n in DUR and len(e.args) == 1 and not kw and isinstance(e.args[0], ast.Constant) \
                    and type(e.args[0].value) is int:
                return ("lit", "dur", e.args[0].value * DUR[n])     # choice C9
            if n == "sorted" and len(args) == 1 and set(kw) <= {"key", "reverse"}:
                rev = isinstance(kw.get("reverse"), ast.Constant) and kw["reverse"].value is True
                if "key" in kw and ("reverse" not in kw or rev):
                    return call("sort_desc" if rev else "sort_by", args[0][1], E(kw["key"]))
                if not kw:
                    return call("sort", args[0][1])
            if n in ("map", "filter") and e.args and isinstance(e.args[0], ast.Lambda):
                self.rej(e, "A070", f"`{n}(f, xs)`: the prelude takes the list first, `{n}(xs, f)`")
        return ("call", E(e.func), args + [(k, E(v)) for k, v in kw.items()])

    def comp(self, e):
        if len(e.generators) != 1 or e.generators[0].is_async:
            return self.todo(e, "comprehension with several `for`")
        g = e.generators[0]
        pat = self.target_pat(g.target)
        params = pat[1] if pat[0] == "ptuple" else [pat]
        t = self.expr(g.iter)
        for c in g.ifs:
            t = call("filter", t, ("lam", params, self.expr(c)))
        if isinstance(e.elt, ast.Name) and isinstance(g.target, ast.Name) and e.elt.id == g.target.id:
            return t                             # `[x for x in xs if c]` is a filter, not a map of identity
        return call("map", t, ("lam", params, self.expr(e.elt)))


def parse_python(src):
    p = Py()
    return p.module(src), p.diags
