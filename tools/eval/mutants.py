"""Mutants of the reference solutions: wrong programs that the vectors count as solved (T-016, part B).

Used by `python3 tools/eval/check_tasks.py . --mutants`, run by hand and not in CI.

For each task, every single-point change of its Python reference solution is made on the syntax tree
(round 5 of research/claude, `r5_mutants.py`, is the starting point):

  a comparison    `<` and `<=`, `>` and `>=`, `==` and `!=`, `in` and `not in`, `is` and `is not`
  a constant      an integer plus or minus one; `True` and `False`
  an operator     `+` and `-`; `and` and `or`

Each mutant runs on the task's cases with the comparison of tools/eval/drive.py, in one process with
a short time limit per case. A mutant that passes every case is a survivor, and drive.py itself is
then run on it: only what drive.py calls `solved` is reported. Each survivor is then compared with the
reference on inputs near the task's own (one value changed at a time: a number moved, a character or
an element dropped or repeated, a field changed). An input on which the reference itself crashes is
not used. A survivor that differs on some input is a wrong program that the vectors accept; one that
agrees on all of them is most likely the same program written differently.

A survivor that a vector of docs/eval/tasks/added refuses is listed apart, with that vector: the
source's cases still accept it, and the added vector is what closes the gap.

The output is the list of survivors, each with an input it gets wrong. There is no score: annex F §3
and ADR-0010 decision 7 refuse a mutation score.
"""

import ast
import copy
import json
import os
import signal
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from drive import cases_of, python_program, source_cases, with_added  # noqa: E402
from render import py_value  # noqa: E402
from tasklib import INT_MAX, INT_MIN, parse_type, records_of  # noqa: E402

SWAP = {ast.Lt: ast.LtE, ast.LtE: ast.Lt, ast.Gt: ast.GtE, ast.GtE: ast.Gt, ast.Eq: ast.NotEq, ast.NotEq: ast.Eq,
        ast.In: ast.NotIn, ast.NotIn: ast.In, ast.Is: ast.IsNot, ast.IsNot: ast.Is}
SCREEN_SECONDS = 2


def _sites(tree):
    """Every place a single-point change can be made, in a fixed order."""
    found = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Compare):
            found += [("cmp", node, i) for i, op in enumerate(node.ops) if type(op) in SWAP]
        elif isinstance(node, ast.Constant) and type(node.value) is int:
            found += [("int", node, 1), ("int", node, -1)]
        elif isinstance(node, ast.Constant) and type(node.value) is bool:
            found.append(("bool", node, 0))
        elif isinstance(node, ast.BinOp) and isinstance(node.op, (ast.Add, ast.Sub)):
            found.append(("addsub", node, 0))
        elif isinstance(node, ast.BoolOp):
            found.append(("andor", node, 0))
    return found


def mutants(source):
    """Each single-point mutant: (line, what it was, what it became, the mutated source)."""
    tree = ast.parse(source)
    count = len(_sites(tree))
    seen = {ast.unparse(tree)}
    for index in range(count):
        copied = copy.deepcopy(tree)
        kind, node, arg = _sites(copied)[index]
        before = ast.unparse(node)
        if kind == "cmp":
            node.ops[arg] = SWAP[type(node.ops[arg])]()
        elif kind == "int":
            node.value += arg
        elif kind == "bool":
            node.value = not node.value
        elif kind == "addsub":
            node.op = ast.Sub() if isinstance(node.op, ast.Add) else ast.Add()
        else:
            node.op = ast.Or() if isinstance(node.op, ast.And) else ast.And()
        text = ast.unparse(copied)
        if text in seen:
            continue
        seen.add(text)
        yield node.lineno, before, ast.unparse(node), text


# The runner: a child process that loads one solution and answers one question.

RUNNER = r'''
import json, signal, sys
sys.path.insert(0, ".")

class Timeout(BaseException):
    pass

def alarm(*_):
    raise Timeout()

signal.signal(signal.SIGALRM, alarm)
mode, seconds = sys.argv[1], int(sys.argv[2])
try:
    import solution as S
except BaseException:
    print(json.dumps("does not load"))
    sys.exit(0)
failure = getattr(S, "Failure", None)

def normal(value):
    import dataclasses
    if dataclasses.is_dataclass(value) and not isinstance(value, type):
        return {f.name: normal(getattr(value, f.name)) for f in dataclasses.fields(value)}
    if isinstance(value, (list, tuple)):
        return [normal(v) for v in value]
    if isinstance(value, dict):
        return {k: normal(v) for k, v in sorted(value.items())}
    if isinstance(value, float):
        return float(f"{value:.9g}")
    return value

if mode == "cases":
    import driver as D
    verdicts = []
    for n, expected in enumerate(D.EXPECTED):
        signal.alarm(seconds)
        try:
            actual = D.call(n, S)
            signal.alarm(0)
            if expected is D.FAIL:
                verdicts.append("wrong")
            else:
                same = D.same_any_order if D.ANY_ORDER else D.same
                verdicts.append("ok" if same(actual, expected, D.RESULT) else "wrong")
        except BaseException as error:
            signal.alarm(0)
            if failure is not None and isinstance(error, failure):
                verdicts.append("ok" if expected is D.FAIL else "failed")
            else:
                verdicts.append("crashed")
    print(json.dumps(verdicts))
else:
    calls = json.loads(open("calls.json").read())
    any_order = mode == "outputs-any-order"
    out = []
    for text in calls:
        signal.alarm(seconds)
        try:
            value = normal(eval(text, {"S": S}))
            signal.alarm(0)
            if any_order and isinstance(value, list):
                value = sorted(value, key=lambda v: json.dumps(v, sort_keys=True))
            out.append({"value": value})
        except BaseException as error:
            signal.alarm(0)
            if failure is not None and isinstance(error, failure):
                out.append({"fails": True})
            elif isinstance(error, Timeout):
                out.append({"timeout": True})
            else:
                out.append({"crash": type(error).__name__})
    print(json.dumps(out))
'''


def _run(workdir, source, mode, seconds, timeout):
    # Without -B, a mutant of the same size written in the same second would be run from the bytecode
    # cached for the one before it.
    (workdir / "solution.py").write_text(source, encoding="utf-8")
    try:
        run = subprocess.run([sys.executable, "-I", "-B", "runner.py", mode, str(seconds)], cwd=workdir,
                             capture_output=True, text=True, timeout=timeout)
        return json.loads(run.stdout.strip().splitlines()[-1])
    except (subprocess.TimeoutExpired, IndexError, json.JSONDecodeError):
        return None


# Inputs near the task's own.

def _near(value, tree, records, depth=0):
    """Values of the same type, each one small change away from `value`."""
    kind = tree[0]
    out = []
    if kind == "int":
        out = [value - 1, value + 1, 0, -value, value * 2, 1, -1]
        out = [v for v in out if INT_MIN <= v <= INT_MAX]
    elif kind == "float":
        out = [value - 1, value + 1, 0.0, -value, value / 2]
    elif kind == "bool":
        out = [not value]
    elif kind == "str":
        out = ["", value[1:], value[:-1], value[:len(value) // 2] + value[len(value) // 2 + 1:], value + value[-1:],
               value[:1] + value, value.upper(), value.lower(), value.swapcase(), " " + value, value + " ", value[::-1]]
    elif kind == "list":
        out = [[], value[1:], value[:-1], value[:1] + value, value + value[-1:], value[::-1]]
        if len(value) <= 12 and depth == 0:
            for i in range(len(value)):
                out.append(value[:i] + value[i + 1:])
                for changed in _near(value[i], tree[1], records, depth + 1):
                    out.append(value[:i] + [changed] + value[i + 1:])
    elif kind == "map":
        keys = sorted(value)
        out = [{}] + [{k: v for k, v in value.items() if k != key} for key in keys]
        if depth == 0:
            for key in keys:
                for changed in _near(value[key], tree[2], records, depth + 1):
                    out.append(dict(value, **{key: changed}))
    elif kind == "option":
        out = [None] if value is not None else []
        if value is not None:
            out += _near(value, tree[1], records, depth)
    elif kind == "tuple":
        for i, part in enumerate(tree[1]):
            for changed in _near(value[i], part, records, depth):
                out.append(value[:i] + [changed] + value[i + 1:])
    elif kind == "record":
        for name, part in records[tree[1]]:
            for changed in _near(value[name], part, records, depth):
                out.append(dict(value, **{name: changed}))
    return out


def nearby_inputs(task, limit=4000):
    """The task's own inputs, and every input one change away from one of them, without repeats."""
    function = task["function"]
    records = records_of(function)
    params = [(p["name"], parse_type(p["type"])) for p in function["params"]]
    seen, out = set(), []

    def add(case_input):
        key = json.dumps(case_input, sort_keys=True)
        if key not in seen and len(out) < limit:
            seen.add(key)
            out.append(case_input)

    own = [c["input"] for _, c in cases_of(task)]
    for case_input in own:
        add(case_input)
    for case_input in own:
        for name, tree in params:
            for changed in _near(case_input[name], tree, records):
                add(dict(case_input, **{name: changed}))
    return out


def call_text(task, case_input):
    function = task["function"]
    records = records_of(function)
    args = ", ".join(py_value(case_input[p["name"]], parse_type(p["type"]), records, "S.") for p in function["params"])
    return f"S.{function['name']}({args})"


def examine(root, task_path, task, drive):
    """Mutants of one task's Python reference: counts, and each survivor with an input it gets wrong."""
    source = (task_path.parents[1] / "solutions" / f"{task_path.stem}.py").read_text(encoding="utf-8")
    task = with_added(task, task_path)
    own = len(source_cases(task))
    result = {"mutants": 0, "fail_a_case": 0, "survive": 0, "differ": [], "agree": [], "caught": []}
    with tempfile.TemporaryDirectory(prefix="trama-mutants-") as scratch:
        workdir = Path(scratch)
        (workdir / "runner.py").write_text(RUNNER, encoding="utf-8")
        (workdir / "driver.py").write_text(python_program(task), encoding="utf-8")
        cases = len(cases_of(task))
        inputs = nearby_inputs(task)
        (workdir / "calls.json").write_text(json.dumps([call_text(task, i) for i in inputs]), encoding="utf-8")
        mode = "outputs-any-order" if task["compare"].get("any_order") else "outputs"
        reference = _run(workdir, source, mode, SCREEN_SECONDS, 600)
        usable = [i for i, r in enumerate(reference or []) if "crash" not in r and "timeout" not in r]
        # The quick screen is trusted only if the reference passes it; otherwise drive.py judges every mutant.
        screen = _run(workdir, source, "cases", SCREEN_SECONDS, SCREEN_SECONDS * cases + 30)
        screened = isinstance(screen, list) and all(v == "ok" for v in screen)
        result["screened"] = screened
        for line, before, after, text in mutants(source):
            result["mutants"] += 1
            verdicts = _run(workdir, text, "cases", SCREEN_SECONDS, SCREEN_SECONDS * cases + 30)
            if screened and (not isinstance(verdicts, list) or any(v != "ok" for v in verdicts[:own])):
                result["fail_a_case"] += 1
                continue
            mutant_file = workdir / "mutant.py"
            mutant_file.write_text(text, encoding="utf-8")
            if drive(root, task_path, "python", mutant_file) != "solved":
                result["fail_a_case"] += 1
                continue
            result["survive"] += 1
            refused = [i - own + 1 for i, v in enumerate(verdicts or []) if i >= own and v != "ok"]
            if refused:
                result["caught"].append({"line": line, "before": before, "after": after, "by": refused})
                continue
            outputs = _run(workdir, text, mode, SCREEN_SECONDS, 600) or []
            wrong = [i for i in usable if i < len(outputs) and outputs[i] != reference[i]]
            entry = {"line": line, "before": before, "after": after}
            if wrong:
                first = wrong[0]
                entry.update(input=inputs[first], reference=reference[first], mutant=outputs[first],
                             wrong=len(wrong), tried=len(usable))
                result["differ"].append(entry)
            else:
                entry["tried"] = len(usable)
                result["agree"].append(entry)
    return result


def show(outcome):
    """One line for an output of the runner."""
    if "value" in outcome:
        return json.dumps(outcome["value"], ensure_ascii=False)
    if outcome.get("fails"):
        return "the declared failure"
    if outcome.get("timeout"):
        return "no answer within the time limit"
    return f"a crash ({outcome.get('crash')})"
