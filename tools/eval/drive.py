"""Run a candidate solution of a task on every case, and say which cases it gets right (T-008, T-009).

Usage:  python3 tools/eval/drive.py TASK_FILE python|rust SOLUTION_FILE [--verbose]

It writes a program, the reporter, that calls the task's function on one case and prints what came
back as one line of JSON: the value, tagged where JSON cannot tell types apart; the declared failure;
or a value of another type than the declared one. The reporter holds no expected value. The value is
compared with the expected one here, outside the program, so that a candidate can neither read the
expected values nor print its own verdict. The reporter runs once per case, in a temporary directory,
under the time limit of docs/eval/protocol.json. It prints one line per case, then `solved` or
`not solved`, which is judged on the source's cases alone:

  ok       the result is the expected one; or a failure was expected and the declared failure came
  wrong    the result differs; or a failure was expected and a result came
  failed   the declared failure came where a result was expected
  crashed  anything else: another exception, a panic, the time limit, a program that does not build

If docs/eval/tasks/added/<id>.json exists, its vectors run after the source's, labelled `added 1`
and so on, and a line `added: K of N ok` comes before the verdict. They are reported apart and never
change it (T-016, part B): they close gaps that mutants of the reference found, where the task's
statement decides the answer.

It never prints an expected value, because its output is what a model is shown when a run is
repaired (T-009). With --verbose a Rust program that does not build prints the compiler's errors.

A Rust candidate's own `fn main` is renamed before the build, since the reporter brings its own: as a
Python `if __name__ == "__main__":` block does no harm, a Rust `main` must not either.

On a machine without a C linker, TRAMA_RUSTC_EXTRA adds flags after the protocol's, for example
`--target x86_64-unknown-linux-musl -C linker=rust-lld` with that target installed. The protocol's
flags are always given first and are not changed.

It runs code it is given without a sandbox, so it is run only on the reference solutions. Code a
model wrote runs only through tools/eval/box.py, which runs the same reporters inside a container and
judges their output with `judge` below. PY_DRIVER, which compares inside the program, is kept for the
quick screen of tools/eval/mutants.py, which runs only mutants of the reference solutions.
"""

import json
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import shapes  # noqa: E402
from render import py_value, rs_type, rs_value  # noqa: E402
from tasklib import parse_type, records_of  # noqa: E402

PROTOCOL = json.loads((HERE.parents[1] / "docs" / "eval" / "protocol.json").read_text(encoding="utf-8"))
if os.environ.get("TRAMA_MODEL"):   # another model than the protocol's; each run records the one it asked for
    PROTOCOL["model"]["model"] = os.environ["TRAMA_MODEL"]
VERDICTS = ("ok", "wrong", "failed", "crashed")

PY_DRIVER = '''import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

FAIL = object()
TOL = {tol!r}
ANY_ORDER = {any_order!r}
RESULT = {result!r}
RECORDS = {records!r}


def close(a, e):
    if TOL is None:
        return a == e
    return abs(a - e) <= TOL * max(1.0, abs(a), abs(e))


def same(a, e, t):
    kind = t[0]
    if kind == "int":
        return type(a) is int and a == e
    if kind == "float":
        return isinstance(a, (int, float)) and not isinstance(a, bool) and close(a, e)
    if kind == "bool":
        return type(a) is bool and a == e
    if kind == "str":
        return isinstance(a, str) and a == e
    if kind == "list":
        return isinstance(a, list) and len(a) == len(e) and all(same(x, y, t[1]) for x, y in zip(a, e))
    if kind == "map":
        return isinstance(a, dict) and set(a) == set(e) and all(same(a[k], e[k], t[2]) for k in e)
    if kind == "option":
        return a is None if e is None else a is not None and same(a, e, t[1])
    if kind == "tuple":
        return isinstance(a, tuple) and len(a) == len(e) and all(same(x, y, p) for x, y, p in zip(a, e, t[1]))
    return all(hasattr(a, f) and same(getattr(a, f), e[f], p) for f, p in RECORDS[t[1]])


def same_any_order(a, e, t):
    if not isinstance(a, list) or len(a) != len(e):
        return False
    left = list(e)
    for x in a:
        for i, y in enumerate(left):
            if same(x, y, t[1]):
                del left[i]
                break
        else:
            return False
    return True


def call(n, S):
{calls}


EXPECTED = [
{expected}
]


def main():
    n = int(sys.argv[1])
    try:
        import solution as S
    except BaseException:
        print("crashed")
        return 1
    failure = getattr(S, "Failure", None)
    expected = EXPECTED[n]
    try:
        actual = call(n, S)
    except BaseException as error:
        if failure is not None and isinstance(error, failure):
            print("ok" if expected is FAIL else "failed")
            return 0
        print("crashed")
        return 1
    if expected is FAIL:
        print("wrong")
    else:
        print("ok" if (same_any_order if ANY_ORDER else same)(actual, expected, RESULT) else "wrong")
    return 0


if __name__ == "__main__":
    sys.exit(main())
'''


def source_cases(task):
    return [(f"example {i + 1}", c) for i, c in enumerate(task["examples"])] + \
           [(f"vector {i + 1}", c) for i, c in enumerate(task["vectors"])]


def cases_of(task):
    """The source's cases, then any added vectors (attached by `with_added`)."""
    return source_cases(task) + [(f"added {i + 1}", c) for i, c in enumerate(task.get("added", []))]


def with_added(task, task_path):
    """The task, with the vectors of docs/eval/tasks/added/<id>.json attached when that file exists."""
    added = Path(task_path).resolve().parents[1] / "added" / f"{Path(task_path).stem}.json"
    if added.exists():
        task = dict(task, added=json.loads(added.read_text(encoding="utf-8"))["vectors"])
    return task


def python_program(task, cases=None):
    """The driver of a Python candidate: every case of the task, or only `cases` when given."""
    function = task["function"]
    records = records_of(function)
    params = [(p["name"], parse_type(p["type"])) for p in function["params"]]
    calls, expected = [], []
    for n, (_, case) in enumerate(cases_of(task) if cases is None else cases):
        args = ", ".join(py_value(case["input"][name], tree, records, "S.") for name, tree in params)
        calls.append(f"    if n == {n}:\n        return S.{function['name']}({args})")
        expected.append("    FAIL," if "fails" in case else f"    {case['expected']!r},")
    return PY_DRIVER.format(tol=task["compare"].get("float_tolerance"), any_order=bool(task["compare"].get("any_order")),
                            result=parse_type(function["result"]), records=records,
                            calls="\n".join(calls) + "\n    raise IndexError(n)", expected="\n".join(expected))




# The reporters: they call the function and print what came back, and hold no expected value.

PY_REPORTER = '''import json
import os
import sys
import traceback

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

RESULT = {result!r}
RECORDS = {records!r}


class Other(Exception):
    pass


def enc(a, t):
    kind = t[0]
    if kind == "int":
        if type(a) is int:
            return a
    elif kind == "float":
        if isinstance(a, (int, float)) and not isinstance(a, bool):
            return a
    elif kind == "bool":
        if type(a) is bool:
            return a
    elif kind == "str":
        if isinstance(a, str):
            return str(a)
    elif kind == "list":
        if isinstance(a, list):
            return [enc(x, t[1]) for x in a]
    elif kind == "map":
        if isinstance(a, dict) and all(isinstance(k, str) for k in a):
            return {{str(k): enc(v, t[2]) for k, v in a.items()}}
    elif kind == "option":
        return None if a is None else enc(a, t[1])
    elif kind == "tuple":
        if isinstance(a, tuple) and len(a) == len(t[1]):
            return {{"__tuple__": [enc(x, p) for x, p in zip(a, t[1])]}}
    else:
        fields = RECORDS[t[1]]
        if all(hasattr(a, f) for f, _ in fields):
            return {{"__record__": {{f: enc(getattr(a, f), p) for f, p in fields}}}}
    raise Other(repr(a)[:500])


def call(n, S):
{calls}


def main():
    n = int(sys.argv[1])
    try:
        import solution as S
    except BaseException:
        traceback.print_exc()
        return 1
    failure = getattr(S, "Failure", None)
    try:
        actual = call(n, S)
    except BaseException as error:
        if failure is not None and isinstance(error, failure):
            print(json.dumps({{"failure": True}}))
            return 0
        traceback.print_exc()
        return 1
    try:
        out = {{"value": enc(actual, RESULT)}}
    except Other as other:
        out = {{"other": str(other)}}
    print(json.dumps(out))
    return 0


if __name__ == "__main__":
    sys.exit(main())
'''

RS_REPORTER = '''

// The reporter of the coarse tests (tools/eval/drive.py) follows. It prints what came back as JSON.
trait DriveJson {{
    fn drive_json(&self) -> String;
}}
impl DriveJson for i64 {{
    fn drive_json(&self) -> String {{ self.to_string() }}
}}
impl DriveJson for f64 {{
    fn drive_json(&self) -> String {{
        if self.is_nan() {{ "NaN".to_string() }}
        else if self.is_infinite() {{ if *self > 0.0 {{ "Infinity".to_string() }} else {{ "-Infinity".to_string() }} }}
        else {{ format!("{{:?}}", self) }}
    }}
}}
impl DriveJson for bool {{
    fn drive_json(&self) -> String {{ self.to_string() }}
}}
impl DriveJson for String {{
    fn drive_json(&self) -> String {{
        let mut out = String::from("\\"");
        for c in self.chars() {{
            match c {{
                '"' => out.push_str("\\\\\\""),
                '\\\\' => out.push_str("\\\\\\\\"),
                c if (c as u32) < 0x20 => out.push_str(&format!("\\\\u{{:04x}}", c as u32)),
                c => out.push(c),
            }}
        }}
        out.push('"');
        out
    }}
}}
impl<T: DriveJson> DriveJson for Vec<T> {{
    fn drive_json(&self) -> String {{ format!("[{{}}]", self.iter().map(|x| x.drive_json()).collect::<Vec<_>>().join(", ")) }}
}}
impl<T: DriveJson> DriveJson for Option<T> {{
    fn drive_json(&self) -> String {{ match self {{ Some(x) => x.drive_json(), None => "null".to_string() }} }}
}}
impl<V: DriveJson> DriveJson for std::collections::HashMap<String, V> {{
    fn drive_json(&self) -> String {{
        let pairs: Vec<String> = self.iter().map(|(k, v)| format!("{{}}: {{}}", k.drive_json(), v.drive_json())).collect();
        format!("{{{{{{}}}}}}", pairs.join(", "))
    }}
}}
{tuples}
{records}
fn main() {{
    let n: usize = std::env::args().nth(1).expect("a case number").parse().expect("a case number");
    let out: String = match n {{
{arms}
        _ => panic!("no such case"),
    }};
    println!("{{}}", out);
}}
'''

RS_TUPLES = "\n".join(
    "impl<{p}> DriveJson for ({t}) {{ fn drive_json(&self) -> String {{ format!(\"{{{{\\\"__tuple__\\\": [{f}]}}}}\", {a}) }} }}".format(
        p=", ".join(f"T{i}: DriveJson" for i in range(n)), t="".join(f"T{i}, " for i in range(n)),
        f=", ".join("{}" for _ in range(n)), a=", ".join(f"self.{i}.drive_json()" for i in range(n)))
    for n in range(1, 5))

MAIN = re.compile(r"\bfn(\s+)main(\s*\()")


def python_reporter(task, cases):
    if "interface" in task:
        return shapes.python_reporter(task, cases, PY_REPORTER)
    function = task["function"]
    records = records_of(function)
    params = [(p["name"], parse_type(p["type"])) for p in function["params"]]
    calls = []
    for n, (_, case) in enumerate(cases):
        args = ", ".join(py_value(case["input"][name], tree, records, "S.") for name, tree in params)
        calls.append(f"    if n == {n}:\n        return S.{function['name']}({args})")
    return PY_REPORTER.format(result=parse_type(function["result"]), records=records,
                              calls="\n".join(calls) + "\n    raise IndexError(n)")


def rust_reporter(task, solution_text, cases):
    """The candidate, with its own `fn main` renamed, and the reporter, as one Rust file."""
    if "interface" in task:
        raise ValueError("tasks with several functions or operations run in Python only so far (T-017)")
    function = task["function"]
    records = records_of(function)
    params = [(p["name"], parse_type(p["type"])) for p in function["params"]]
    arms = []
    for n, (_, case) in enumerate(cases):
        call = f"{function['name']}(" + ", ".join(rs_value(case["input"][name], tree, records) for name, tree in params) + ")"
        if function["fails"]:
            arm = f"match {call} {{ Ok(actual) => format!(\"{{{{\\\"value\\\": {{}}}}}}\", actual.drive_json()), Err(_) => \"{{\\\"failure\\\": true}}\".to_string() }}"
        else:
            arm = f"{{ let actual: {rs_type(parse_type(function['result']))} = {call}; format!(\"{{{{\\\"value\\\": {{}}}}}}\", actual.drive_json()) }}"
        arms.append(f"        {n} => {arm},")
    record_impls = "\n".join(
        f"impl DriveJson for {name} {{ fn drive_json(&self) -> String {{ "
        + "format!(\"{{\\\"__record__\\\": {{" + ", ".join(f"\\\"{field}\\\": {{}}" for field, _ in fields) + "}}}}\""
        + "".join(f", self.{field}.drive_json()" for field, _ in fields) + ") } }"
        for name, fields in records.items())
    candidate = MAIN.sub(lambda m: f"fn{m.group(1)}candidate_main{m.group(2)}", solution_text)
    return candidate + RS_REPORTER.format(tuples=RS_TUPLES, records=record_impls, arms="\n".join(arms))


# The comparison, outside the candidate's program, with the semantics PY_DRIVER has inside it.

def _close(a, e, tol):
    if tol is None:
        return a == e
    return abs(a - e) <= tol * max(1.0, abs(a), abs(e))


def same(a, e, t, records, tol):
    kind = t[0]
    if kind == "int":
        return type(a) is int and a == e
    if kind == "float":
        return isinstance(a, (int, float)) and not isinstance(a, bool) and _close(a, e, tol)
    if kind == "bool":
        return type(a) is bool and a == e
    if kind == "str":
        return isinstance(a, str) and a == e
    if kind == "list":
        return isinstance(a, list) and len(a) == len(e) and all(same(x, y, t[1], records, tol) for x, y in zip(a, e))
    if kind == "map":
        return isinstance(a, dict) and set(a) == set(e) and all(same(a[k], e[k], t[2], records, tol) for k in e)
    if kind == "option":
        return a is None if e is None else a is not None and same(a, e, t[1], records, tol)
    if kind == "tuple":
        items = a.get("__tuple__") if isinstance(a, dict) else None
        return (isinstance(items, list) and len(items) == len(e)
                and all(same(x, y, p, records, tol) for x, y, p in zip(items, e, t[1])))
    fields = a.get("__record__") if isinstance(a, dict) else None
    return isinstance(fields, dict) and all(f in fields and same(fields[f], e[f], p, records, tol) for f, p in records[t[1]])


def same_any_order(a, e, t, records, tol):
    if not isinstance(a, list) or len(a) != len(e):
        return False
    left = list(e)
    for x in a:
        for i, y in enumerate(left):
            if same(x, y, t[1], records, tol):
                del left[i]
                break
        else:
            return False
    return True


def _plain(a):
    if isinstance(a, dict) and set(a) == {"__tuple__"}:
        return [_plain(x) for x in a["__tuple__"]]
    if isinstance(a, dict) and set(a) == {"__record__"}:
        return {k: _plain(v) for k, v in a["__record__"].items()}
    if isinstance(a, list):
        return [_plain(x) for x in a]
    if isinstance(a, dict):
        return {k: _plain(v) for k, v in a.items()}
    return a


def rs_debug(value, t, records):
    """A value as Rust's `{:?}` writes it, which is what a Rust test shows."""
    kind = t[0]
    if value is None and kind == "option":
        return "None"
    if kind == "option":
        return f"Some({rs_debug(value, t[1], records)})"
    if kind == "bool":
        return "true" if value else "false"
    if kind == "float":
        return repr(float(value))
    if kind == "str":
        return json.dumps(value, ensure_ascii=False)
    if kind == "list":
        return "[" + ", ".join(rs_debug(v, t[1], records) for v in value) + "]"
    if kind == "map":
        return "{" + ", ".join(f"{json.dumps(k, ensure_ascii=False)}: {rs_debug(v, t[2], records)}"
                               for k, v in sorted(value.items())) + "}"
    if kind == "tuple":
        return "(" + ", ".join(rs_debug(v, p, records) for v, p in zip(value, t[1])) + ")"
    if kind == "int":
        return str(value)
    return f"{t[1]} {{ " + ", ".join(f"{f}: {rs_debug(value[f], p, records)}" for f, p in records[t[1]]) + " }"


def shown(out, task, language):
    """The value a case got, written as the language shows it in a test, for the model."""
    if "other" in out:
        return out["other"]
    function = task["function"]
    result, records = parse_type(function["result"]), records_of(function)
    value = _plain(out["value"])
    try:
        return py_value(value, result, records) if language == "python" else rs_debug(value, result, records)
    except (KeyError, TypeError, ValueError, IndexError, AttributeError):
        return json.dumps(out["value"])[:500]


def judge_steps(stdout, case, task, language):
    """The verdict of a case made of steps: that of the first step that is not as expected."""
    lines = stdout.strip().splitlines()
    try:
        steps = json.loads(lines[-1])["steps"] if lines else None
    except (ValueError, KeyError, TypeError):
        steps = None
    if not isinstance(steps, list) or len(steps) != len(case["steps"]) or not all(isinstance(s, dict) for s in steps):
        return "crashed", None
    for n, (out, step) in enumerate(zip(steps, case["steps"]), 1):
        at = f"at step {n}, `{step['call']}`: "
        if "fails" in step:
            if out.get("failure") is not True:
                return "wrong", at + "no failure"
        elif out.get("failure") is True:
            return "wrong", at + "the declared failure"
        elif "expected" in step:
            verdict, got = judge(json.dumps(out), step, shapes.view(task, step["call"]), language)
            if verdict != "ok":
                return verdict, at + str(got)
    return "ok", None


def judge(stdout, case, task, language):
    """The verdict of one case from what its reporter printed, and the value it got when it is wrong."""
    if "steps" in case:
        return judge_steps(stdout, case, task, language)
    if "interface" in task:
        task = shapes.view(task, case["call"])
    lines = stdout.strip().splitlines()
    try:
        out = json.loads(lines[-1]) if lines else None
    except ValueError:
        out = None
    if not isinstance(out, dict) or not ({"value", "failure", "other"} & set(out)):
        return "crashed", None
    if out.get("failure") is True:
        return ("ok" if "fails" in case else "failed"), None
    if "fails" in case:
        return "wrong", shown(out, task, language)
    if "other" in out:
        return "wrong", out["other"]
    function = task["function"]
    result, records = parse_type(function["result"]), records_of(function)
    tol = task["compare"].get("float_tolerance")
    if task["compare"].get("any_order") == "inside":
        good = shapes.same_inside(out["value"], case["expected"], result, records, tol, same)
        return ("ok", None) if good else ("wrong", shown(out, task, language))
    compare = same_any_order if task["compare"].get("any_order") else same
    if compare(out["value"], case["expected"], result, records, tol):
        return "ok", None
    return "wrong", shown(out, task, language)


def run_local(task, language, solution_text, cases, verbose=False):
    """The reporter run here, without a box: for the reference solutions only. Same result as box.run."""
    limit = PROTOCOL["time_limit_seconds_per_case"]
    workdir = Path(tempfile.mkdtemp(prefix="trama-drive-"))
    try:
        if language == "python":
            (workdir / "solution.py").write_text(solution_text, encoding="utf-8")
            (workdir / "reporter.py").write_text(python_reporter(task, cases), encoding="utf-8")
            command = [sys.executable, "-I", "-B", "reporter.py"]
        else:
            (workdir / "main.rs").write_text(rust_reporter(task, solution_text, cases), encoding="utf-8")
            build = subprocess.run(["rustc", *PROTOCOL["rust"]["flags"], *os.environ.get("TRAMA_RUSTC_EXTRA", "").split(),
                                    "-A", "warnings", "-o", "main", "main.rs"], cwd=workdir, capture_output=True, text=True)
            if build.returncode != 0:
                if verbose:
                    print(build.stderr, file=sys.stderr)
                return {"built": False, "build_output": build.stderr, "cases": []}
            command = [str(workdir / "main")]
        results = []
        for n, (label, case) in enumerate(cases):
            try:
                run = subprocess.run(command + [str(n)], cwd=workdir, capture_output=True, text=True, timeout=limit)
                verdict, got = judge(run.stdout, case, task, language) if run.returncode == 0 else ("crashed", None)
                err = run.stderr
            except subprocess.TimeoutExpired:
                verdict, got, err = "crashed", None, f"killed at the time limit of {limit} s"
            results.append({"label": label, "verdict": verdict, "got": got, "stderr": err})
        return {"built": True, "build_output": "", "cases": results}
    finally:
        shutil.rmtree(workdir, ignore_errors=True)


def main(argv):
    args = [a for a in argv[1:] if not a.startswith("--")]
    if len(args) != 3 or args[1] not in ("python", "rust"):
        print(__doc__.split("\n\n")[1], file=sys.stderr)
        return 2
    task = with_added(json.loads(Path(args[0]).read_text(encoding="utf-8")), args[0])
    language, solution = args[1], Path(args[2])
    cases = cases_of(task)
    result = run_local(task, language, solution.read_text(encoding="utf-8"), cases, "--verbose" in argv)
    if not result["built"]:
        print("does not build")
        print("not solved")
        return 1
    verdicts = [c["verdict"] for c in result["cases"]]
    for (label, _), verdict in zip(cases, verdicts):
        print(f"{label}: {verdict}")
    source = len(source_cases(task))
    if len(cases) > source:
        print(f"added: {sum(v == 'ok' for v in verdicts[source:])} of {len(cases) - source} ok")
    solved = all(v == "ok" for v in verdicts[:source])
    print("solved" if solved else "not solved")
    return 0 if solved else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
