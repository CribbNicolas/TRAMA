"""run.py - pairs of programs in both surfaces must give one core hash; then rows, probes, census."""
import ast
import collections
import pathlib
import sys
import sysconfig

from core import compile_items, enc, h, R, Cx, untail
from trama_front import parse_trama
from py_front import parse_python, Py

HERE = pathlib.Path(__file__).parent
PROG = HERE / "programs"
WORLD = {it[1]: it[4] for it in parse_trama((PROG / "world.trama").read_text())}


def first_diff(a, b, path="t"):
    if a == b:
        return None
    if isinstance(a, tuple) and isinstance(b, tuple) and len(a) == len(b):
        for k, (x, y) in enumerate(zip(a, b)):
            d = first_diff(x, y, f"{path}[{k}]")
            if d:
                return d
    return f"{path}: {str(a)[:110]}  !=  {str(b)[:110]}"


def build(path, **kw):
    src = path.read_text()
    if path.suffix == ".py":
        items, diags = parse_python(src)
        out = compile_items(items, "A", WORLD, **kw)
        out["diags"] = diags + out["diags"]
    else:
        out = compile_items(parse_trama(src), "B", WORLD, **kw)
    return out


def key(o):
    return (o["types"], [x[2] for x in o["defs"]], o["script"])


def pairs():
    print("== 1. one program, two surfaces, one hash")
    ok = 0
    names = sorted({p.stem for p in PROG.glob("[0-9][0-9]_*.trama")})
    for stem in names:
        a, b = build(PROG / f"{stem}.py"), build(PROG / f"{stem}.trama")
        same = key(a) == key(b)
        ok += same
        hashes = " ".join([f"type@{x}" for x in b["types"]] + [f"{n}@{x}" for _, n, x in b["defs"]]
                          + ([f"script@{b['script']}"] if b["script"] else []))
        print(f"{'SAME' if same else 'DIFF'} {stem:16} {hashes}")
        print(f"      rows A {a['rows']}")
        if a["rows"] != b["rows"]:
            print(f"      rows B {b['rows']}")
        for d in a["diags"] + b["diags"]:
            print("      diag", d)
        if not same:
            print("      types", a["types"], b["types"])
            for n in b["terms"]:
                d = first_diff(a["terms"].get(n), b["terms"][n])
                if d:
                    print(f"      {n}: {d}")
    print(f"{ok} of {len(names)} pairs hash the same")
    for extra, base in (("03b_shop_temps.py", "03_shop.trama"), ("09b_sign_guards.trama", "09_sign.trama")):
        x, y = build(PROG / extra), build(PROG / base)
        hx = dict((n, v) for _, n, v in x["defs"])
        hy = dict((n, v) for _, n, v in y["defs"])
        print(f"variant {extra} vs {base}: " + ", ".join(f"{n} {'SAME' if hx[n] == hy.get(n) else 'DIFF'}" for n in hx))


PROBES = {
    "D1 Python temporaries instead of a pipeline (03_shop.py vs 03_shop.trama, shown above)": None,
    "D2 `is None` guard against `match`": (
        "def port(config: dict[str, str]) -> Nat:\n    text = get(config, 'port')\n    if text is None:\n        return 8080\n    return 1\n",
        "fn port(config: Map[Str, Str]) -> Nat =\n  match get(config, \"port\") {\n    None => 8080\n    Some(text) => 1\n  }\n"),
    "D3 `except V as e: e.line` against a pattern that takes the field": (
        "def f(t: str) -> Nat:\n    try:\n        return g(t)\n    except MissingEquals as e:\n        return e.line\n",
        "fn f(t: Str) -> Nat = g(t) catch { MissingEquals(line: l) => l }\n"),
    "D4 `x[0]` on a list (the slice guesses a tuple index)": (
        "def f(xs: list[int]) -> int:\n    return xs[0]\n",
        "fn f(xs: [Int]) -> Int = xs[0]\n"),
    "D5 `a // b` against `a / b` on integers": (
        "def f(a: int, b: int) -> int:\n    return a // b\n",
        "fn f(a: Int, b: Int) -> Int = a / b\n"),
    "D6 three-way `or`": (
        "def f(a: bool, b: bool, c: bool) -> bool:\n    return a or b or c\n",
        "fn f(a: Bool, b: Bool, c: Bool) -> Bool = a || b || c\n"),
    "D7 a `match` as an argument (Python has to hoist it into a statement)": (
        "def f(x: Status) -> Nat:\n    match x:\n        case Paid():\n            k = 1\n        case _:\n            k = 2\n    return g(h(), k)\n",
        "fn f(x: Status) -> Nat = g(h(), match x {\n  Paid => 1\n  _ => 2\n})\n"),
}
TYPES_B = "type Status = Pending | Paid | Refunded(reason: Str)\ntype ConfigError = MissingEquals(line: Nat) | EmptyKey(line: Nat)\n"
TYPES_A = ("class Pending: pass\nclass Paid: pass\nclass Refunded:\n    reason: str\ntype Status = Pending | Paid | Refunded\n"
           "class MissingEquals:\n    line: Nat\nclass EmptyKey:\n    line: Nat\ntype ConfigError = MissingEquals | EmptyKey\n")


def probes():
    print("\n== 2. the same program in each surface's habitual spelling")
    for name, pair in PROBES.items():
        if not pair:
            continue
        items, diags = parse_python(TYPES_A + pair[0])
        a = compile_items(items, "A", WORLD)
        b = compile_items(parse_trama(TYPES_B + pair[1]), "B", WORLD)
        same = [x[2] for x in a["defs"]] == [x[2] for x in b["defs"]]
        print(f"{'SAME' if same else 'DIFF'} {name}")
        for d in diags + a["diags"]:
            print("      diag", d)


EFFECTS = """
fn k(f: (Str) -> ()) = f("x")
fn apply2(g: ((Str) -> ()) -> (), h: (Str) -> ()) = g(h)
apply2(k, t => slack.post("#c", t))
"""


def effects():
    print("\n== 3. effect rows: a function that receives a function that receives a function")
    for mode in (False, True):
        o = compile_items(parse_trama(EFFECTS), "B", WORLD, conservative=mode)
        print(f"{'proposed rule' if mode else 'TRAMA-02 4.1 as written'}: {o['rows']}")


def census(label, files, methods):
    codes, total, clean, crashed, nmeth = collections.Counter(), 0, 0, 0, [0]
    for path in files:
        try:
            tree = ast.parse(pathlib.Path(path).read_text(encoding="utf-8"))
        except (SyntaxError, UnicodeDecodeError):
            continue
        funcs = [(f, False) for f in tree.body if isinstance(f, ast.FunctionDef)]
        nmeth[0] += sum(isinstance(f, ast.FunctionDef) for c in tree.body if isinstance(c, ast.ClassDef) for f in c.body)
        for f, is_method in funcs:
            total += 1
            p = Py()
            try:
                d = p.funcdef(f)
                cx = Cx("A", tools=WORLD, methods=methods)
                untail(R(d[5], [n for n, _ in d[3]], cx))
                found = {c for c, _, _ in p.diags + cx.diags}
            except Exception:
                crashed += 1
                continue
            found -= {"TODO", "A043", "S001", "S004", "T3000", "A044"}     # not rejections by design
            if is_method:
                found.add("A002")
            codes.update(found)
            clean += not found
    print(f"{label}: {total} module-level functions, {clean} with no rejected form "
          f"({100 * clean // max(total, 1)}%); {nmeth[0]} methods excluded (all rejected: A002)")
    print("   functions hit, by code: " + ", ".join(f"{c} {n}" for c, n in codes.most_common(12)))


def run_census():
    print("\n== 4. how often ordinary Python hits the reject list (per function; annotations not required)")
    snap = HERE.parent / "snapshot"
    samples = sorted((snap / "docs/research/data/tokens/samples").glob("*/python.py"))
    tools = sorted((snap / "tools").glob("*.py"))
    std = pathlib.Path(sysconfig.get_paths()["stdlib"])
    mods = ["textwrap", "statistics", "fnmatch", "shlex", "bisect", "heapq", "colorsys", "difflib", "string",
            "json/decoder", "json/encoder", "csv", "graphlib", "ipaddress", "fractions", "posixpath", "glob"]
    stdlib = [std / f"{m}.py" for m in mods]
    for methods in (False, True):
        print(f"-- method table {'on' if methods else 'off'}")
        census("project's token samples (python.py)", samples, methods)
        census("project's own tools/*.py", tools, methods)
        census(f"standard library, {len(mods)} modules", stdlib, methods)
    for path in samples:
        items, diags = parse_python(path.read_text())
        o = compile_items(items, "A", WORLD)
        codes = sorted({c for c, _, _ in diags + o["diags"] if c not in ("TODO", "S004")})
        print(f"   whole file {path.parent.name}/python.py: {codes or 'accepted'}")


if __name__ == "__main__":
    pairs()
    probes()
    effects()
    run_census()
