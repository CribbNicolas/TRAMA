"""Run a candidate solution of a task on every case, and say which cases it gets right (T-008).

Usage:  python3 tools/eval/drive.py TASK_FILE python|rust SOLUTION_FILE [--verbose]

It writes a program that calls the task's function on one case, compares the result inside the
program, and prints a verdict. It runs that program once per case, in a temporary directory, under
the time limit of docs/eval/protocol.json. It prints one line per case, then `solved` or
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
repaired (T-009). With --verbose a Rust program that does not build prints the compiler's errors,
which can quote expected values: use it only on the reference solutions.

On a machine without a C linker, TRAMA_RUSTC_EXTRA adds flags after the protocol's, for example
`--target x86_64-unknown-linux-musl -C linker=rust-lld` with that target installed. The protocol's
flags are always given first and are not changed.

It runs code it is given without a sandbox, so it is run only on the reference solutions. Code a
model wrote runs only through tools/eval/box.py, which uses the same drivers inside a container
(T-009). The drivers print, on stderr, the traceback of a crash and the value a wrong case got; the
runner shows those to the model for the examples only, and drive.py never prints them.
"""

import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from render import py_value, rs_type, rs_value  # noqa: E402
from tasklib import parse_type, records_of  # noqa: E402

PROTOCOL = json.loads((HERE.parents[1] / "docs" / "eval" / "protocol.json").read_text(encoding="utf-8"))
VERDICTS = ("ok", "wrong", "failed", "crashed")

PY_DRIVER = '''import os
import sys
import traceback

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
        traceback.print_exc()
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
        traceback.print_exc()
        print("crashed")
        return 1
    if expected is FAIL or not (same_any_order if ANY_ORDER else same)(actual, expected, RESULT):
        print("got: " + repr(actual)[:500], file=sys.stderr)
        print("wrong")
    else:
        print("ok")
    return 0


if __name__ == "__main__":
    sys.exit(main())
'''

RS_DRIVER = '''

// The driver of the coarse tests (tools/eval/drive.py) follows.
trait DriveSame {{
    fn drive_same(&self, other: &Self, tol: f64) -> bool;
}}
impl DriveSame for i64 {{
    fn drive_same(&self, other: &Self, _tol: f64) -> bool {{ self == other }}
}}
impl DriveSame for f64 {{
    fn drive_same(&self, other: &Self, tol: f64) -> bool {{
        if tol == 0.0 {{ return self == other; }}
        (self - other).abs() <= tol * 1.0_f64.max(self.abs()).max(other.abs())
    }}
}}
impl DriveSame for bool {{
    fn drive_same(&self, other: &Self, _tol: f64) -> bool {{ self == other }}
}}
impl DriveSame for String {{
    fn drive_same(&self, other: &Self, _tol: f64) -> bool {{ self == other }}
}}
impl<T: DriveSame> DriveSame for Vec<T> {{
    fn drive_same(&self, other: &Self, tol: f64) -> bool {{
        self.len() == other.len() && self.iter().zip(other.iter()).all(|(a, b)| a.drive_same(b, tol))
    }}
}}
impl<T: DriveSame> DriveSame for Option<T> {{
    fn drive_same(&self, other: &Self, tol: f64) -> bool {{
        match (self, other) {{
            (None, None) => true,
            (Some(a), Some(b)) => a.drive_same(b, tol),
            _ => false,
        }}
    }}
}}
impl<V: DriveSame> DriveSame for std::collections::HashMap<String, V> {{
    fn drive_same(&self, other: &Self, tol: f64) -> bool {{
        self.len() == other.len() && other.iter().all(|(k, b)| self.get(k).map_or(false, |a| a.drive_same(b, tol)))
    }}
}}
trait DriveShow {{
    fn drive_show(&self) -> String;
}}
impl DriveShow for i64 {{
    fn drive_show(&self) -> String {{ self.to_string() }}
}}
impl DriveShow for f64 {{
    fn drive_show(&self) -> String {{ format!("{{:?}}", self) }}
}}
impl DriveShow for bool {{
    fn drive_show(&self) -> String {{ self.to_string() }}
}}
impl DriveShow for String {{
    fn drive_show(&self) -> String {{ format!("{{:?}}", self) }}
}}
impl<T: DriveShow> DriveShow for Vec<T> {{
    fn drive_show(&self) -> String {{ format!("[{{}}]", self.iter().map(|x| x.drive_show()).collect::<Vec<_>>().join(", ")) }}
}}
impl<T: DriveShow> DriveShow for Option<T> {{
    fn drive_show(&self) -> String {{ match self {{ Some(x) => format!("Some({{}})", x.drive_show()), None => "None".to_string() }} }}
}}
impl<V: DriveShow> DriveShow for std::collections::HashMap<String, V> {{
    fn drive_show(&self) -> String {{
        let mut pairs: Vec<String> = self.iter().map(|(k, v)| format!("{{:?}}: {{}}", k, v.drive_show())).collect();
        pairs.sort();
        format!("{{{{{{}}}}}}", pairs.join(", "))
    }}
}}
#[allow(dead_code)]
fn drive_got<T: DriveShow>(actual: &T) {{
    let shown = actual.drive_show();
    eprintln!("got: {{}}", shown.chars().take(500).collect::<String>());
}}
{tuples}
{records}
#[allow(dead_code)]
fn drive_any_order<T: DriveSame>(actual: &Vec<T>, expected: &Vec<T>, tol: f64) -> bool {{
    if actual.len() != expected.len() {{ return false; }}
    let mut used = vec![false; expected.len()];
    'next: for a in actual {{
        for (i, e) in expected.iter().enumerate() {{
            if !used[i] && a.drive_same(e, tol) {{ used[i] = true; continue 'next; }}
        }}
        return false;
    }}
    true
}}

fn main() {{
    let n: usize = std::env::args().nth(1).expect("a case number").parse().expect("a case number");
    let tol: f64 = {tol};
    let verdict: &str = match n {{
{arms}
        _ => panic!("no such case"),
    }};
    println!("{{}}", verdict);
}}
'''

RS_TUPLES = "\n".join(
    "impl<{p}> DriveSame for ({t}) {{ fn drive_same(&self, other: &Self, tol: f64) -> bool {{ {body} }} }}".format(
        p=", ".join(f"T{i}: DriveSame" for i in range(n)), t="".join(f"T{i}, " for i in range(n)),
        body=" && ".join(f"self.{i}.drive_same(&other.{i}, tol)" for i in range(n)))
    + "\nimpl<{p}> DriveShow for ({t}) {{ fn drive_show(&self) -> String {{ format!(\"({f})\", {a}) }} }}".format(
        p=", ".join(f"T{i}: DriveShow" for i in range(n)), t="".join(f"T{i}, " for i in range(n)),
        f=", ".join("{}" for _ in range(n)) + ("," if n == 1 else ""),
        a=", ".join(f"self.{i}.drive_show()" for i in range(n)))
    for n in range(1, 5))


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


def rust_program(task, solution_text, cases=None):
    """The candidate and its driver as one Rust file: every case of the task, or only `cases` when given.
    A failing case prints the value it got on stderr."""
    function = task["function"]
    records = records_of(function)
    params = [(p["name"], parse_type(p["type"])) for p in function["params"]]
    result = parse_type(function["result"])
    compare = "drive_any_order(&actual, &expected, tol)" if task["compare"].get("any_order") else "actual.drive_same(&expected, tol)"
    arms = []
    for n, (_, case) in enumerate(cases_of(task) if cases is None else cases):
        call = f"{function['name']}(" + ", ".join(rs_value(case["input"][name], tree, records) for name, tree in params) + ")"
        if "fails" in case:
            arm = f"match {call} {{ Ok(actual) => {{ drive_got(&actual); \"wrong\" }} Err(_) => \"ok\" }}"
        else:
            check = (f"let expected: {rs_type(result)} = {rs_value(case['expected'], result, records)}; "
                     f"if {compare} {{ \"ok\" }} else {{ drive_got(&actual); \"wrong\" }}")
            arm = f"match {call} {{ Ok(actual) => {{ {check} }} Err(_) => \"failed\" }}" if function["fails"] else f"{{ let actual = {call}; {check} }}"
        arms.append(f"        {n} => {arm},")
    record_impls = "\n".join(
        f"impl DriveSame for {name} {{ fn drive_same(&self, other: &Self, tol: f64) -> bool {{ "
        + (" && ".join(f"self.{field}.drive_same(&other.{field}, tol)" for field, _ in fields) or "true") + " } }\n"
        + f"impl DriveShow for {name} {{ fn drive_show(&self) -> String {{ "
        + "format!(\"" + name + " {{ " + ", ".join(f"{field}: {{}}" for field, _ in fields) + " }}\""
        + "".join(f", self.{field}.drive_show()" for field, _ in fields) + ") } }"
        for name, fields in records.items())
    tol = task["compare"].get("float_tolerance", 0.0)
    return solution_text + RS_DRIVER.format(tuples=RS_TUPLES, records=record_impls, tol=f"{float(tol)!r}_f64", arms="\n".join(arms))


def run_cases(command, count, workdir):
    limit = PROTOCOL["time_limit_seconds_per_case"]
    verdicts = []
    for n in range(count):
        try:
            run = subprocess.run(command + [str(n)], cwd=workdir, capture_output=True, text=True, timeout=limit)
            word = run.stdout.strip().splitlines()[-1] if run.stdout.strip() else ""
            verdicts.append(word if run.returncode == 0 and word in VERDICTS else "crashed")
        except subprocess.TimeoutExpired:
            verdicts.append("crashed")
    return verdicts


def main(argv):
    args = [a for a in argv[1:] if not a.startswith("--")]
    if len(args) != 3 or args[1] not in ("python", "rust"):
        print(__doc__.split("\n\n")[1], file=sys.stderr)
        return 2
    task = with_added(json.loads(Path(args[0]).read_text(encoding="utf-8")), args[0])
    language, solution = args[1], Path(args[2])
    cases = cases_of(task)
    workdir = Path(tempfile.mkdtemp(prefix="trama-drive-"))
    try:
        if language == "python":
            shutil.copyfile(solution, workdir / "solution.py")
            (workdir / "driver.py").write_text(python_program(task), encoding="utf-8")
            verdicts = run_cases([sys.executable, "-I", "driver.py"], len(cases), workdir)
        else:
            (workdir / "main.rs").write_text(rust_program(task, solution.read_text(encoding="utf-8")), encoding="utf-8")
            build = subprocess.run(["rustc", *PROTOCOL["rust"]["flags"], *os.environ.get("TRAMA_RUSTC_EXTRA", "").split(),
                                    "-A", "warnings", "-o", "main", "main.rs"],
                                   cwd=workdir, capture_output=True, text=True)
            if build.returncode != 0:
                if "--verbose" in argv:
                    print(build.stderr, file=sys.stderr)
                print("does not build")
                print("not solved")
                return 1
            verdicts = run_cases([str(workdir / "main")], len(cases), workdir)
    finally:
        shutil.rmtree(workdir, ignore_errors=True)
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
