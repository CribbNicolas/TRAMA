"""Tasks with several functions, or with operations on one value (T-017).

A task of T-008 has a `function`. A task of the loop's set has an `interface` in its place:

    records     as in T-008
    functions   [{name, params, result, fails, any_order?, note?}]; a case names the one it calls:
                {description, call, input, expected | fails}
    object      {name, note?, params, operations: [{name, params, result | null, fails, note?}]}; a case
                builds one value and applies its steps in order:
                {description, new, steps: [{call, input, expected | fails | nothing}]}

An interface has either `functions` or `object`. A step with neither `expected` nor `fails` must only
not fail. `any_order` means that every list inside the function's result is compared without order.
A `note` says, in one sentence of this project, what the statement leaves unsaid of a name; the model
sees it as a comment. The statement itself is never added to.

Everything else reads such a task through `view`: one function and one call of it, in the form of
T-008. Python only so far; Rust is added if the gate of T-017 passes.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from render import py_header, py_type, py_value  # noqa: E402
from tasklib import parse_type, records_of  # noqa: E402


def records_in(tree, records):
    """The names of the records a type uses, those inside other records included."""
    kind = tree[0]
    if kind == "record":
        return {tree[1]}.union(*(records_in(t, records) for _, t in records.get(tree[1], [])))
    if kind in ("list", "option"):
        return records_in(tree[1], records)
    if kind == "map":
        return records_in(tree[2], records)
    if kind == "tuple":
        return set().union(*(records_in(t, records) for t in tree[1]))
    return set()


def signatures(task) -> dict:
    """{name: signature} of the functions, or of the operations of the object."""
    interface = task["interface"]
    found = interface["functions"] if "functions" in interface else interface["object"]["operations"]
    return {s["name"]: s for s in found}


def view(task, name) -> dict:
    """The task as if `name` were its only function: what the tools of T-008 read."""
    signature, records = signatures(task)[name], records_of(task["interface"])
    types = [p["type"] for p in signature["params"]] + [signature["result"] or "bool"]
    used = set().union(*(records_in(parse_type(t), records) for t in types))
    compare = {k: v for k, v in task["compare"].items() if k != "any_order"}
    if signature.get("any_order"):
        compare["any_order"] = "inside"
    return dict(task, compare=compare, function={
        "name": name, "params": signature["params"], "result": signature["result"] or "bool", "fails": signature["fails"],
        "records": {n: f for n, f in task["interface"]["records"].items() if n in used}})


def typed(params):
    return [(p["name"], parse_type(p["type"])) for p in params]


def arguments(params, values, records, module=""):
    return ", ".join(py_value(values[name], tree, records, module) for name, tree in typed(params))


# What a model is shown

def header(task, language) -> str:
    if language != "python":
        raise ValueError("tasks with several functions or operations are rendered in Python only so far (T-017)")
    interface = task["interface"]
    fails = any(s["fails"] for s in signatures(task).values())
    # The head (imports, failure, records) is the one of T-008, with an empty function cut off its end.
    head = py_header({"name": "cut", "params": [], "result": "int", "fails": fails, "records": interface["records"]})
    lines = [head[:head.index("def cut(")].rstrip("\n"), "", ""]

    def signature(s, indent="", receiver=""):
        params = ", ".join(([receiver] if receiver else []) + [f"{n}: {py_type(t)}" for n, t in typed(s["params"])])
        result = py_type(parse_type(s["result"])) if s.get("result") else "None"
        note = [f"{indent}# {s['note']}"] if s.get("note") else []
        return note + [f"{indent}def {s['name']}({params}) -> {result}:", f"{indent}    ..."]

    if "functions" in interface:
        for s in interface["functions"]:
            lines += signature(s) + ["", ""]
    else:
        thing = interface["object"]
        lines += [f"# {thing['note']}"] if thing.get("note") else []
        lines += [f"class {thing['name']}:"] + signature({"name": "__init__", "params": thing["params"]}, "    ", "self") + [""]
        for s in thing["operations"]:
            lines += signature(s, "    ", "self") + [""]
    return "\n".join(lines).rstrip("\n") + "\n"


def example_lines(task, language) -> str:
    if language != "python":
        raise ValueError("Python only so far (T-017)")
    interface, records, found = task["interface"], records_of(task["interface"]), signatures(task)

    def outcome(case, signature):
        if "fails" in case:
            return "raises `Failure`"
        return f"returns `{py_value(case['expected'], parse_type(signature['result']), records)}`" if "expected" in case else ""

    lines = []
    for case in task["examples"]:
        if "steps" not in case:
            s = found[case["call"]]
            lines.append(f"- `{s['name']}({arguments(s['params'], case['input'], records)})` {outcome(case, s)}")
            continue
        thing = interface["object"]
        steps = []
        for step in case["steps"]:
            s = found[step["call"]]
            steps.append(f"`{s['name']}({arguments(s['params'], step['input'], records)})` {outcome(step, s)}".rstrip())
        lines.append(f"- After `{thing['name']}({arguments(thing['params'], case['new'], records)})`: " + "; ".join(steps))
    return "\n".join(lines)


def order_notes(task) -> list:
    names = [n for n, s in signatures(task).items() if s.get("any_order")]
    if not names:
        return []
    return ["The order of the elements of a list does not matter in what " + ", ".join(f"`{n}`" for n in names) +
            (" returns." if len(names) == 1 else " return.")]


# The reporter: the one of T-008 with a type per case, and one that applies steps.

STEPS = '''

def main():
    n = int(sys.argv[1])
    try:
        import solution as S
    except BaseException:
        traceback.print_exc()
        return 1
    failure = getattr(S, "Failure", None)
    try:
        build, steps = call(n, S)
        value, out = build(), []
        for step, result in steps:
            try:
                got = step(value)
            except BaseException as error:
                if failure is None or not isinstance(error, failure):
                    raise
                out.append({"failure": True})
                continue
            if result is None:
                out.append({"done": True})
                continue
            try:
                out.append({"value": enc(got, result)})
            except Other as other:
                out.append({"other": str(other)})
    except BaseException:
        traceback.print_exc()
        return 1
    print(json.dumps({"steps": out}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
'''


def python_reporter(task, cases, template) -> str:
    records, found = records_of(task["interface"]), signatures(task)
    calls, results = [], []
    for n, (_, case) in enumerate(cases):
        if "steps" not in case:
            s = found[case["call"]]
            results.append(parse_type(s["result"]))
            calls.append(f"    if n == {n}:\n        return S.{s['name']}({arguments(s['params'], case['input'], records, 'S.')})")
            continue
        thing = task["interface"]["object"]
        calls.append(f"    if n == {n}:\n        return (lambda: S.{thing['name']}({arguments(thing['params'], case['new'], records, 'S.')})), [")
        for step in case["steps"]:
            s = found[step["call"]]
            kind = parse_type(s["result"]) if s["result"] else None
            calls.append(f"            (lambda o: o.{s['name']}({arguments(s['params'], step['input'], records, 'S.')}), {kind!r}),")
        calls.append("        ]")
    text = template.replace("RESULT = {result!r}", "RESULTS = {results!r}").replace("enc(actual, RESULT)", "enc(actual, RESULTS[n])")
    text = text.format(results=results, records=records, calls="\n".join(calls) + "\n    raise IndexError(n)")
    return text[:text.index("\n\ndef main():")] + STEPS if "object" in task["interface"] else text


# The comparison without order, at any depth

def same_inside(a, e, t, records, tol, same):
    kind = t[0]
    if kind == "list":
        if not isinstance(a, list) or len(a) != len(e):
            return False
        left = list(e)
        for x in a:
            at = next((i for i, y in enumerate(left) if same_inside(x, y, t[1], records, tol, same)), None)
            if at is None:
                return False
            del left[at]
        return True
    if kind == "option":
        return a is None if e is None else a is not None and same_inside(a, e, t[1], records, tol, same)
    if kind == "tuple":
        items = a.get("__tuple__") if isinstance(a, dict) else None
        return (isinstance(items, list) and len(items) == len(e)
                and all(same_inside(x, y, p, records, tol, same) for x, y, p in zip(items, e, t[1])))
    if kind == "map":
        return (isinstance(a, dict) and set(a) == set(e)
                and all(same_inside(a[k], e[k], t[2], records, tol, same) for k in e))
    if kind == "record":
        fields = a.get("__record__") if isinstance(a, dict) else None
        return isinstance(fields, dict) and all(
            f in fields and same_inside(fields[f], e[f], p, records, tol, same) for f, p in records[t[1]])
    return same(a, e, t, records, tol)


# The checks

def views_with_cases(task):
    """Each function or operation as a task of T-008 with the calls the cases make of it, and the
    construction of the object as one more. A step that only must not fail is given a plain value."""
    interface = task["interface"]
    calls = {name: [] for name in signatures(task)}
    new = []
    for kind in ("examples", "vectors"):
        for case in task[kind]:
            if "steps" in case:
                new.append({"description": "", "input": case["new"], "expected": False})
                for step in case["steps"]:
                    calls.setdefault(step["call"], []).append(dict(step, description=""))
            else:
                calls.setdefault(case["call"], []).append(case)
    unknown = [name for name in calls if name not in signatures(task)]
    if unknown:
        raise ValueError(f"the cases call {unknown}, which the interface does not have")
    out = []
    for name, cases in calls.items():
        one = view(task, name)
        out.append((name, dict(one, examples=[c for c in cases if "expected" in c or "fails" in c], vectors=[]),
                    [c for c in cases if "expected" not in c and "fails" not in c]))
    if "object" in interface:
        thing = {"name": "new_value", "params": interface["object"]["params"], "result": "bool", "fails": False, "records": {}}
        out.append(("the construction", dict(task, function=thing, compare={}, examples=new, vectors=[]), []))
    return out
