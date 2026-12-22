"""Tests of the evaluator (T-027): that it accepts what is right and, above all, that it refuses what is not.

Usage:  python3 tools/evaluator/test_evaluator.py     (needs `cargo build --release`)

1. The laws of spec/cases/cases.trama, whose answers were proposed in review without running anything.
2. Small programs whose types do not hold, each with the code expected, and near ones that do.
3. Small programs with the value they give, or the panic or the failure.
4. The answers of run `trama-first` with `0` for `to_int(0)` and `[]` for `take(xs, 0)`: they still type and pass (T-027).
5. The same answers, broken one place at a time: most of the broken ones must be caught.
"""

import json
import random
import re
import resource
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
import judge  # noqa: E402
from check import TypeProblem  # noqa: E402
from evaluate import Failure, Panic, Program  # noqa: E402
from tree import ParseError  # noqa: E402

failed = []


def check(good, what):
    print(("ok    " if good else "FAIL  ") + what)
    if not good:
        failed.append(what)


# Laws of cases.trama that name what the prelude does not have yet.
MISSING = re.compile(r"no name `(floor|ceil|trunc|is_fail)`|^unsupported: a map or a set with floats")
TYPES = [  # (the code expected or None, the program)
    ("T3001", 'fn f(n: Nat) -> Int = n'),
    (None, 'fn f(n: Nat) -> Int = to_int(n)'),
    ("T3001", 'fn f(x: Int, xs: [Int]) -> Int = x + len(xs)'),
    (None, 'fn f(x: Int) -> Int {\n  var total = 0\n  total += x\n  total\n}'),
    (None, 'fn f(x: Int) -> [Int] {\n  var out = []\n  out = push(out, x)\n  out\n}'),
    ("T3011", 'fn f() -> Nat {\n  let out = []\n  len(out)\n}'),
    ("T3011", 'fn f(n: Nat) -> Nat {\n  var out = []\n  for x in out { if x.a == n { return n } }\n  n\n}'),
    ("T3015", 'fn f(a: Int, b: Int) -> Int = a / b'), ("T3015", 'fn f(a: Int) -> Int = a % 2'),
    (None, 'fn f(a: Nat) -> Nat = a % 2'), ("T3001", 'fn f(a: Str, b: Str) -> Str = a + b'),
    ("T3013", 'fn f(o: Option[Int]) -> Int = match o { Some(x) => x }'),
    ("T3013", 'fn f(a: Int) -> Int = match a { 1 => 2 }'),
    (None, 'fn f(p: (Bool, Option[Int])) -> Int = match p {\n  (true, Some(x)) => x\n  (true, None) => 1\n  (false, _) => 2\n}'),
    ("T3013", 'fn f(p: (Bool, Option[Int])) -> Int = match p {\n  (true, Some(x)) => x\n  (_, None) => 1\n}'),
    ("T3012", 'fn f(o: Option[Int]) -> Int {\n  let Some(x) = o\n  x\n}'),
    ("T2002", 'fn f(xs: [Int]) -> Int = fold(xs, 0)'), ("T2004", 'fn f(x: Int) -> Int {\n  let x = 2\n  x\n}'),
    ("T2004", 'fn f(x: Int) -> Int {\n  let y = x\n  y = 2\n  y\n}'), ("T2011", 'fn f(x: Int) -> Int {\n  y = 2\n  x\n}'),
    ("T2007", 'fn f(xs: [Int]) -> [Int] {\n  push(xs, 2)\n  xs\n}'), ("T2009", 'fn f(s: Str) -> [Str] {\n  let lines = lines(s)\n  lines\n}'),
    ("T2008", 'fn f(xs: [Int]) -> [()] {\n  var n = 0\n  map(xs, x => { n += x })\n}'),
    ("T3001", 'fn f(x: Int) -> Int {\n  if x > 0 { return "a" }\n  x\n}'), ("T3001", 'fn f(x: Int) -> Int {\n  while x > 0 { break }\n}'),
    ("T3001", 'fn f(x: Int) -> Int = if x > 0 { 1 } else { "a" }'), ("T3001", 'fn f(s: Str) -> Bool = contains(s, "a")'),
    ("T3001", 'type P(x: Int)\nfn f(p: P) -> Int = p.y'), ("T3001", 'type P(x: Int, y: Int)\nfn f() -> P = P(x: 1)'),
    (None, 'type P(x: Int)\nfn f(ps: [P]) -> [P] = ps |> filter(.x > 1) |> sort_desc(.x)'),
    (None, 'fn f(xs: [Str]) -> [(Str, Nat)] = xs |> group_by(x => lower(x)) |> map((k, v) => (k, len(v)))'),
]
VALUES = [  # (the program, whose f() is called; its value, or the exception)
    ('fn f() -> Nat = 3 - 4', Panic), ('fn f() -> Int = 3 - 4', -1), ('fn f() -> Int = [1, 2][2]', Panic),
    ('fn f() -> Int = 9223372036854775807 + 1', Panic), ('fn f() -> Int = div(1, 0)', Panic),
    ('type F = | Failed\nfn f() -> Int { fail Failed }', Failure),
    ('type F = | Failed\nfn g() -> Int { fail Failed }\nfn f() -> Int = g() catch { Failed => 7 }', 7),
    ('fn f() -> Int = parse_int("x") catch { _ => 3 }', 3), ('fn f() -> Nat = parse_nat("+5")', Failure),
    ('fn f() -> [Int] {\n  var a = [1, 2]\n  let b = a\n  a[0] = 9\n  concat(a, b)\n}', (9, 2, 1, 2)),
    ('fn f() -> Int {\n  var n = 0\n  for x in [1, 2, 3, 4] {\n    if x == 2 { continue }\n    if x == 4 { break }\n    n += x\n  }\n  n\n}', 4),
    ('fn f() -> Int {\n  var n = 1\n  let g = () => n\n  n = 5\n  g()\n}', 1),
    ('fn f() -> Map[Str, Int] {\n  var m = ["a": 1]\n  m["a"] += 4\n  put(m, "b", 2)\n}', {"a": 5, "b": 2}),
    ('fn f() -> Str {\n  let n = 3\n  "{n} \\{{true}\\}"\n}', "3 {true}"),
    ('type T = Leaf | Node(T, Int, T)\nfn g(t: T) -> Int = match t {\n  Leaf => 0\n  Node(l, v, r) => g(l) + v + g(r)\n}\nfn f() -> Int = g(Node(Node(Leaf, 1, Leaf), 2, Leaf))', 3),
    ('type P(x: Int, y: Int)\nfn f() -> Int {\n  let p = P(x: 1, y: 2) with (y: 5)\n  p.y - p.x\n}', 4),
    ('fn f() -> Bool = false && [1][5] == 1', False), ('fn f() -> Int = [1, 2, 3] |> map(x => x * 2) |> sum', 12),
]
BREAKS = [("<=", "<"), (">=", ">"), (" < ", " <= "), (" > ", " >= "), ("==", "!="), ("!=", "=="), (" + ", " - "), (" - ", " + "),
          (" * ", " + "), ("&&", "||"), ("||", "&&"), ("true", "false"), ("false", "true"), ("continue", "break"), ("+= ", "-= ")]


def broken(source, rng, n):
    """Copies of a program with one operator, word or number changed, in its functions and not in its laws."""
    places = []
    for m in re.finditer(r"(?m)^(?!law |//).*$", source):
        for old, new in BREAKS:
            places += [(m.start() + k.start(), old, new) for k in re.finditer(re.escape(old), m[0])]
        places += [(m.start() + k.start(), k[0], str(int(k[0]) + 1)) for k in re.finditer(r"(?<![\w.])\d+(?![\w.])", m[0])]
    return [source[:i] + new + source[i + len(old):] for i, old, new in rng.sample(places, min(n, len(places)))]


def main():
    cases = Program((ROOT / "spec" / "cases" / "cases.trama").read_text(encoding="utf-8"))
    wrong = {n: p for n, p in cases.law_problems.items() if not MISSING.search(p)}
    closed = {n: law for n, law in cases.laws.items() if not cases.checker.laws[n].aux[0]}
    for name, law in closed.items():
        try:
            if law() is not True:
                wrong[name] = "does not hold"
        except (Panic, Failure) as error:
            wrong[name] = repr(error)
    check(not wrong, f"spec/cases: {len(closed)} laws run; {len(cases.law_problems)} name functions the prelude lacks, or maps with floats as keys {wrong or ''}")

    for code, source in TYPES:
        try:
            Program(source)
            got = None
        except TypeProblem as problem:
            got = problem.code
        except ParseError as problem:
            got = f"does not parse: {problem}"
        check(got == code, f"types: {code or 'holds'} for {source!r}" + ("" if got == code else f", got {got}"))
    for source, want in VALUES:
        try:
            got = Program(source).functions["f"]()
        except (Panic, Failure) as error:
            got = type(error)
        except (TypeProblem, ParseError) as error:
            got = str(error)
        check(got == want, f"values: {want!r} for {source!r}" + ("" if got == want else f", got {got!r}"))

    plain = []
    for name, code in judge.answers(ROOT / "docs" / "eval" / "runs" / "trama-first").items():
        text = re.sub(r"(?m)^(\s*var \w+ = )take\(.*, 0\)$", r"\1[]", re.sub(r"to_int\((\d+)\)", r"\1", code))
        if text != code:
            plain.append((name, text, str(ROOT / "docs" / "eval" / "tasks" / "fixed" / f"{name.split('/')[0]}.json")))
    said = judge.side_by_side(quick, plain, 60)
    check(len(said) == 5 and all(v == "solved" for _, v in said), f"plain literals and empty lists: {said}")

    rng, jobs = random.Random(27), []
    for name, code in judge.answers(ROOT / "docs" / "eval" / "runs" / "trama-first").items():
        path = str(ROOT / "docs" / "eval" / "tasks" / "fixed" / f"{name.split('/')[0]}.json")
        jobs += [(f"{name} #{i}", text, path) for i, text in enumerate(broken(code, rng, 12))]
    verdicts = {}
    for name, r in judge.side_by_side(quick, jobs, 100):
        verdicts.setdefault(r, []).append(name)
    caught = sum(len(v) for k, v in verdicts.items() if k in ("wrong", "ill typed"))
    print("      broken programs: " + "; ".join(f"{len(v)} {k}" for k, v in sorted(verdicts.items())))
    check(len(jobs) > 200 and caught >= 0.8 * len(jobs), f"of {len(jobs)} programs broken in one place, {caught} are caught (at least 80%)")
    if "--survivors" in sys.argv:
        print("\n".join(verdicts.get("solved", [])))
    print(f"\n{len(failed)} failed" if failed else "\nall passed")
    return 1 if failed else 0


def quick(job):
    """The verdict of a program, stopping at its first case that is not right; one that does not end is wrong."""
    import drive
    name, source, path = job
    resource.setrlimit(resource.RLIMIT_AS, (2 << 30, 2 << 30))   # a loop that never ends may also fill the memory
    task = drive.with_added(json.loads(Path(path).read_text(encoding="utf-8")), path)
    sys.setrecursionlimit(20000)
    try:
        program = Program(source)
        for _, case in drive.cases_of(task):
            if judge.one_case(program, task, case, seconds=(2, 0))["verdict"] != "ok":
                return name, "wrong"
    except TypeProblem:
        return name, "ill typed"
    except ParseError:
        return name, "does not parse"
    return name, "solved"


if __name__ == "__main__":
    sys.exit(main())
