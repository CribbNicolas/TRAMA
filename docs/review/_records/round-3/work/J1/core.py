"""core.py - a slice of the TRAMA core (ADR-0018): terms, resolver, encoding, hash, effect rows.

Two layers, because one is not enough (finding F3):
  named tree  - what a front end produces: names, labels, blocks of statements
  core term   - name-free: locals are positions (de Bruijn), blocks are let/seq, constructors are
                normalised to declaration order. This is what is encoded and hashed.

Core terms are tuples (tag, ...):
  ("lit", kind, value)  kind: int float str bool unit dur     ("var", i)   ("ref", qname)   ("tool", qname)
  ("call", f, args)  ("lam", n, body)  ("let", value, body)  ("set", i, value)  ("seq", a, b)
  ("ctor", name, ((label, t), ...))  ("field", t, label)  ("index", t, k)  ("tuple", ts)  ("list", ts)
  ("if", c, a, b)  ("match", t, ((pat, body), ...))  ("for", iter, pat, body)
  ("fail", t)  ("catch", t, arms)  ("ret", t)  ("break",)  ("continue",)  ("interp", parts)
patterns: ("pwild",) ("pbind",) ("plit", kind, v) ("pctor", name, ((label, pat), ...)) ("ptuple", ps) ("pas", pat)
"""
import hashlib
import struct

UNIT = ("lit", "unit", None)
TRUE, FALSE = ("lit", "bool", True), ("lit", "bool", False)
# Surface A only: Python method spellings of prelude functions ("!" = receiver goes last).
METHODS = {"strip": "trim", "startswith": "starts_with", "endswith": "ends_with", "splitlines": "lines",
           "lower": "lower", "upper": "upper", "split": "split", "get": "get", "items": "pairs",
           "keys": "keys", "values": "values", "join": "join!", "replace": "replace", "find": "find"}


class Cx:
    def __init__(self, surface, tools=(), methods=True):
        self.surface, self.tools, self.methods = surface, set(tools), methods
        self.ctors = {"Some": ("Option", ["0"]), "None": ("Option", [])}
        self.diags, self.dead = [], set()

    def diag(self, code, msg):
        self.diags.append((code, 0, msg))


def to_pat(t):
    if t[0] == "name":
        return ("pwild",) if t[1] == "_" else ("pbind", t[1])
    if t[0] == "tuple":
        return ("ptuple", [to_pat(x) for x in t[1]])
    raise ValueError("not a binding pattern")


def assign_to(target, value):
    """`target = value` as a named statement. `x[k] = v` is `x = put(x, k, v)` (choice C7)."""
    if target[0] == "name":
        return ("assign", target[1], value)
    if target[0] == "tuple":
        return ("bind", to_pat(target), value)
    if target[0] == "call" and target[1] == ("name", "at") and target[2][0][1][0] == "name":
        coll = target[2][0][1]
        return ("assign", coll[1], ("call", ("name", "put"), [(None, coll), target[2][1], (None, value)]))
    raise ValueError("assignment target outside the slice")


def qual(t, env):
    parts = []
    while t[0] == "field":
        parts.append(t[2])
        t = t[1]
    if t[0] == "name" and t[1] not in env and t[1][:1].islower() and parts:
        return ".".join([t[1]] + parts[::-1])
    return None


def idx(env, name):
    return env[::-1].index(name)


# ---------------------------------------------------------------- resolver: named tree -> core term
def R(t, env, cx):
    g = lambda x: R(x, env, cx)
    tag = t[0]
    if tag in ("lit", "break", "continue"):
        return t
    if tag == "name":
        n = t[1]
        if n in env:
            return ("var", idx(env, n))
        if n in cx.dead:
            cx.diag("S001", f"`{n}` was bound inside a block that has ended; bind it before the block")
        if n in cx.ctors and not cx.ctors[n][1]:
            return ("ctor", n, ())
        return ("ref", n)
    if tag == "field":
        q = qual(t, env)
        if q:
            return ("tool", q) if q in cx.tools else ("ref", q)
        return ("index", g(t[1]), int(t[2])) if t[2].isdigit() else ("field", g(t[1]), t[2])
    if tag == "call":
        f, args = t[1], list(t[2])
        if f[0] == "field" and qual(f, env) is None and cx.surface == "A":   # `x.m(a)` on a value
            m = METHODS.get(f[2]) if cx.methods else None
            if m:
                args = args + [(None, f[1])] if m.endswith("!") else [(None, f[1])] + args
                f = ("name", m.rstrip("!"))
            else:
                cx.diag("A050", f"method call `.{f[2]}(...)`: values have no methods; call a function")
        if f[0] == "name" and f[1] not in env and f[1] in cx.ctors:
            labels, given = cx.ctors[f[1]][1], {}
            for k, (l, a) in enumerate(args):
                given[l if l else (labels[k] if k < len(labels) else f"?{k}")] = a
            if set(given) != set(labels):
                cx.diag("T3000", f"constructor `{f[1]}` takes ({', '.join(labels)})")
            return ("ctor", f[1], tuple((l, g(given[l])) for l in labels if l in given))
        if any(l for l, _ in args):
            cx.diag("A044", "named arguments exist only for constructors")
        return ("call", g(f), tuple(g(a) for _, a in args))
    if tag == "lam":
        names, body = [], t[2]
        for k, p in enumerate(t[1]):
            if p[0] == "pbind":
                names.append(p[1])
            else:
                names.append(f"$p{k}")
                body = ("block", [("bind", p, ("name", f"$p{k}")), body])
        return ("lam", len(names), untail(R(body, env + names, cx)))
    if tag == "block":
        return RB(t[1], env, cx)
    if tag in ("assign", "bind"):
        return RB([t], env, cx)
    if tag in ("tuple", "list", "interp"):
        return (tag, tuple(g(x) for x in t[1]))
    if tag == "if":
        return ("if", g(t[1]), g(t[2]), g(t[3]) if t[3] else UNIT)
    if tag in ("match", "catch"):
        arms = []
        for p, b in t[2]:
            names = []
            p2 = RP(p, names, cx)
            arms.append((p2, R(b, env + names, cx)))
        return (tag, g(t[1]), tuple(arms))
    if tag == "for":
        names = []
        p = RP(t[1], names, cx)
        return ("for", g(t[2]), p, R(t[3], env + names, cx))
    if tag in ("fail", "ret"):
        return (tag, g(t[1]))
    raise ValueError(f"unknown named form {tag}")


def RB(stmts, env, cx):
    if not stmts:
        return UNIT
    s, rest = stmts[0], stmts[1:]
    if s[0] == "assign":
        v = R(s[2], env, cx)
        if s[1] in env:                       # choice C6: a slot is mutable iff something assigns it
            here = ("set", idx(env, s[1]), v)
            return ("seq", here, RB(rest, env, cx)) if rest else here
        body = RB(rest, env + [s[1]], cx)
        cx.dead.add(s[1])
        return ("let", v, body)
    if s[0] == "bind":
        names = []
        p = RP(s[1], names, cx)
        v = R(s[2], env, cx)
        body = RB(rest, env + names, cx)
        cx.dead.update(names)
        return ("match", v, ((p, body),))
    e = R(s, env, cx)
    return ("seq", e, RB(rest, env, cx)) if rest else e


def RP(p, names, cx):
    tag = p[0]
    if tag in ("pwild", "plit"):
        return p
    if tag == "pbind":
        names.append(p[1])
        return ("pbind",)
    if tag == "ptuple":
        return ("ptuple", tuple(RP(q, names, cx) for q in p[1]))
    if tag == "pas":
        names.append(p[1])
        return ("pas", RP(p[2], names, cx))
    name, args = p[1], p[2]
    labels = cx.ctors.get(name, (None, None))[1]
    if labels is None:
        cx.diag("S004", f"unknown constructor `{name}` in a pattern")
        labels = [l or str(k) for k, (l, _) in enumerate(args)]
    given = {(l if l else (labels[k] if k < len(labels) else f"?{k}")): q for k, (l, q) in enumerate(args)}
    return ("pctor", name, tuple((l, RP(given[l], names, cx) if l in given else ("pwild",)) for l in labels))


def always_exits(t):
    tag = t[0]
    if tag in ("ret", "fail"):
        return True
    if tag in ("seq", "let"):
        return always_exits(t[2])
    if tag == "if":
        return always_exits(t[2]) and always_exits(t[3])
    if tag == "match":
        return all(always_exits(b) for _, b in t[2])
    return False


def untail(t):
    """Choices C1, C2: `return e` in tail position is `e`; a guard `if c { return a }; rest` is `if c {a} else {rest}`."""
    tag = t[0]
    if tag == "ret":
        return untail(t[1])
    if tag == "let":
        return ("let", t[1], untail(t[2]))
    if tag == "seq":
        a, b = t[1], t[2]
        if a[0] == "if" and a[3] == UNIT and always_exits(a[2]):
            return ("if", a[1], untail(a[2]), untail(b))
        return ("seq", a, untail(b))
    if tag == "if":
        return ("if", t[1], untail(t[2]), untail(t[3]))
    if tag == "match":
        return (tag, t[1], tuple((p, untail(b)) for p, b in t[2]))
    if tag == "catch":
        return (tag, untail(t[1]), tuple((p, untail(b)) for p, b in t[2]))
    return t


# ---------------------------------------------------------------- encoding and hash (TRAMA-02 section 1)
TAGS = ["lit", "var", "ref", "tool", "call", "lam", "let", "set", "seq", "ctor", "field", "index", "tuple",
        "list", "if", "match", "for", "fail", "catch", "ret", "break", "continue", "interp",
        "pwild", "pbind", "plit", "pctor", "ptuple", "pas", "def"]
SCHEMA = {"var": "i", "ref": "s", "tool": "s", "call": "tT", "lam": "it", "let": "tt", "set": "it", "seq": "tt",
          "ctor": "sF", "field": "ts", "index": "ti", "tuple": "T", "list": "T", "if": "ttt", "match": "tA",
          "for": "ttt", "fail": "t", "catch": "tA", "ret": "t", "break": "", "continue": "", "interp": "T",
          "pwild": "", "pbind": "", "pctor": "sF", "ptuple": "T", "pas": "t", "def": "iSt"}
KINDS = ["int", "float", "str", "bool", "unit", "dur"]


def uv(n):
    out = b""
    while True:
        b, n = n & 0x7F, n >> 7
        out += bytes([b | (0x80 if n else 0)])
        if not n:
            return out


def sv(n):
    return uv(n * 2 if n >= 0 else -n * 2 - 1)


def es(s):
    b = s.encode("utf-8")
    return uv(len(b)) + b


def enc(t):
    tag = t[0]
    out = bytes([TAGS.index(tag)])
    if tag in ("lit", "plit"):
        k, v = t[1], t[2]
        out += bytes([KINDS.index(k)])
        if k in ("int", "dur"):
            out += sv(v)
        elif k == "float":
            out += struct.pack(">d", float("nan") if v != v else v)
        elif k == "str":
            out += es(v)
        elif k == "bool":
            out += bytes([v])
        return out
    for code, x in zip(SCHEMA[tag], t[1:]):
        if code == "i":
            out += sv(x)
        elif code == "s":
            out += es(x)
        elif code == "t":
            out += enc(x)
        elif code == "T":
            out += uv(len(x)) + b"".join(enc(y) for y in x)
        elif code == "S":
            out += uv(len(x)) + b"".join(es(y) for y in x)
        elif code == "F":
            out += uv(len(x)) + b"".join(es(l) + enc(v) for l, v in x)
        elif code == "A":
            out += uv(len(x)) + b"".join(enc(p) + enc(b) for p, b in x)
    return out


def h(data):
    return hashlib.sha256(b"trama-core-slice-0\0" + data).hexdigest()[:12]


def enc_type(d):
    """("typedecl", kind, name, payload): the qualified name is part of a type's hash (TRAMA-02 section 1)."""
    _, kind, name, payload = d
    out = es(kind) + es(name)
    if kind == "distinct":
        return out + es(payload)
    out += uv(len(payload))
    for vname, fields in payload:
        out += es(vname) + uv(len(fields)) + b"".join(es(l) + es(ty) for l, ty in fields)
    return out


# ---------------------------------------------------------------- effect rows
def nbind(p):
    if p[0] in ("pbind",):
        return 1
    if p[0] == "pas":
        return 1 + nbind(p[1])
    if p[0] == "ptuple":
        return sum(nbind(q) for q in p[1])
    if p[0] == "pctor":
        return sum(nbind(q) for _, q in p[2])
    return 0


def discharge(lat):
    return {l for l in (lat or ()) if not (isinstance(l, tuple) and l[0] == "q")}


def eff(t, env, S, conservative=True):
    """(row, latent row if the value is a function else None).
    Labels: strings; ("p", k) = parameter k of the definition being inferred; ("q", k) = parameter k
    of a callee, as its signature states it. S maps a name to its latent row; S["#fail"] maps a
    constructor to its failure type; S["#ctors"] maps a failure type to its constructors."""
    E = lambda x, e=None: eff(x, env if e is None else e, S, conservative)
    tag = t[0]
    if tag in ("lit", "break", "continue"):
        return set(), None
    if tag == "var":
        return set(), env[len(env) - 1 - t[1]]
    if tag in ("ref", "tool"):
        return set(), S.get(t[1], frozenset())
    if tag == "call":
        row, fl = E(t[1])
        row, lats = set(row), []
        for a in t[2]:
            ar, al = E(a)
            row |= ar
            lats.append(al)
        known = t[1][0] in ("ref", "tool")
        for lab in fl or ():
            if isinstance(lab, tuple) and lab[0] == "q" and known:
                al = lats[lab[1]] if lab[1] < len(lats) else None
                row |= discharge(al) if conservative else set(al or ())
            else:
                row.add(lab)
        if not known and conservative:       # a function value may call any function it is handed
            for al in lats:
                row |= discharge(al)
        return row, None
    if tag == "lam":
        r, _ = E(t[2], env + [None] * t[1])
        return set(), frozenset(r)
    if tag == "let":
        vr, vl = E(t[1])
        br, bl = E(t[2], env + [vl])
        return vr | br, bl
    if tag == "set":
        vr, vl = E(t[2])
        if vl:
            pos = len(env) - 1 - t[1]
            env[pos] = frozenset(env[pos] or ()) | vl
        return vr, None
    if tag == "seq":
        ar, _ = E(t[1])
        br, bl = E(t[2])
        return ar | br, bl
    if tag == "if":
        cr, _ = E(t[1])
        ar, al = E(t[2])
        br, bl = E(t[3])
        return cr | ar | br, (frozenset(al or ()) | frozenset(bl or ())) if (al or bl) else None
    if tag in ("match", "catch"):
        row, _ = E(t[1])
        row = set(row)
        if tag == "catch":
            fails = {l for l in row if isinstance(l, str) and l.startswith("fail ")}
            pats = [p for p, _ in t[2]]
            if any(p[0] in ("pwild", "pbind") for p in pats):
                row -= fails
            else:
                seen = {p[1] if p[0] == "pctor" else p[1][1] for p in pats if p[0] in ("pctor", "pas")}
                row -= {f for f in fails if set(S["#ctors"].get(f[5:], ["?"])) <= seen}
        for p, b in t[2]:
            row |= E(b, env + [None] * nbind(p))[0]
        return row, None
    if tag == "for":
        ir, _ = E(t[1])
        return ir | E(t[3], env + [None] * nbind(t[2]))[0], None
    if tag == "fail":
        r, _ = E(t[1])
        ty = S["#fail"].get(t[1][1], "?") if t[1][0] == "ctor" else "?"
        return r | {"fail " + ty}, None
    if tag == "ret":
        return E(t[1])[0], None
    if tag == "ctor":
        return set().union(*[E(v)[0] for _, v in t[2]]) if t[2] else set(), None
    if tag in ("field", "index"):
        return E(t[1])[0], None
    return set().union(*[E(x)[0] for x in t[1]]) if t[1] else set(), None      # tuple list interp


def show_row(row):
    return "{" + ", ".join(sorted(str(l) if isinstance(l, str) else f"<{l[0]}{l[1]}>" for l in row)) + "}"


# ---------------------------------------------------------------- a program: items -> hashes and rows
PRELUDE = {"now": frozenset({"clock"}), "parse_nat": frozenset({"fail ParseError"}),
           **{n: frozenset({("q", 1)}) for n in ("map", "filter", "sort_by", "sort_desc", "group_by", "sum_by")}}


def compile_items(items, surface, world=None, methods=True, conservative=True):
    """world: tool declarations as {name: [labels]}. Returns hashes, rows, diagnostics."""
    world = world or {}
    cx = Cx(surface, tools=world, methods=methods)
    S = dict(PRELUDE)
    S.update({k: frozenset(v) for k, v in world.items()})
    S["#fail"] = {c: "ToolError" for c in ("Timeout", "Refused", "NotFound", "InvalidResult", "RateLimited", "Other")}
    S["#ctors"] = {"ToolError": list(S["#fail"])}
    out = {"types": [], "defs": [], "script": None, "rows": {}, "terms": {}}
    script = []
    for it in items:
        if it[0] == "typedecl":
            if it[1] in ("sum", "record"):
                for vname, fields in it[3]:
                    cx.ctors[vname] = (it[2], [l for l, _ in fields])
                    S["#fail"][vname] = it[2]
                S["#ctors"][it[2]] = [v for v, _ in it[3]]
            if it[1] != "alias":
                out["types"].append(h(enc_type(it)))
    for it in items:
        if it[0] == "def":
            _, kind, name, params, _ret, body = it
            cx.dead = set()
            term = ("def", len(params), tuple(ty for _, ty in params), untail(R(body, [p for p, _ in params], cx)))
            out["defs"].append((kind, name, h(enc(term))))
            out["terms"][name] = term
            row, _ = eff(term[3], [frozenset({("p", k)}) for k in range(len(params))], S, conservative)
            S[name] = frozenset(("q", l[1]) if isinstance(l, tuple) and l[0] == "p" else l for l in row)
            out["rows"][name] = show_row(S[name])
        elif it[0] not in ("typedecl", "tooldecl"):
            script.append(it)
    if script:
        cx.dead = set()
        term = RB(script, [], cx)
        out["script"], out["terms"]["<script>"] = h(enc(term)), term
        out["rows"]["<script>"] = show_row(eff(term, [], S, conservative)[0])
    out["types"].sort()
    out["diags"] = cx.diags
    return out
