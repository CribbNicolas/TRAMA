"""The types of a TRAMA program, by TRAMA-02 §3, as far as the coarse tests need them (T-027).

This is a judge for measurements, not the checker of the language. It infers inside one function at a
time, since every signature is written. Where the specification leaves a meaning open it takes what
`spec/cases` proposes; each such choice is marked CHOICE. What it does not cover (tools, plans,
effect rows, fixed sizes, Json, times) raises Unsupported and is never reported as an error of the
program.
"""

import os
import tomllib
from pathlib import Path

from tree import Node, parse

ROOT = Path(__file__).resolve().parents[2]


class TypeProblem(Exception):
    def __init__(self, code, at, message):
        super().__init__(f"{code} {at}: {message}")
        self.code, self.at = code, at


class Unsupported(Exception):
    pass


class Con:
    __slots__ = ("name", "args")

    def __init__(self, name, *args):
        self.name, self.args = name, list(args)


class Var:
    """An unknown. `needs` is None, "int" (Int or Nat) or "num" (also Float)."""
    __slots__ = ("ref", "needs")

    def __init__(self, needs=None):
        self.ref, self.needs = None, needs


INT, NAT, FLOAT, BOOL, STR, NEVER, UNIT = (Con(n) for n in ("Int", "Nat", "Float", "Bool", "Str", "Never", "Tuple"))
INTEGERS, NUMBERS = ("Int", "Nat"), ("Int", "Nat", "Float")
# A trial of T-027, part 3, and not the language: one type for whole numbers, `Nat` being another name
# of `Int`; `pow` and `abs` in the prelude; `+` between texts; and `=> return x` as an arm (tree.py).
# With `lean-nat`, `Nat` and `Int` stay apart, and the rest is the same.
# `hebra-lib` is `lean-nat` with the functions that short programs use most and the prelude lacks
# (tools/studies/library/used.py).
LEAN = os.environ.get("TRAMA_TRIAL") in ("lean", "lean-nat", "hebra-lib", "hebra-long")
WIDE = os.environ.get("TRAMA_TRIAL") in ("hebra-lib", "hebra-long")
# `hebra-long` is `hebra-lib` after its first programs of 150 lines and more (T-028): `+` joins lists,
# a field may be read before the text says of what, maps have `keys`, `values` and `remove`.
LONG = os.environ.get("TRAMA_TRIAL") == "hebra-long"
ONE_INTEGER = os.environ.get("TRAMA_TRIAL") == "lean"
if ONE_INTEGER:
    NAT = INT


def lst(t):
    return Con("List", t)


def prune(t):
    while isinstance(t, Var) and t.ref is not None:
        t = t.ref
    return t


def show(t):
    t = prune(t)
    if isinstance(t, Var):
        return "an integer" if t.needs == "int" else "a number" if t.needs else "_"
    if t.name == "List":
        return f"[{show(t.args[0])}]"
    if t.name == "Tuple":
        return "(" + ", ".join(map(show, t.args)) + ")"
    if t.name == "Fn":
        return "(" + ", ".join(map(show, t.args[:-1])) + ") -> " + show(t.args[-1])
    return t.name.lstrip("'") + ("[" + ", ".join(map(show, t.args)) + "]" if t.args else "")


def free(t):
    t = prune(t)
    return [t] if isinstance(t, Var) else [v for a in t.args for v in free(a)]


def never(t):
    t = prune(t)
    return isinstance(t, Con) and t.name == "Never"


class Mismatch(Exception):
    pass


def unify(a, b):
    a, b = prune(a), prune(b)
    if a is b:
        return
    if isinstance(b, Var) and not isinstance(a, Var):
        a, b = b, a
    if isinstance(a, Var):
        if isinstance(b, Var):
            b.needs = "int" if "int" in (a.needs, b.needs) else a.needs or b.needs
        elif b.name == "Never":
            return
        else:
            if a in free(b):
                raise Mismatch()
            if a.needs and not b.name.startswith("'") and b.name not in (INTEGERS if a.needs == "int" else NUMBERS):
                raise Mismatch()
        a.ref = b
        return
    if "Never" in (a.name, b.name):
        return
    if a.name != b.name or len(a.args) != len(b.args):
        raise Mismatch()
    for x, y in zip(a.args, b.args):
        unify(x, y)


class Scheme:
    """A signature: its type variables are the constructors whose name starts with a quote."""

    def __init__(self, params, result, needs=None):
        self.params, self.result, self.needs = params, result, needs or {}

    def fresh(self):
        made = {}

        def go(t):
            t = prune(t)
            if isinstance(t, Var):
                return t
            if t.name.startswith("'"):
                return made.setdefault(t.name, Var(self.needs.get(t.name)))
            return Con(t.name, *map(go, t.args))
        return [go(p) for p in self.params], go(self.result)


class Constructor:
    def __init__(self, name, owner, labels, scheme):
        self.name, self.owner, self.labels, self.scheme = name, owner, labels, scheme


BUILT_IN = {"Bool": 0, "Int": 0, "Nat": 0, "Float": 0, "Str": 0, "Never": 0, "Option": 1, "Map": 2, "Set": 1, "Json": 0,
            "Time": 0, "Duration": 0}


class Types:
    """The type definitions of a program, over the built-in ones."""

    def __init__(self):
        a = Con("'a")
        self.defined, self.aliases, self.sums = {}, {}, {}
        self.constructors = {"Some": Constructor("Some", "Option", [None], Scheme([a], Con("Option", a))),
                             "None": Constructor("None", "Option", [], Scheme([], Con("Option", a))),
                             "ParseError": Constructor("ParseError", "ParseError", [], Scheme([], Con("ParseError")))}
        self.sums = {"Option": ["Some", "None"], "ParseError": ["ParseError"]}

    def read(self, node):
        kind = node.kind
        if kind == "ListType":
            return lst(self.read(node.kids[0]))
        if kind == "TupleType":
            return Con("Tuple", *map(self.read, node.kids))
        if kind == "TypeVariable":
            return Con("'" + ".".join(n.text for n in node.kids))
        if kind == "FunctionType":
            result = node.one("Result")
            return Con("Fn", *[self.read(k) for k in node.kids if k.kind not in ("Result", "Effects", "EffectRow")], self.read(result.kids[0]))
        if kind != "NamedType":
            raise Unsupported(f"a type of kind {kind}")
        args = [self.read(k) for k in node.kids if k.kind != "Namespace"]
        if ONE_INTEGER and node.text == "Nat" and not args:
            return INT
        if node.text in self.aliases:
            names, body = self.aliases[node.text]
            return self.put(self.read(body), dict(zip(names, args)))
        want = BUILT_IN.get(node.text, self.defined.get(node.text))
        if want is None:
            raise TypeProblem("T2002", node.at, f"no type `{node.text}`")
        if want != len(args):
            raise TypeProblem("T3001", node.at, f"`{node.text}` takes {want} type arguments")
        return Con(node.text, *args)

    def put(self, t, by):
        if t.name in by:
            return by[t.name]
        return Con(t.name, *[self.put(a, by) for a in t.args])

    def define(self, nodes):
        for node in nodes:
            name = node.one("Name").text
            params = ["'" + n.text for n in node.all("Name", "TypeVariable", "TypeParam")[1:] if n.text]
            alias = node.one("Alias")
            if alias:
                self.aliases[name] = (params, alias.kids[0])
            else:
                self.defined[name] = len(params)
            node.aux = (name, params)
        for node in nodes:
            name, params = node.aux
            owner = Con(name, *map(Con, params))
            record, total, distinct = node.one("Record"), node.one("Sum"), node.one("Distinct")
            if record:
                self.build(name, name, record.all("Field"), owner)
                self.sums[name] = [name]
            elif distinct:
                self.constructors[name] = Constructor(name, name, [None], Scheme([self.read(distinct.kids[0])], owner))
                self.sums[name] = [name]
            elif total:
                self.sums[name] = [v.text for v in total.kids]
                for v in total.kids:
                    self.build(v.text, name, [k for g in v.kids for k in (g.kids if g.kind in ("Fields", "Positional") else [g])], owner)

    def build(self, name, owner, parts, result):
        labels, types = [], []
        for p in parts:
            labels.append(p.one("Name").text if p.kind == "Field" else None)
            types.append(self.read(p.kids[-1] if p.kind == "Field" else p))
        self.constructors[name] = Constructor(name, owner, labels, Scheme(types, result))


# CHOICE: the signatures the prelude leaves open. The bounds of `range` are any one integer type.
OPEN = {"range": Scheme([Con("'a"), Con("'a")], lst(Con("'a")), {"'a": "int"}),
        "to_int": Scheme([Con("'a")], INT, {"'a": "num"}), "to_nat": Scheme([Con("'a")], NAT, {"'a": "num"}),
        "to_float": Scheme([Con("'a")], FLOAT, {"'a": "num"}),
        "counts": Scheme([lst(Con("'a"))], Con("Map", Con("'a"), NAT))}
if LEAN:
    OPEN |= {"pow": Scheme([Con("'a"), Con("'b")], Con("'a"), {"'a": "int", "'b": "int"}), "abs": Scheme([Con("'a")], Con("'a"), {"'a": "num"})}
if WIDE:
    OPEN |= {"zip": Scheme([lst(Con("'a")), lst(Con("'b"))], lst(Con("Tuple", Con("'a"), Con("'b")))),
             "index_of": Scheme([lst(Con("'a")), Con("'a")], Con("Option", NAT)), "replace": Scheme([STR, STR, STR], STR),
             "sqrt": Scheme([FLOAT], FLOAT), "ord": Scheme([STR], NAT), "chr": Scheme([Con("'a")], STR, {"'a": "int"})}
if LONG:
    OPEN |= {"keys": Scheme([Con("Map", Con("'k"), Con("'v"))], lst(Con("'k"))), "values": Scheme([Con("Map", Con("'k"), Con("'v"))], lst(Con("'v"))),
             "remove": Scheme([Con("Map", Con("'k"), Con("'v")), Con("'k")], Con("Map", Con("'k"), Con("'v")))}


def prelude():
    entries = tomllib.loads((ROOT / "spec" / "prelude" / "prelude.toml").read_text(encoding="utf-8"))["entry"]
    plain = [e for e in entries if isinstance(e.get("sig"), str)]
    text = "\n".join(f"fn p{i}{e['sig']} = unreachable()" for i, e in enumerate(plain))
    types, table = Types(), {"len": None, "today": Unsupported("today"), **OPEN}
    for e, node in zip(plain, parse(text).kids):
        needs = {"'" + w.split(":")[0].strip(): "num" for w in e.get("where", []) if w.endswith("Num")}
        table[e["name"]] = Scheme([types.read(p.kids[1]) for p in node.all("Param")], types.read(node.one("Result").kids[0]), needs)
    missing = [e["name"] for e in entries if e["name"] not in table]
    assert not missing, missing
    return table


PRELUDE = prelude()


class Local:
    __slots__ = ("slot", "t", "mutable", "depth")

    def __init__(self, slot, t, mutable, depth):
        self.slot, self.t, self.mutable, self.depth = slot, t, mutable, depth


class Checker:
    def __init__(self, program: Node):
        self.types = Types()
        self.types.define(program.all("TypeDefinition"))
        self.functions, self.laws, self.notes = {}, {}, []
        for item in program.kids:
            if item.kind == "TypeDefinition":
                continue
            if item.kind not in ("Function", "Law"):
                raise Unsupported(f"a program with {item.kind}")
            name = ".".join(n.text for n in item.all("Name"))
            table = self.functions if item.kind == "Function" else self.laws
            if name in table:
                raise TypeProblem("T2012", item.at, f"`{name}` is defined twice")
            if name in PRELUDE:
                self.notes.append(f"T2013 {item.at}: `{name}` is a name of the prelude")
            params = [(p.one("Name").text, self.types.read(p.kids[1])) for p in item.all("Param")]
            result = item.one("Result")
            item.aux = params, self.types.read(result.kids[0]) if result else BOOL
            table[name] = item
        self.depth = 0

    def problem(self, code, node, message):
        raise TypeProblem(code, node.at, message)

    def same(self, a, b, node, what="this place"):
        try:
            unify(a, b)
        except Mismatch:
            self.problem("T3001", node, f"{what} takes {show(a)}, found {show(b)}")

    # ---- one definition

    def definition(self, item):
        params, result = item.aux
        self.late, self.empties, self.called, self.locals, self.count = [], [], set(), set(), 0
        self.reads = []
        scope, slots = {}, []
        for name, t in params:
            slots.append(self.bind(scope, name, t))
        body = item.one("Body", "BodyBlock").kids[0]
        self.result = result
        self.same(result, self.expr(body, scope, result), body, "the result")
        self.settle(True)
        for phase in ("Remainder", "Negate"):
            for kind, node, t in self.late:
                if kind == phase and isinstance(prune(t), Var):
                    unify(t, NAT if kind == "Remainder" else INT)
        for node, t in self.empties:
            for v in free(t):
                if v.needs == "int":
                    unify(v, INT)
                else:
                    self.problem("T3011", node, "nothing in the body says its element type")
        for kind, node, t in self.late:
            t = prune(t)
            if kind == "literal" and isinstance(t, Var):
                unify(t, INT)
            elif kind == "Remainder" and t.name != "Nat":
                self.problem("T3015", node, f"`%` is an error on {show(t)}: write `rem(a, b)` or `mod(a, b)`")
            elif kind == "Negate" and t.name == "Nat":
                self.problem("T3001", node, "a Nat has no negative")
        both = {n for n in self.locals & self.called if n in PRELUDE}
        if both:
            self.problem("T2009", item, f"`{sorted(both)[0]}` is a local and a prelude function called in the same function")
        return slots, body

    def settle(self, last=False):
        """Give their types to the fields read before the text said of what (hebra-long)."""
        moved = True
        while moved:
            moved = False
            for read in list(self.reads):
                t, node, result = read
                if last or not isinstance(prune(t), Var):
                    if isinstance(prune(t), Var):
                        continue
                    self.reads.remove(read)
                    if node.kind == "With":
                        self.updated(prune(t), node, result)
                    else:
                        self.same(self.member_of(t, node), result, node, "the field")
                    moved = True
        if last and self.reads:
            t, node, _ = self.reads[0]
            self.problem("T3011", node, "the type of what is read here is not known by the end of the function")

    def bind(self, scope, name, t, mutable=False):
        if name == "_":
            return None
        self.count += 1
        self.locals.add(name)
        scope[name] = Local(f"{name}#{self.count}", t, mutable, self.depth)
        return scope[name].slot

    # ---- statements

    def block(self, node, scope, expected=None):
        """The type of a block: that of its last expression, or unit."""
        scope, last, diverges = dict(scope), UNIT, False
        for i, s in enumerate(node.kids):
            final = i == len(node.kids) - 1
            if s.kind == "ExpressionStatement":
                last = self.expr(s.kids[0], scope, expected if final else None)
                if not final:
                    self.dropped(s, last)
            else:
                last = self.statement(s, scope)
            diverges = diverges or never(last)
        return NEVER if diverges and prune(last) is UNIT else last

    def dropped(self, node, t):
        t = prune(t)
        if isinstance(t, Var) or not (t.name == "Never" or t.name == "Tuple" and not t.args):
            self.problem("T2007", node, f"a value of type {show(t)} is dropped")

    def statement(self, s, scope):
        kind = s.kind
        if kind == "Binding":
            written = self.types.read(s.aux) if s.aux else None   # a type the author wrote (T-027, part 3)
            t = self.expr(s.kids[1], scope, written)
            if written:
                self.same(written, t, s, "the type written")
                t = written
            names = [n for n in self.names(s.kids[0]) if n in scope]
            if names:
                self.problem("T2004", s, f"`{names[0]}` is already bound here")
            self.pattern(s.kids[0], t, scope, "mutable" in s.words)
            if self.useful([[s.kids[0]]], [t]):
                self.problem("T3012", s, "a `let` pattern must always match")
        elif kind == "Assignment":
            t = self.place(s.kids[0], scope)
            value = self.expr(s.kids[1], scope, t)
            self.same(t, value, s, "the variable")
            if s.words[0] != "Replace":
                self.arithmetic(s.words[0], s, t)
        elif kind == "For":
            t = self.element(self.expr(s.kids[1], scope), s.kids[1])
            inner = dict(scope)
            self.pattern(s.kids[0], t, inner)
            self.loop_body(s.kids[2], inner)
        elif kind == "While":
            self.same(BOOL, self.expr(s.kids[0], scope, BOOL), s.kids[0], "a condition")
            self.loop_body(s.kids[1], scope)
            if s.kids[0].kind == "Boolean" and s.kids[0].words[0] == "true" and not self.breaks(s.kids[1]):
                return NEVER
        elif kind == "Return":
            t = self.expr(s.kids[0], scope, self.result) if s.kids else UNIT
            self.same(self.result, t, s, "the result")
            return NEVER
        elif kind in ("Break", "Continue"):
            return NEVER
        else:
            raise Unsupported(f"a statement {kind}")
        return UNIT

    def loop_body(self, block, scope):
        self.dropped(block, self.block(block, scope))

    def breaks(self, node):
        return any(k.kind == "Break" or k.kind not in ("For", "While", "Lambda") and self.breaks(k) for k in node.kids)

    def place(self, node, scope):
        """The type of what an assignment writes."""
        root = node
        while root.kind in ("Index", "Member"):
            root = root.kids[0]
        local = scope.get(root.text) if root.kind == "Reference" else None
        if local is None:
            self.problem("T2011", node, "nothing is declared by this name: write `let` or `var`")
        if not local.mutable:
            self.problem("T2004", node, f"`{root.text}` is not a `var`")
        if local.depth != self.depth:
            self.problem("T2008", node, "a lambda cannot assign to a variable of the function around it")
        return self.expr(node, scope)

    def element(self, t, node):
        t = prune(t)
        if isinstance(t, Var):
            v = Var()
            unify(t, lst(v))
            return v
        if t.name in ("List", "Set"):
            return t.args[0]
        if t.name == "Map":
            return Con("Tuple", *t.args)
        if t.name == "Never":
            return Var()
        self.problem("T3001", node, f"{show(t)} cannot be iterated")

    # ---- patterns

    def names(self, p):
        return ([p.text] if p.kind == "BindingPattern" and p.text != "_" else []) + [n for k in p.kids for n in self.names(k)]

    def pattern(self, p, t, scope, mutable=False):
        p.t = t
        if p.kind == "BindingPattern":
            p.slot = self.bind(scope, p.text, t, mutable)
        elif p.kind == "TuplePattern":
            parts = [Var() for _ in p.kids]
            self.same(t, Con("Tuple", *parts), p, "the pattern")
            for k, part in zip(p.kids, parts):
                self.pattern(k, part, scope)
        elif p.kind == "LiteralPattern":
            literal = p.kids[0]
            self.same(t, self.expr(literal, scope), p, "the pattern")
        elif p.kind == "ConstructorPattern":
            c = self.constructor(p.all("Name")[-1], p)
            params, result = c.scheme.fresh()
            self.same(t, result, p, "the pattern")
            group = p.one("Fields")
            fields = group.kids if group else []
            p.aux = c.name, self.arrange(fields, c, p, partial=any(f.one("Label") for f in fields)) if group else [None] * len(params)
            if group is None and params:
                self.problem("T3001", p, f"`{c.name}` holds values: write a pattern for them")
            for f, part in zip(p.aux[1], params):
                if f is not None:
                    self.pattern(f.kids[-1], part, scope)
        else:
            raise Unsupported(f"a pattern {p.kind}")

    def constructor(self, name, node):
        found = self.types.constructors.get(name.text)
        if found is None:
            self.problem("T2002", node, f"no constructor `{name.text}`")
        return found

    def arrange(self, given, c, node, partial=False):
        """The arguments or field patterns of a constructor, in the order of its fields."""
        out, position = [None] * len(c.labels), 0
        for g in given:
            label = g.text if g.kind == "Argument" else (g.one("Label").text if g.one("Label") else None)
            if label is None:
                i, position = position, position + 1
            elif label in c.labels:
                i = c.labels.index(label)
            else:
                self.problem("T3001", g, f"`{c.name}` has no field `{label}`")
            if i >= len(out) or out[i] is not None:
                self.problem("T3001", g, f"`{c.name}` takes {len(out)} values")
            out[i] = g
        if None in out and not partial:
            self.problem("T3001", node, f"`{c.name}` takes {len(out)} values, found {len(given)}")
        return out

    def useful(self, rows, types):
        """Whether some value of `types` is matched by no row (Maranget's algorithm)."""
        if not types:
            return not rows
        t = prune(types[0])
        heads = {}
        for row in rows:
            head = self.head(row[0])
            if head is not None:
                heads.setdefault(head[0], len(head[1]))
        name = None if isinstance(t, Var) else t.name
        if name == "Tuple":
            full = {"()": t.args}
        elif name == "Bool":
            full = {"true": [], "false": []}
        elif name in self.types.sums:
            full = {}
            for c in self.types.sums[name]:
                params, result = self.types.constructors[c].scheme.fresh()
                unify(result, t)
                full[c] = params
        else:
            full = None
        if full is not None and (set(heads) >= set(full) or name == "Tuple" and heads):
            for c, parts in full.items():
                chosen = []
                for row in rows:
                    head = self.head(row[0])
                    if head is None:
                        chosen.append([None] * len(parts) + row[1:])
                    elif head[0] == c:
                        chosen.append(list(head[1]) + row[1:])
                if self.useful(chosen, list(parts) + types[1:]):
                    return True
            return False
        return self.useful([row[1:] for row in rows if self.head(row[0]) is None], types[1:])

    def head(self, p):
        if p is None or p.kind == "BindingPattern":
            return None
        if p.kind == "TuplePattern":
            return "()", p.kids
        if p.kind == "ConstructorPattern":
            return p.aux[0], [f and f.kids[-1] for f in p.aux[1]]
        literal = p.kids[0]
        return (literal.words[0] if literal.words else repr([k.text for k in literal.kids])), []

    # ---- expressions

    def expr(self, node, scope, expected=None):
        node.t = getattr(self, "x_" + node.kind, self.unknown)(node, scope, expected)
        return node.t

    def unknown(self, node, scope, expected):
        raise Unsupported(f"an expression {node.kind}")

    def x_Integer(self, node, scope, expected):
        t = Var("int")
        self.late.append(("literal", node, t))
        if node.words[0].startswith("-"):
            self.late.append(("Negate", node, t))
        return t

    def x_Decimal(self, node, scope, expected):
        return FLOAT

    def x_Boolean(self, node, scope, expected):
        return BOOL

    def x_Text(self, node, scope, expected):
        for part in node.all("Interpolation"):
            self.expr(part.kids[0], scope)
        return STR

    def x_Parenthesised(self, node, scope, expected):
        return self.expr(node.kids[0], scope, expected)

    def x_Try(self, node, scope, expected):
        return self.expr(node.kids[0], scope, expected)

    def x_Block(self, node, scope, expected):
        return self.block(node, scope, expected)

    def x_Tuple(self, node, scope, expected):
        e = prune(expected) if expected is not None else None
        parts = e.args if isinstance(e, Con) and e.name == "Tuple" and len(e.args) == len(node.kids) else [None] * len(node.kids)
        return Con("Tuple", *[self.expr(k, scope, p) for k, p in zip(node.kids, parts)])

    def x_List(self, node, scope, expected):
        t = Var()
        e = prune(expected) if expected is not None else None
        if isinstance(e, Con) and e.name == "List":
            t = e.args[0]
        for k in node.kids:
            self.same(t, self.expr(k, scope, t), k, "the list")
        if not node.kids:
            self.empties.append((node, t))
        return lst(t)

    def x_Map(self, node, scope, expected):
        k, v = Var(), Var()
        for entry in node.kids:
            self.same(k, self.expr(entry.kids[0], scope), entry.kids[0], "the map's keys")
            self.same(v, self.expr(entry.kids[1], scope), entry.kids[1], "the map's values")
        if not node.kids:
            self.empties.append((node, Con("Tuple", k, v)))
        return Con("Map", k, v)

    def x_Reference(self, node, scope, expected):
        if node.text in scope:
            node.slot = scope[node.text].slot
            return scope[node.text].t
        scheme = self.named(node.text, node)
        params, result = scheme.fresh()
        return Con("Fn", *params, result)

    def named(self, name, node):
        self.called.add(name)
        if name in self.functions:
            return Scheme([t for _, t in self.functions[name].aux[0]], self.functions[name].aux[1])
        if name not in PRELUDE:
            self.problem("T2002", node, f"no name `{name}`")
        scheme = PRELUDE[name]
        if isinstance(scheme, Exception):
            raise scheme
        if scheme is None:
            raise Unsupported("`len` as a value")
        return scheme

    def x_Constructor(self, node, scope, expected):
        c = self.constructor(node, node)
        params, result = c.scheme.fresh()
        if c.name == "None":
            self.empties.append((node, result))
        return Con("Fn", *params, result) if params else result

    def x_Fail(self, node, scope, expected):
        self.expr(node.kids[0], scope)
        return NEVER

    def x_Unary(self, node, scope, expected):
        if node.words[0] == "Not":
            self.same(BOOL, self.expr(node.kids[0], scope, BOOL), node, "`!`")
            return BOOL
        t = self.expr(node.kids[0], scope, expected)
        self.same(Var("num"), t, node, "`-`")
        self.late.append(("Negate", node, t))
        return t

    def arithmetic(self, operator, node, t):
        if LEAN and operator == "Add" and getattr(prune(t), "name", None) in ("Str", "List" if LONG else "Str"):
            return
        if operator == "Divide":
            p = prune(t)
            if isinstance(p, Con) and p.name in INTEGERS or isinstance(p, Var) and p.needs == "int":
                self.problem("T3015", node, "`/` on integers: write `div(a, b)` or `floor_div(a, b)`")
            self.same(FLOAT, t, node, "`/`")
            return
        self.same(Var("num"), t, node, f"`{operator}`")
        if operator == "Remainder":
            self.late.append(("Remainder", node, t))

    def x_Binary(self, node, scope, expected):
        operator, (left, right) = node.words[0], node.kids
        if operator in ("And", "Or"):
            for k in node.kids:
                self.same(BOOL, self.expr(k, scope, BOOL), k, f"`{operator}`")
            return BOOL
        a = self.expr(left, scope)
        b = self.expr(right, scope, a)
        self.same(a, b, node, f"the right side of `{operator}`")
        if operator in ("Add", "Subtract", "Multiply", "Divide", "Remainder"):
            self.arithmetic(operator, node, a)
            return a
        return BOOL

    def x_Implies(self, node, scope, expected):
        for k in node.kids:
            self.same(BOOL, self.expr(k, scope, BOOL), k, "`implies`")
        return BOOL

    def x_If(self, node, scope, expected):
        condition, then, otherwise = node.kids[0], node.kids[1], node.one("Else")
        self.same(BOOL, self.expr(condition, scope, BOOL), condition, "a condition")
        a = self.expr(then, scope, expected if otherwise else None)
        if otherwise is None:
            self.dropped(then, a)
            return UNIT
        return self.join(a, self.expr(otherwise.kids[0], scope, expected), otherwise.kids[0], "`else`")

    def join(self, a, b, node, what):
        self.same(a, b, node, what)
        return b if never(a) else a

    def arms(self, node, subject, arms, scope, expected, t):
        rows = []
        for arm in arms:
            inner = dict(scope)
            self.pattern(arm.kids[0], subject() if callable(subject) else subject, inner)
            guard = arm.one("Guard")
            if guard:
                self.same(BOOL, self.expr(guard.kids[0], inner, BOOL), guard.kids[0], "a guard")
            else:
                rows.append([arm.kids[0]])
            t = self.join(t, self.expr(arm.kids[-1], inner, expected), arm.kids[-1], "an arm")
        return t, rows

    def x_Match(self, node, scope, expected):
        subject = self.expr(node.kids[0], scope)
        t, rows = self.arms(node, subject, node.all("Arm"), scope, expected, NEVER)
        if self.useful(rows, [subject]):
            self.problem("T3013", node, "a `match` must cover every case")
        return t

    def x_Catch(self, node, scope, expected):
        # A failure may be of several types: each arm's pattern is read at a type of its own.
        return self.arms(node, lambda: Var(), node.all("Arm"), scope, expected, self.expr(node.kids[0], scope, expected))[0]

    def x_LeadingMember(self, node, scope, expected):
        node.slot = scope["."].slot
        return self.member_of(scope["."].t, node)

    def member_of(self, t, node):
        name = node.text if node.text is not None else node.words[0].lstrip("#")
        if LONG and self.reads and isinstance(prune(t), Var):
            self.settle()
        t = prune(t)
        if isinstance(t, Var):
            if LONG and not name.isdigit():
                self.reads.append((t, node, result := Var()))
                return result
            self.problem("T3011", node, f"the type of what `.{name}` reads is not known here")
        if t.name == "Tuple" and name.isdigit():
            if int(name) >= len(t.args):
                self.problem("T3001", node, f"{show(t)} has no position {name}")
            node.aux = int(name)
            return t.args[int(name)]
        field = self.field(t, name)
        if field is None:
            self.problem("T3001", node, f"{show(t)} has no field `{name}`")
        node.aux, found = field
        return found

    def field(self, t, name):
        c = self.types.constructors.get(t.name) if isinstance(t, Con) and self.types.sums.get(t.name) == [t.name] else None
        if c is None or name not in c.labels:
            return None
        params, result = c.scheme.fresh()
        unify(result, t)
        return c.labels.index(name), params[c.labels.index(name)]

    def qualified(self, node, scope):
        """`a.b` as a name, when `a` is no local."""
        parts = []
        while node.kind == "Member" and node.text:
            parts.append(node.text)
            node = node.kids[0]
        if node.kind != "Reference" or node.text in scope or not parts:
            return None
        name = ".".join([node.text] + parts[::-1])
        return name if name in self.functions else None

    def x_Member(self, node, scope, expected):
        return self.member_of(self.expr(node.kids[0], scope), node)

    def x_Index(self, node, scope, expected):
        subject = prune(self.expr(node.kids[0], scope))
        index = self.expr(node.kids[1], scope)
        if isinstance(subject, Con) and subject.name == "Map":
            self.same(subject.args[0], index, node.kids[1], "the key")
            return subject.args[1]
        t = Var()
        self.same(lst(t), subject, node.kids[0], "an index")
        self.same(Var("int"), index, node.kids[1], "an index")   # CHOICE: Int or Nat; below zero is out of range
        return t

    def x_With(self, node, scope, expected):
        t = self.expr(node.kids[0], scope)
        node.aux = []
        if LONG and isinstance(prune(t), Var):
            self.settle()
        if LONG and isinstance(prune(t), Var):
            self.reads.append((t, node, [self.expr(a.kids[0], scope) for a in node.all("Argument")]))
            return t
        self.updated(prune(t), node, None, scope)
        return t

    def updated(self, t, node, given, scope=None):
        """The fields of a `with`: `given` has the types of their values when they were read before."""
        for i, a in enumerate(node.all("Argument")):
            field = self.field(t, a.text)
            if field is None:
                self.problem("T3001", a, f"{show(t)} has no field `{a.text}`")
            self.same(field[1], given[i] if given is not None else self.expr(a.kids[0], scope, field[1]), a, f"`{a.text}`")
            node.aux.append(field[0])

    def x_Lambda(self, node, scope, expected):
        params = node.one("Params").kids if node.one("Params") else node.kids[:1]
        e = prune(expected) if expected is not None else None
        given = e.args[:-1] if isinstance(e, Con) and e.name == "Fn" else [Var() for _ in params]
        node.aux = "plain"
        if len(given) == 1 and len(params) > 1:
            parts = [Var() for _ in params]
            self.same(given[0], Con("Tuple", *parts), node, "the lambda")
            given, node.aux = parts, "unpack"
        if len(given) != len(params):
            self.problem("T3001", node, f"a function of {len(given)} arguments goes here, found one of {len(params)}")
        self.depth += 1
        inner = dict(scope)
        for p, t in zip(params, given):
            self.lambda_param(p, t, inner)
        node.slot = params
        saved, self.result = self.result, Var()
        body = self.expr(node.kids[-1], inner, e.args[-1] if isinstance(e, Con) and e.name == "Fn" else None)
        self.same(self.result, body, node, "the lambda's result")
        self.result = saved
        self.depth -= 1
        return Con("Fn", *(given if node.aux == "plain" else [Con("Tuple", *given)]), body)

    def lambda_param(self, p, t, scope):
        if p.kind == "TupleParam":
            parts = [Var() for _ in p.kids]
            self.same(t, Con("Tuple", *parts), p, "the parameter")
            for k, part in zip(p.kids, parts):
                self.lambda_param(k, part, scope)
        elif p.kind == "Param":
            p.slot = self.bind(scope, p.text, t)
        else:
            self.lambda_param(p.kids[0], t, scope)

    # ---- calls

    def argument(self, a, scope, expected):
        node = a.kids[-1] if a.kind == "Argument" else a
        if a.kind != "Argument" or "implicit" not in a.words:
            return self.expr(node, scope, expected)
        e = prune(expected)
        given = e.args[0] if isinstance(e, Con) and e.name == "Fn" and len(e.args) == 2 else Var()
        self.depth += 1
        inner = dict(scope)
        self.count += 1
        inner["."] = Local(f".#{self.count}", given, False, self.depth)
        a.slot = inner["."].slot
        body = self.expr(node, inner)
        self.depth -= 1
        return Con("Fn", given, body)

    def x_Pipeline(self, node, scope, expected):
        subject, stage = node.kids
        name = ".".join(n.text for n in stage.all("Name"))
        args = stage.one("Arguments").kids if stage.one("Arguments") else []
        return self.call(node, name, [subject] + args, scope)

    def x_Call(self, node, scope, expected):
        callee, args = node.kids[0], node.kids[1:]
        if callee.kind == "Constructor":
            c = self.constructor(callee, node)
            params, result = c.scheme.fresh()
            if expected is not None and isinstance(prune(expected), Con) and prune(expected).name == prune(result).name:
                self.same(expected, result, node)
            node.aux = "constructor", c.name, self.arrange(args, c, node)
            for a, p in zip(node.aux[2], params):
                self.same(p, self.argument(a, scope, p), a, f"`{c.name}`")
            return result
        if callee.kind == "Member" and callee.text:
            name = self.qualified(callee, scope)
            if name:
                return self.call(node, name, args, scope)
            subject = self.expr(callee.kids[0], scope)
            if self.field(prune(subject), callee.text) is None:
                return self.call(node, callee.text, [callee.kids[0]] + args, scope, known=subject)
        elif callee.kind == "Reference" and callee.text not in scope:
            return self.call(node, callee.text, args, scope)
        t = self.expr(callee, scope)
        given = [self.argument(a, scope, Var()) for a in args]
        result = Var()
        self.same(t, Con("Fn", *given, result), node, "the function")
        node.aux = "value", callee, args
        return result

    def call(self, node, name, args, scope, known=None):
        node.aux = "named", name, args
        if name in scope:
            local = scope[name]
            result = Var()
            self.same(local.t, Con("Fn", *[self.argument(a, scope, Var()) for a in args], result), node, f"`{name}`")
            node.aux = "local", local.slot, args
            return result
        if name in self.types.constructors:
            raise Unsupported("a constructor as a stage")
        if name == "len" and name not in self.functions:
            self.called.add(name)
            t = prune(known or self.argument(args[0], scope, None)) if len(args) == 1 else UNIT
            if not (isinstance(t, Con) and t.name in ("List", "Str", "Map", "Set")):
                self.problem("T3001", node, f"`len` does not take {show(t)}")
            return NAT
        if WIDE and name == "slice" and name not in self.functions and len(args) == 3:   # of a list too, as `len`
            t = prune(known or self.argument(args[0], scope, None))
            if isinstance(t, Con) and t.name == "List":
                self.called.add(name)
                for a in args[1:]:
                    self.same(NAT, self.argument(a, scope, NAT), a, "`slice`")
                return t
            known = t
        params, result = self.named(name, node).fresh()
        if len(params) != len(args):
            self.problem("T3001", node, f"`{name}` takes {len(params)} arguments, found {len(args)}")
        for i, (a, p) in enumerate(zip(args, params)):
            if a.kind == "Argument" and a.text:
                self.problem("T3001", a, f"`{name}` takes its arguments by position")
            t = known if i == 0 and known is not None else self.argument(a, scope, p)
            real = prune(t)
            if name not in self.functions and prune(p).name == "List" if isinstance(prune(p), Con) else False:
                if isinstance(real, Con) and real.name in ("Map", "Set"):   # iterated as pairs, or as its members
                    t = lst(self.element(real, a))
            self.same(p, t, a, f"`{name}`, argument {i + 1},")
        return result
