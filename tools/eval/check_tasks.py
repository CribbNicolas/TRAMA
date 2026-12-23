"""Check the task files of the coarse tests (T-008), and with --solve run every reference solution.

Usage:  python3 tools/eval/check_tasks.py [ROOT] [--solve] [--break] [--mutants] [--toolchains]

ROOT is the repository (default: the current directory). Every file in docs/eval/tasks/fixed and
docs/eval/tasks/held-back must:

- match docs/eval/tasks/task.schema.json;
- have types that parse, and records that are declared and used;
- have every input and expected value match its type, a failure case only where the function fails,
  and at least five vectors;
- have a float tolerance when its result holds a float, and `any_order` only for a list;
- use no reserved word of Python, Rust, C, Go, TypeScript, Swift or TRAMA as a name;
- name no programming language in its prose (the list below; the one-letter name C is left to the
  reader, since letters stand alone in tables).

Every file in docs/eval/tasks/added must match docs/eval/tasks/added.schema.json, name a task of
the fixed set, and have values that match the task's types; no added vector repeats an input of the
source's cases.

With --solve, each task's reference solutions, docs/eval/tasks/solutions/<id>.py and <id>.rs, go
through tools/eval/drive.py; every one must print `solved`, and pass every added vector. It needs
python3 and rustc.

With --break, each reference solution is broken in one line: a line at the top of the function's body
returns a default value of the result type (zero, empty, none, false). Every broken copy must print
`not solved`, which shows that the driver can fail on every task.

With --mutants, every single-point change of each Python reference solution is run on the task's
cases (tools/eval/mutants.py). For the fixed set it prints each mutant that drive.py calls solved,
with an input near the task's own on which it differs from the reference, or with "agrees" when no
such input was found. For the held-back set it prints totals only. It is run by hand, not in CI, and
gives no score.

Before --solve, --break or --mutants, the versions of Python and rustc are compared with docs/eval/protocol.json.
A difference is printed. With --toolchains it is an error and nothing is run: continuous integration
uses it, so that the solutions are proved under the toolchains the runs are measured with.
"""

import json
import keyword
import re
import subprocess
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from render import py_value, rs_value  # noqa: E402
import shapes  # noqa: E402
from tasklib import all_types, check_value, parse_type, records_of, uses  # noqa: E402

SETS = ("fixed", "held-back", "confirm", "hard", "loop/fixed", "loop/held-back")
LANGUAGES = ("python", "rust")

RESERVED = {
    "Python": set(keyword.kwlist) | set(keyword.softkwlist),
    "Rust": set("""as break const continue crate else enum extern false fn for if impl in let loop match mod move
        mut pub ref return self Self static struct super trait true type unsafe use where while async await dyn
        abstract become box do final macro override priv typeof unsized virtual yield try gen union safe raw""".split()),
    "C": set("""alignas alignof auto bool break case char const constexpr continue default do double else enum
        extern false float for goto if inline int long nullptr register restrict return short signed sizeof
        static static_assert struct switch thread_local true typedef typeof typeof_unqual union unsigned void
        volatile while""".split()),
    "Go": set("""break case chan const continue default defer else fallthrough for func go goto if import
        interface map package range return select struct switch type var""".split()),
    "TypeScript": set("""break case catch class const continue debugger default delete do else enum export
        extends false finally for function if import in instanceof new null return super switch this throw
        true try typeof var void while with implements interface let package private protected public static
        yield""".split()),
    "Swift": set("""associatedtype borrowing class consuming deinit enum extension fileprivate func import init
        inout internal let nonisolated open operator private precedencegroup protocol public rethrows static
        struct subscript typealias var break case catch continue default defer do else fallthrough for guard
        if in repeat return throw switch where while Any as await false is nil self Self super throws true
        try""".split()),
}
LANGUAGE_NAMES = re.compile(
    r"\b(python|rust|typescript|javascript|ecmascript|swift|java|kotlin|scala|clojure|elixir|erlang|ruby|haskell|"
    r"ocaml|lua|perl|php|julia|dart|zig|nim|golang|fortran|cobol|trama)\b|c\+\+|c#|f#|\bGo\b", re.IGNORECASE)


def trama_keywords(root: Path):
    sys.path.insert(0, str(root / "tools"))
    from check_examples import KEYWORDS  # noqa: E402
    return set(KEYWORDS) | {"let"}  # `let` is decided (TRAMA-00, "Decisions") and comes with T-012


def problems_of(task, schema_validator, reserved):
    found = [f"schema: {e.message} at {'/'.join(map(str, e.absolute_path))}" for e in schema_validator.iter_errors(task)]
    if found:
        return found
    if "interface" not in task:
        return function_problems(task, reserved)
    try:
        for name, one, unchecked in shapes.views_with_cases(task):
            # A step the source does not check must still not fail: it counts with the plainest result.
            plain = default_of(parse_type(one["function"]["result"]), records_of(one["function"]))
            one = dict(one, examples=one["examples"] + [dict(c, expected=plain) for c in unchecked])
            if not one["examples"]:
                found.append(f"{name} is called by no case")
            else:
                found += [f"{name}: {p}" for p in function_problems(one, reserved) if not p.startswith("the prose") or not found]
    except (ValueError, KeyError) as error:
        found.append(f"interface: {error}")
    return list(dict.fromkeys(found))


MADE = "tools/eval/hard.py"   # tasks written by a model for this project: "go" is the English verb in them, and
#                               their names were not chosen by us; a name a language refuses shows in the run


def function_problems(task, reserved):
    found = []
    function = task["function"]
    try:
        records = records_of(function)
        params = [(p["name"], parse_type(p["type"])) for p in function["params"]]
        result = parse_type(function["result"])
        trees = all_types(function)
    except ValueError as error:
        return [f"type: {error}"]

    def records_in(tree):
        if tree[0] == "record":
            return {tree[1]}
        if tree[0] in ("list", "option"):
            return records_in(tree[1])
        if tree[0] == "map":
            return records_in(tree[2])
        if tree[0] == "tuple":
            return set().union(*(records_in(t) for t in tree[1]))
        return set()

    named = set().union(*(records_in(t) for t in trees))
    for name in sorted(named - set(records)):
        found.append(f"the record {name} is used but not declared")
    for name in sorted(set(records) - named):
        found.append(f"the record {name} is declared but not used")
    names = [function["name"]] + [p["name"] for p in function["params"]] + list(records)
    names += [field["name"] for fields in function["records"].values() for field in fields]
    for name in names:
        for language, words in reserved.items():
            if name in words and task["source"]["path"] != MADE:
                found.append(f"the name {name!r} is a reserved word of {language}")
    if uses(result, "float") or any(uses(t, "float") for n, fields in records.items() for _, t in fields if n in records_in(result)):
        if "float_tolerance" not in task["compare"]:
            found.append("the result holds a float but compare has no float_tolerance")
    if task["compare"].get("any_order") is True and result[0] != "list":
        found.append("any_order is set but the result is not a list")
    for kind in ("examples", "vectors"):
        for i, case in enumerate(task[kind]):
            where = f"{kind}[{i}]"
            if sorted(case["input"]) != sorted(name for name, _ in params):
                found.append(f"{where}: inputs {sorted(case['input'])} are not the parameters")
                continue
            try:
                for name, tree in params:
                    check_value(case["input"][name], tree, records, f"{where}.input.{name}")
                if "expected" in case:
                    check_value(case["expected"], result, records, f"{where}.expected")
            except ValueError as error:
                found.append(str(error))
            if "fails" in case and not function["fails"]:
                found.append(f"{where}: a failure is expected but the function does not fail")
    succeed = [c for c in task["examples"] + task["vectors"] if "fails" not in c]
    if not succeed:
        found.append("no case succeeds")
    for match in LANGUAGE_NAMES.finditer(task["prose"]):
        if task["source"]["path"] != MADE or match.group(0).lower() != "go":
            found.append(f"the prose names a programming language: {match.group(0)!r}")
    return found


def default_of(tree, records):
    """The plainest value of a type: zero, empty, none, false; a record of plain fields."""
    kind = tree[0]
    if kind in ("int", "float"):
        return 0
    if kind == "bool":
        return False
    if kind == "str":
        return ""
    if kind in ("list",):
        return []
    if kind == "map":
        return {}
    if kind == "option":
        return None
    if kind == "tuple":
        return [default_of(part, records) for part in tree[1]]
    return {name: default_of(part, records) for name, part in records[tree[1]]}


def breakable(task):
    """The function a broken solution breaks: the task's, or the first of its interface that returns something."""
    if "interface" not in task:
        return task["function"]
    return shapes.view(task, next(n for n, s in shapes.signatures(task).items() if s["result"]))["function"]


def broken(text, language, function):
    """A solution with one line added at the top of the function's body, returning a default value."""
    records = records_of(function)
    result = parse_type(function["result"])
    lines = text.split("\n")
    if language == "python":
        at = next(i for i, l in enumerate(lines) if l.lstrip().startswith(f"def {function['name']}("))
        indent = lines[at][:len(lines[at]) - len(lines[at].lstrip())]
        lines.insert(at + 1, f"{indent}    return {py_value(default_of(result, records), result, records)}")
    else:
        at = next(i for i, l in enumerate(lines) if l.startswith(f"pub fn {function['name']}("))
        value = rs_value(default_of(result, records), result, records)
        lines.insert(at + 1, f"    return {'Ok(' + value + ')' if function['fails'] else value};")
    return "\n".join(lines)


def toolchain_differences(root):
    """What differs between the toolchains here and those of docs/eval/protocol.json."""
    import platform
    protocol = json.loads((root / "docs" / "eval" / "protocol.json").read_text(encoding="utf-8"))
    found = {"python": platform.python_version()}
    try:
        found["rust"] = subprocess.run(["rustc", "--version"], capture_output=True, text=True).stdout.split()[1]
    except (OSError, IndexError):
        found["rust"] = "none"
    return [f"{name} is {found[name]}, the protocol says {protocol[name]['version']}"
            for name in ("python", "rust") if found[name] != protocol[name]["version"]]


def drive(root, path, language, solution, lines=False):
    """drive.py's verdict; with `lines`, every line it printed as well."""
    run = subprocess.run([sys.executable, str(root / "tools" / "eval" / "drive.py"), str(path), language, str(solution)],
                         capture_output=True, text=True)
    verdict = run.stdout.strip().splitlines()[-1] if run.stdout.strip() else f"error: {run.stderr.strip()[-300:]}"
    return (verdict, run.stdout.splitlines()) if lines else verdict


def added_problems(root, path, tasks, validator):
    """What is wrong with one file of added vectors."""
    added = json.loads(path.read_text(encoding="utf-8"))
    found = [f"schema: {e.message} at {'/'.join(map(str, e.absolute_path))}" for e in validator.iter_errors(added)]
    if found:
        return found
    if added["task"] != path.stem:
        found.append(f"the task {added['task']!r} is not the file name")
    task = tasks.get(("fixed", path.stem))
    if task is None:
        return found + ["it names no task of the fixed set"]
    function = task["function"]
    records = records_of(function)
    params = [(p["name"], parse_type(p["type"])) for p in function["params"]]
    result = parse_type(function["result"])
    own = {json.dumps(c["input"], sort_keys=True) for c in task["examples"] + task["vectors"]}
    for i, case in enumerate(added["vectors"]):
        where = f"vectors[{i}]"
        if sorted(case["input"]) != sorted(name for name, _ in params):
            found.append(f"{where}: inputs {sorted(case['input'])} are not the parameters")
            continue
        try:
            for name, tree in params:
                check_value(case["input"][name], tree, records, f"{where}.input.{name}")
            if "expected" in case:
                check_value(case["expected"], result, records, f"{where}.expected")
        except ValueError as error:
            found.append(str(error))
        if "fails" in case and not function["fails"]:
            found.append(f"{where}: a failure is expected but the function does not fail")
        if json.dumps(case["input"], sort_keys=True) in own:
            found.append(f"{where}: the input is already one of the source's cases")
    return found


def main(argv):
    args = [a for a in argv[1:] if not a.startswith("--")]
    solve = "--solve" in argv
    breaking = "--break" in argv
    mutating = "--mutants" in argv
    root = Path(args[0] if args else ".").resolve()
    tasks_dir = root / "docs" / "eval" / "tasks"
    from jsonschema import Draft202012Validator
    validator = Draft202012Validator(json.loads((tasks_dir / "task.schema.json").read_text(encoding="utf-8")))
    reserved = dict(RESERVED, TRAMA=trama_keywords(root))
    loop_validator = Draft202012Validator(json.loads((tasks_dir / "loop.schema.json").read_text(encoding="utf-8")))
    set_of = lambda path: path.parent.relative_to(tasks_dir).as_posix()  # noqa: E731
    solution_of = lambda path, language: path.parents[1] / "solutions" / f"{path.stem}.{'py' if language == 'python' else 'rs'}"  # noqa: E731
    languages_of = lambda path: ("python",) if set_of(path).startswith(("loop/", "confirm", "hard")) else LANGUAGES  # noqa: E731
    paths = [p for s in SETS for p in sorted((tasks_dir / s).glob("*.json"))]
    failed, ids, counts, tasks = 0, set(), {}, {}
    for path in paths:
        task = json.loads(path.read_text(encoding="utf-8"))
        tasks[(set_of(path), path.stem)] = task
        problems = problems_of(task, loop_validator if set_of(path).startswith("loop/") else validator, reserved)
        if task.get("id") != path.stem:
            problems.append(f"the id {task.get('id')!r} is not the file name")
        if task.get("id") in ids:
            problems.append("the id is used twice")
        ids.add(task.get("id"))
        counts.setdefault(set_of(path), {}).setdefault(task.get("family"), 0)
        counts[set_of(path)][task.get("family")] += 1
        for problem in problems:
            print(f"{path.relative_to(root)}: {problem}")
        failed += bool(problems)
    added_validator = Draft202012Validator(json.loads((tasks_dir / "added.schema.json").read_text(encoding="utf-8")))
    added_paths = sorted((tasks_dir / "added").glob("*.json"))
    for path in added_paths:
        problems = added_problems(root, path, tasks, added_validator)
        for problem in problems:
            print(f"{path.relative_to(root)}: {problem}")
        failed += bool(problems)
    for name in SETS:
        by_family = counts.get(name, {})
        print(f"{name}: {sum(by_family.values())} tasks; " + ", ".join(f"{f} {by_family.get(f, 0)}" for f in ("state", "text", "numbers", "collections")))
    print(f"{len(paths)} task files and {len(added_paths)} files of added vectors checked, {failed} with problems")
    if failed or not (solve or breaking or mutating):
        return 1 if failed or not paths else 0
    differences = toolchain_differences(root)
    for difference in differences:
        print(f"toolchain: {difference}")
    if differences and "--toolchains" in argv:
        print("not run: the toolchains differ from the protocol")
        return 1
    if not differences:
        print("toolchains: as in the protocol")
    bad, total = 0, sum(len(languages_of(p)) for p in paths)
    if solve:
        start, unsolved = time.monotonic(), 0
        for path in paths:
            for language in languages_of(path):
                solution = solution_of(path, language)
                verdict, lines = drive(root, path, language, solution, lines=True)
                added = next((l for l in lines if l.startswith("added: ")), None)
                if added:
                    k, n = added.split()[1], added.split()[3]
                    if k != n:
                        verdict += f", but {added}"
                print(f"{set_of(path)}/{path.stem} {language}: {verdict}" + (f" ({added})" if added and k == n else ""))
                unsolved += verdict != "solved"
        print(f"{total - unsolved} of {total} solved in {time.monotonic() - start:.0f} s")
        bad += unsolved
    if breaking:
        import tempfile
        start, caught = time.monotonic(), 0
        with tempfile.TemporaryDirectory(prefix="trama-break-") as scratch:
            for path in paths:
                task = json.loads(path.read_text(encoding="utf-8"))
                for language in languages_of(path):
                    suffix = "py" if language == "python" else "rs"
                    copy = Path(scratch) / f"{path.stem}.{suffix}"
                    original = solution_of(path, language).read_text(encoding="utf-8")
                    copy.write_text(broken(original, language, breakable(task)), encoding="utf-8")
                    verdict = drive(root, path, language, copy)
                    print(f"{set_of(path)}/{path.stem} {language}, broken: {verdict}")
                    caught += verdict == "not solved"
        print(f"{caught} of {total} broken solutions reported not solved in {time.monotonic() - start:.0f} s")
        bad += total - caught
    if mutating:
        bad += report_mutants(root, [p for p in paths if not set_of(p).startswith(("loop/", "confirm", "hard"))])
        print("loop: not examined; mutants are not written for its form yet")
    return 1 if bad else 0


def report_mutants(root, paths):
    """Survivors for the fixed set, one by one; totals only for the held-back set."""
    from mutants import examine, show
    start = time.monotonic()
    totals = {}
    for path in paths:
        task = json.loads(path.read_text(encoding="utf-8"))
        name = path.parent.name
        try:
            result = examine(root, path, task, drive)
        except Exception:
            if name == "fixed":
                raise
            print(f"{name}: a task could not be examined; nothing more is printed about this set")
            return 1
        total = totals.setdefault(name, {"tasks": 0, "mutants": 0, "fail_a_case": 0, "caught": 0, "differ": 0, "agree": 0})
        total["tasks"] += 1
        for key in ("mutants", "fail_a_case"):
            total[key] += result[key]
        total["caught"] += len(result["caught"])
        total["differ"] += len(result["differ"])
        total["agree"] += len(result["agree"])
        if name != "fixed":
            continue
        print(f"fixed/{path.stem}: {result['mutants']} mutants, {result['fail_a_case']} fail a case, "
              f"{len(result['caught'])} survive and are caught by an added vector, "
              f"{len(result['differ'])} survive and differ, {len(result['agree'])} survive and agree"
              + ("" if result["screened"] else " (every mutant judged by drive.py)"))
        for entry in result["caught"]:
            print(f"  line {entry['line']}: `{entry['before']}` became `{entry['after']}`; caught by added vector "
                  + ", ".join(map(str, entry["by"])))
        for entry in result["differ"]:
            print(f"  line {entry['line']}: `{entry['before']}` became `{entry['after']}`; wrong on {entry['wrong']} "
                  f"of {entry['tried']} nearby inputs, e.g. {json.dumps(entry['input'], ensure_ascii=False)}: "
                  f"the reference gives {show(entry['reference'])}, the mutant {show(entry['mutant'])}")
        for entry in result["agree"]:
            print(f"  line {entry['line']}: `{entry['before']}` became `{entry['after']}`; agrees with the "
                  f"reference on all {entry['tried']} nearby inputs")
    for name, total in totals.items():
        print(f"{name}: {total['tasks']} tasks, {total['mutants']} mutants, {total['fail_a_case']} fail a case, "
              f"{total['caught']} caught by an added vector, {total['differ']} survive and differ, "
              f"{total['agree']} survive and agree")
    print(f"mutants examined in {time.monotonic() - start:.0f} s")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
