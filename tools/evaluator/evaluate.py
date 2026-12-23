"""Run a TRAMA program whose types check.py found (T-027). A judge for measurements, not an engine.

Every expression becomes a Python closure over one dictionary per call. Lists and tuples are Python
tuples and maps are dictionaries that are never changed in place, so a value behaves like a copy.
"""

import math

from check import LEAN, LONG, ONE_INTEGER, WIDE, PRELUDE, Checker, Con, TypeProblem, Unsupported, prune
from tree import parse, parse_typed


class Panic(Exception):
    pass


class Failure(Exception):
    def __init__(self, value):
        super().__init__(value)
        self.value = value


class Return(Exception):
    def __init__(self, value):
        self.value = value


class Break(Exception):
    pass


class Continue(Exception):
    pass


class V(tuple):
    """A value of a record, a sum or a distinct type: its constructor, then its fields."""
    __slots__ = ()


NONE = V(("None",))
UNIT = ()
LIMITS = {"Int": (-2 ** 63, 2 ** 63 - 1), "Nat": (0, 2 ** 64 - 1)}


def some(x):
    return V(("Some", x))


def panic(message):
    raise Panic(message)


def fits(n, name):
    low, high = LIMITS[name]
    if not low <= n <= high:
        panic(f"{n} does not fit in {name}")
    return n


def seq(x):
    return tuple(x.items()) if isinstance(x, dict) else x


def equal(a, b):
    """`==` where floats may be inside: a NaN equals nothing, itself included, which `==` on Python's tuples skips."""
    if isinstance(a, tuple) and isinstance(b, tuple):
        return len(a) == len(b) and all(map(equal, a, b))
    if isinstance(a, dict) and isinstance(b, dict):
        return a.keys() == b.keys() and all(equal(v, b[k]) for k, v in a.items())
    return a == b


def floats(t):
    t = prune(t)
    return isinstance(t, Con) and (t.name == "Float" or any(map(floats, t.args)))


def key(x):
    """The place of a value in the order of the language: floats in a total order, NaN last."""
    if isinstance(x, float):
        return (1, 0.0, 0) if math.isnan(x) else (0, x, 0 if math.copysign(1, x) < 0 else 1)
    if isinstance(x, V):
        raise Unsupported("the order of a declared type")
    return tuple(map(key, x)) if isinstance(x, tuple) else x


def text(x):
    if isinstance(x, bool):
        return "true" if x else "false"
    if isinstance(x, float):   # CHOICE: spec/cases §4
        if math.isnan(x):
            return "NaN"
        said = repr(x)
        if "e" in said:
            head, e = said.split("e")
            return (head if "." in head else head + ".0") + "e" + str(int(e))
        return said
    if isinstance(x, (int, str)):
        return str(x)
    raise Unsupported("the text of a value that is no scalar")


def uniq_by(xs, f):
    seen, out = set(), []
    for x in seq(xs):
        k = key(f(x))
        if k not in seen:
            seen.add(k)
            out.append(x)
    return tuple(out)


def group_by(xs, f):
    out = {}
    for x in seq(xs):
        out.setdefault(f(x), []).append(x)
    return {k: tuple(v) for k, v in out.items()}


def slice_(s, a, b):
    return s[a:b] if a <= b <= len(s) else panic(f"slice {a} to {b} of a text of {len(s)}")


def split(s, sep):
    return tuple(s.split(sep)) if sep else panic("split by an empty text")


def pad(s, n, fill):
    return fill * (n - len(s)) + s if len(fill) == 1 else panic("the fill is not one character")


def lines(s):
    parts = s.replace("\r\n", "\n").split("\n")
    return tuple(parts[:-1] if parts[-1] == "" else parts)


def digits(s, sign, name):
    body = s[1:] if sign and s.startswith("-") else s
    if not (body and body.isascii() and body.isdigit()) or not LIMITS[name][0] <= int(s) <= LIMITS[name][1]:
        raise Failure(V(("ParseError",)))
    return int(s)


def parse_float(s):
    import re
    if not re.fullmatch(r"-?[0-9]+(\.[0-9]+)?([eE][+-]?[0-9]+)?", s, re.A) or math.isinf(float(s)):
        raise Failure(V(("ParseError",)))
    return float(s)


def convert(name):
    def go(x):
        if isinstance(x, float) and not math.isfinite(x):
            panic("no integer for this float")
        return fits(math.trunc(x), name)
    return go


def round_(x):
    if not math.isfinite(x):
        panic("no integer for this float")
    n = math.floor(abs(x))
    n += abs(x) - n >= 0.5
    return fits(n if x >= 0 else -n, "Int")


def nonzero(f):
    return lambda a, b: f(a, b) if b != 0 else panic("division by zero")


def quotient(a, b):
    q = abs(a) // abs(b)
    return fits(q if (a < 0) == (b < 0) else -q, "Int")


def split_once(s, sep):
    a, found, b = s.partition(sep) if sep else panic("split by an empty text")
    return some((a, b)) if found else NONE


WHITE = "\t\n\v\f\r \x85\xa0\u1680\u2000\u2001\u2002\u2003\u2004\u2005\u2006\u2007\u2008\u2009\u200a\u2028\u2029\u202f\u205f\u3000"


def words(s):
    for c in WHITE:
        s = s.replace(c, " ")
    return tuple(w for w in s.split(" ") if w)


def repeat(x, n):
    return (x,) * n if n < 10 ** 8 else panic("out of memory")


LIBRARY = {
    "len": len, "is_empty": lambda xs: not xs, "contains": lambda xs, x: any(equal(x, y) for y in seq(xs)), "push": lambda xs, x: seq(xs) + (x,),
    "concat": lambda a, b: seq(a) + seq(b), "flatten": lambda xss: tuple(x for xs in seq(xss) for x in seq(xs)),
    "take": lambda xs, n: seq(xs)[:n], "drop": lambda xs, n: seq(xs)[n:], "drop_last": lambda xs, n: seq(xs)[:max(0, len(xs) - n)],
    "range": lambda a, b: tuple(range(a, b)), "enumerate": lambda xs: tuple(enumerate(seq(xs))), "uniq": lambda xs: uniq_by(xs, lambda x: x),
    "repeat": repeat, "filter": lambda xs, f: tuple(x for x in seq(xs) if f(x)), "map": lambda xs, f: tuple(f(x) for x in seq(xs)),
    "group_by": group_by, "sort": lambda xs: tuple(sorted(seq(xs), key=key)), "sort_by": lambda xs, f: tuple(sorted(seq(xs), key=lambda x: key(f(x)))),
    "sort_desc": lambda xs, f: tuple(sorted(seq(xs), key=lambda x: key(f(x)), reverse=True)), "reverse": lambda xs: seq(xs)[::-1],
    "uniq_by": uniq_by, "any": lambda xs, f: any([f(x) for x in seq(xs)]), "all": lambda xs, f: all([f(x) for x in seq(xs)]),
    "count": lambda xs, f: sum(1 for x in seq(xs) if f(x)), "first": lambda xs: some(seq(xs)[0]) if xs else NONE,
    "last": lambda xs: some(seq(xs)[-1]) if xs else NONE, "minimum": lambda xs: some(min(seq(xs), key=key)) if xs else NONE,
    "maximum": lambda xs: some(max(seq(xs), key=key)) if xs else NONE, "min": lambda a, b: min(a, b, key=key), "max": lambda a, b: max(a, b, key=key),
    "to_float": float, "to_int": convert("Int"), "to_nat": convert("Nat"), "round": round_, "is_nan": math.isnan, "same": lambda a, b: key(a) == key(b),
    "div": nonzero(quotient), "rem": nonzero(lambda a, b: a - b * quotient(a, b) if (a, b) != (-2 ** 63, -1) else 0),
    "floor_div": nonzero(lambda a, b: fits(a // b, "Int")), "mod": nonzero(lambda a, b: a % b), "divmod": nonzero(divmod),
    "unreachable": lambda: panic("unreachable"), "to_str": text, "lower": str.lower, "upper": str.upper, "trim": lambda s: s.strip(WHITE),
    "lines": lines, "words": words, "chars": tuple, "split": split, "join": lambda xs, sep: sep.join(seq(xs)), "slice": slice_,
    "starts_with": str.startswith, "ends_with": str.endswith, "pad_left": pad, "find": lambda s, sub: some(s.index(sub)) if sub in s else NONE,
    "split_once": split_once, "parse_nat": lambda s: digits(s, False, "Nat"), "parse_int": lambda s: digits(s, True, "Int"), "parse_float": parse_float,
    "get": lambda m, k: some(m[k]) if k in m else NONE, "get_or": lambda m, k, d: m.get(k, d), "has": lambda m, k: k in m,
    "put": lambda m, k, v: {**m, k: v}, "counts": lambda xs: {k: len(v) for k, v in group_by(xs, lambda x: x).items()},
}


def power(a, b):
    """`pow` of the trial of T-027: it stops at the first step that does not fit."""
    if b < 0:
        panic("a negative exponent")
    if a in (0, 1, -1):
        return a ** (b if a >= 0 else b % 2)
    result = 1
    for _ in range(b):
        result = fits(result * a, "Int")
    return result


def no_negative(name, f, first):
    """With one type for whole numbers, a count or a position below zero is a panic, as `Nat` made impossible."""
    return lambda *args: f(*args) if all(n >= 0 for n in args[first:first + (2 if name == "slice" else 1)]) else panic(f"{name}: a negative number")


if ONE_INTEGER:
    LIBRARY |= {name: no_negative(name, LIBRARY[name], 1) for name in ("take", "drop", "drop_last", "repeat", "slice", "pad_left")}
def character(n):
    return chr(n) if 0 <= n < 0x110000 and not 0xD800 <= n < 0xE000 else panic(f"chr: {n} is no character")


def position(xs, x):
    return next((some(i) for i, y in enumerate(seq(xs)) if equal(x, y)), NONE)


if WIDE:
    LIBRARY |= {"zip": lambda a, b: tuple(zip(seq(a), seq(b))), "index_of": position,
                "replace": lambda s, old, new: s.replace(old, new) if old else panic("replace: an empty text"),
                "sqrt": lambda x: math.sqrt(x) if x >= 0 else math.nan, "chr": character,
                "ord": lambda c: ord(c) if len(c) == 1 else panic(f"ord: a text of {len(c)}")}
if LONG:
    LIBRARY |= {"keys": lambda m: tuple(m), "values": lambda m: tuple(m.values()),
                "remove": lambda m, k: {a: b for a, b in m.items() if not equal(a, k)}}
if LEAN:
    LIBRARY |= {"pow": power, "abs": lambda x: fits(abs(x), "Int") if isinstance(x, int) else abs(x)}


def add_up(xs, t):
    total = 0.0 if t == "Float" else 0
    for x in xs:
        total += x
    return total if t == "Float" else fits(total, t)


def operator(name, whole, at):
    """A binary operator at a type."""
    t = prune(whole)
    t = t.name if isinstance(t, Con) else "?"
    if name in ("Equal", "NotEqual") and t != "Float" and floats(whole):
        return equal if name == "Equal" else lambda a, b: not equal(a, b)
    if name in ("Equal", "NotEqual", "Less", "LessOrEqual", "Greater", "GreaterOrEqual"):
        if t in ("Int", "Nat", "Float", "Str", "Bool") or name in ("Equal", "NotEqual"):
            return {"Equal": lambda a, b: a == b, "NotEqual": lambda a, b: a != b, "Less": lambda a, b: a < b,
                    "LessOrEqual": lambda a, b: a <= b, "Greater": lambda a, b: a > b, "GreaterOrEqual": lambda a, b: a >= b}[name]
        less = {"Less": lambda a, b: a < b, "LessOrEqual": lambda a, b: a <= b, "Greater": lambda a, b: a > b, "GreaterOrEqual": lambda a, b: a >= b}[name]
        return lambda a, b: less(key(a), key(b))
    raw = {"Add": lambda a, b: a + b, "Subtract": lambda a, b: a - b, "Multiply": lambda a, b: a * b}
    if t == "Float":
        def divide(a, b):
            if b != 0:
                return a / b
            return math.nan if a == 0 or math.isnan(a) else math.copysign(math.inf, a) * math.copysign(1, b)
        return divide if name == "Divide" else raw[name]
    if LEAN and name == "Add" and (t == "Str" or LONG and t == "List"):
        return raw[name]
    if t not in LIMITS:
        raise Unsupported(f"arithmetic on {t} at {at}")
    if name == "Remainder":
        return nonzero(lambda a, b: a % b)
    low, high = LIMITS[t]
    go = raw[name]

    def checked(a, b):
        n = go(a, b)
        return n if low <= n <= high else panic(f"{at}: {n} does not fit in {t}")
    return checked


class Program:
    def __init__(self, source, typed=False):
        self.checker = Checker(parse_typed(source) if typed else parse(source))
        self.functions, self.laws = {}, {}
        ready = {name: self.checker.definition(item) for name, item in self.checker.functions.items()}
        self.law_problems = {}
        laws = {}
        for name, item in self.checker.laws.items():
            try:
                laws[name] = self.checker.definition(item)
            except TypeProblem as problem:
                self.law_problems[name] = str(problem)
        for name, (slots, body) in ready.items():
            self.functions[name] = self.function(slots, self.build(body))
        for name, (slots, body) in laws.items():
            try:
                self.laws[name] = self.function(slots, self.build(body))
            except Unsupported as problem:
                self.law_problems[name] = f"unsupported: {problem}"

    def function(self, slots, body):
        def call(*args):
            frame = dict(zip(slots, args))
            try:
                return body(frame)
            except Return as r:
                return r.value
        return call

    def name(self, t):
        t = prune(t)
        return t.name if isinstance(t, Con) else "?"

    # ---- statements and blocks

    def block(self, node):
        steps = [self.statement(s) for s in node.kids]
        if not steps:
            return lambda f: UNIT
        first, last = steps[:-1], steps[-1]
        if not first:
            return last

        def go(f):
            for s in first:
                s(f)
            return last(f)
        return go

    def statement(self, s):
        return getattr(self, "s_" + s.kind)(s)

    def s_ExpressionStatement(self, s):
        return self.build(s.kids[0])

    def s_Binding(self, s):
        value, bind = self.build(s.kids[1]), self.pattern(s.kids[0])

        def go(f):
            bind(value(f), f)
            return UNIT
        return go

    def s_Assignment(self, s):
        value, name = self.build(s.kids[1]), s.words[0]
        op = operator(name, s.kids[0].t, s.at) if name != "Replace" else None
        path, node = [], s.kids[0]
        while node.kind != "Reference":
            path.append((self.build(node.kids[1]), None) if node.kind == "Index" else (None, node.aux + (prune(node.kids[0].t).name != "Tuple")))
            node = node.kids[0]
        slot, path = node.slot, path[::-1]

        def write(old, keys, v):
            if not keys:
                return v if op is None else op(old, v)
            k, rest = keys[0], keys[1:]
            if isinstance(old, dict):
                if k not in old and (rest or op):
                    panic(f"{s.at}: no key {k!r}")
                return {**old, k: write(old.get(k), rest, v)}
            if not 0 <= k < len(old):
                panic(f"{s.at}: index {k} of {len(old)}")
            return type(old)(old[:k] + (write(old[k], rest, v),) + old[k + 1:])

        def go(f):
            keys = [i(f) if i else k for i, k in path]
            v = value(f)
            f[slot] = write(f[slot], keys, v)
            return UNIT
        return go

    def s_For(self, s):
        over, bind, body = self.build(s.kids[1]), self.pattern(s.kids[0]), self.block(s.kids[2])

        def go(f):
            for x in seq(over(f)):
                bind(x, f)
                try:
                    body(f)
                except Continue:
                    pass
                except Break:
                    break
            return UNIT
        return go

    def s_While(self, s):
        test, body = self.build(s.kids[0]), self.block(s.kids[1])

        def go(f):
            while test(f):
                try:
                    body(f)
                except Continue:
                    pass
                except Break:
                    break
            return UNIT
        return go

    def s_Return(self, s):
        value = self.build(s.kids[0]) if s.kids else lambda f: UNIT

        def go(f):
            raise Return(value(f))
        return go

    def s_Break(self, s):
        def go(f):
            raise Break()
        return go

    def s_Continue(self, s):
        def go(f):
            raise Continue()
        return go

    def pattern(self, p):
        """A function that matches a value, binds its names in the frame and says whether it matched."""
        if p.kind == "BindingPattern":
            slot = p.slot
            if slot is None:
                return lambda v, f: True

            def one(v, f):
                f[slot] = v
                return True
            return one
        if p.kind == "LiteralPattern":
            want = self.build(p.kids[0])({})
            return lambda v, f: v == want
        if p.kind == "TuplePattern":
            name, parts, start = None, [self.pattern(k) for k in p.kids], 0
        else:
            name, start = p.aux[0], 1
            parts = [self.pattern(k.kids[-1]) if k is not None else None for k in p.aux[1]]

        def many(v, f):
            if name is not None and v[0] != name:
                return False
            return all(part is None or part(v[i], f) for i, part in enumerate(parts, start))
        return many

    # ---- expressions

    def build(self, node):
        t = prune(node.t) if node.t is not None else None
        if isinstance(t, Con) and t.name in ("Map", "Set") and floats(t.args[0]):
            raise Unsupported("a map or a set with floats in its keys")   # Python joins 0.0 and -0.0
        return getattr(self, "e_" + node.kind)(node)

    def e_Integer(self, node):
        t = self.name(node.t)
        value = int(node.words[0].replace("_", ""))
        if t in LIMITS and not LIMITS[t][0] <= value <= LIMITS[t][1]:
            raise Unsupported(f"the literal {value} does not fit in {t}")
        return lambda f: value

    def e_Decimal(self, node):
        value = float(node.words[0].replace("_", ""))
        return lambda f: value

    def e_Boolean(self, node):
        value = node.words[0] == "true"
        return lambda f: value

    def e_Text(self, node):
        parts = [(k.text, None) if k.kind == "Part" else (None, self.build(k.kids[0])) for k in node.kids]
        if all(e is None for _, e in parts):
            value = "".join(t for t, _ in parts)
            return lambda f: value
        return lambda f: "".join(t if e is None else text(e(f)) for t, e in parts)

    def e_Parenthesised(self, node):
        return self.build(node.kids[0])

    e_Try = e_Parenthesised

    def e_Block(self, node):
        return self.block(node)

    def e_Tuple(self, node):
        parts = [self.build(k) for k in node.kids]
        return lambda f: tuple([p(f) for p in parts])

    e_List = e_Tuple

    def e_Map(self, node):
        entries = [(self.build(e.kids[0]), self.build(e.kids[1])) for e in node.kids]
        return lambda f: {k(f): v(f) for k, v in entries}

    def e_Reference(self, node):
        slot = node.slot
        if slot is not None:
            return lambda f: f[slot]
        target = self.target(node.text, node.t.args[-1])
        return lambda f: target

    def target(self, name, result):
        """The function a name calls; one of the program is looked up when it is called, since it may come later."""
        if name in self.checker.functions:
            table = self.functions
            return lambda *args: table[name](*args)
        if name == "sum":
            t = self.name(result)
            return lambda xs: add_up(seq(xs), t)
        if name == "sum_by":
            t = self.name(result)
            return lambda xs, f: add_up([f(x) for x in seq(xs)], t)
        if name not in LIBRARY:
            raise Unsupported(f"`{name}`")
        return LIBRARY[name]

    def e_Constructor(self, node):
        c = self.checker.types.constructors[node.text]
        if not c.labels:
            value = V((node.text,))
            return lambda f: value
        return lambda f: lambda *args: V((node.text, *args))

    def e_Fail(self, node):
        value = self.build(node.kids[0])

        def go(f):
            raise Failure(value(f))
        return go

    def e_Unary(self, node):
        value = self.build(node.kids[0])
        if node.words[0] == "Not":
            return lambda f: not value(f)
        t = self.name(node.t)
        return (lambda f: -value(f)) if t == "Float" else (lambda f: fits(-value(f), t))

    def e_Binary(self, node):
        a, b = map(self.build, node.kids)
        if node.words[0] == "And":
            return lambda f: a(f) and b(f)
        if node.words[0] == "Or":
            return lambda f: a(f) or b(f)
        op = operator(node.words[0], node.kids[0].t, node.at)
        return lambda f: op(a(f), b(f))

    def e_Implies(self, node):
        a, b = map(self.build, node.kids)
        return lambda f: not a(f) or b(f)

    def e_If(self, node):
        test, then = self.build(node.kids[0]), self.build(node.kids[1])
        other = self.build(node.one("Else").kids[0]) if node.one("Else") else lambda f: UNIT
        return lambda f: then(f) if test(f) else other(f)

    def arms(self, node):
        return [(self.pattern(a.kids[0]), self.build(a.one("Guard").kids[0]) if a.one("Guard") else None, self.build(a.kids[-1]))
                for a in node.all("Arm")]

    def e_Match(self, node):
        subject, arms = self.build(node.kids[0]), self.arms(node)

        def go(f):
            v = subject(f)
            for pattern, guard, body in arms:
                if pattern(v, f) and (guard is None or guard(f)):
                    return body(f)
            raise AssertionError("a match the checker called complete was not")
        return go

    def e_Catch(self, node):
        subject, arms = self.build(node.kids[0]), self.arms(node)

        def go(f):
            try:
                return subject(f)
            except Failure as failure:
                for pattern, guard, body in arms:
                    if pattern(failure.value, f) and (guard is None or guard(f)):
                        return body(f)
                raise
        return go

    def member(self, node, subject, t):
        i = node.aux + (prune(t).name != "Tuple")
        return lambda f: subject(f)[i]

    def e_LeadingMember(self, node):
        i, slot = node.words and node.words[0].startswith("#"), node.slot
        i = node.aux if i else node.aux + 1
        return lambda f: f[slot][i]

    def e_Member(self, node):
        return self.member(node, self.build(node.kids[0]), node.kids[0].t)

    def e_Index(self, node):
        subject, index = map(self.build, node.kids)

        def go(f):
            xs, i = subject(f), index(f)
            if isinstance(xs, dict):
                return xs[i] if i in xs else panic(f"{node.at}: no key {i!r}")
            return xs[i] if 0 <= i < len(xs) else panic(f"{node.at}: index {i} of {len(xs)}")
        return go

    def e_With(self, node):
        subject = self.build(node.kids[0])
        fields = [(i + 1, self.build(a.kids[0])) for i, a in zip(node.aux, node.all("Argument"))]

        def go(f):
            out = list(subject(f))
            for i, v in fields:
                out[i] = v(f)
            return V(out)
        return go

    def e_Lambda(self, node):
        binds, body, unpack = [self.param(p) for p in node.slot], self.build(node.kids[-1]), node.aux == "unpack"

        def make(f):
            held = dict(f)   # a lambda holds a copy of what is around it

            def call(*args):
                frame = dict(held)
                for bind, v in zip(binds, args[0] if unpack else args):
                    bind(v, frame)
                try:
                    return body(frame)
                except Return as r:
                    return r.value
            return call
        return make

    def param(self, p):
        if p.kind == "TupleParam":
            parts = [self.param(k) for k in p.kids]

            def many(v, f):
                for part, x in zip(parts, v):
                    part(x, f)
            return many
        if p.kind != "Param":
            return self.param(p.kids[0])
        slot = p.slot

        def one(v, f):
            f[slot] = v
        return one

    def argument(self, a):
        body = self.build(a.kids[-1] if a.kind == "Argument" else a)
        if a.kind != "Argument" or "implicit" not in a.words:
            return body
        slot = a.slot

        def make(f):
            held = dict(f)
            return lambda x: body({**held, slot: x})
        return make

    def e_Call(self, node):
        how, what, args = node.aux
        parts = [self.argument(a) for a in args]
        if how == "constructor":
            return lambda f: V((what, *[p(f) for p in parts]))
        if how == "local":
            return lambda f: f[what](*[p(f) for p in parts])
        if how == "value":
            callee = self.build(what)
            return lambda f: callee(f)(*[p(f) for p in parts])
        target = self.target(what, node.t)
        if len(parts) == 1:
            only = parts[0]
            return lambda f: target(only(f))
        if len(parts) == 2:
            a, b = parts
            return lambda f: target(a(f), b(f))
        return lambda f: target(*[p(f) for p in parts])

    e_Pipeline = e_Call


assert set(PRELUDE) - set(LIBRARY) <= {"sum", "sum_by", "now", "today", "field", "at", "as_str", "as_int", "as_float", "as_bool",
                                       "as_list", "as_map", "is_null"}, set(PRELUDE) - set(LIBRARY)
