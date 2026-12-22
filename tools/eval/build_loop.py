"""Build the task files of docs/eval/tasks/loop from the source's canonical data (T-017).

Usage:  python3 -I tools/eval/build_loop.py SOURCE [--out DIR]

SOURCE is a clone of exercism/problem-specifications at the commit pinned below. As build_tasks.py,
it writes each task file whole. The decisions taken by hand are in SPECS: the interface, what was
removed from the statement, the cases left out and why, and the names changed. A name of the source
is changed when it is a reserved word of a language in RESERVED (check_tasks.py) or would hide a
builtin of Python, which would be a trap of this project's making.

The examples are chosen by one rule, the same for every task: of the source's cases in their order,
the first, third, fifth and so on are shown and the others are never shown; a case that is the first
to call some function or operation, or the first to show it failing, is shown too. T-008 shows three
at most, and the loop only corrects what a shown example gives away: with the plainest case of each
function (a game of zeros, an empty set) there would be nothing to correct whatever the program did.
"""

import json
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_tasks import COMMIT, COPYRIGHT, LICENCE, REPOSITORY, statement  # noqa: E402
from list_tasks import leaves  # noqa: E402
from task_spec import FLOATS, NOTE_FENCES  # noqa: E402
from tasklib import from_source, parse_type, records_of, snake  # noqa: E402


def fn(name, params, result, fails=False, note=None, any_order=False):
    out = {"name": name, "params": [{"name": n, "type": t} for n, t in params], "result": result, "fails": fails}
    return out | ({"any_order": True} if any_order else {}) | ({"note": note} if note else {})


def fields(**records):
    return {name: [{"name": n, "type": t} for n, t in items] for name, items in records.items()}


def step(call, _expects=None, **given):
    """A step; `_expects` holds the source's `expected`, when the source gives one."""
    out = {"call": call, "input": given}
    if _expects is None:
        return out
    expected = _expects[0]
    if isinstance(expected, dict) and set(expected) == {"error"}:
        return dict(out, fails=expected["error"])
    return dict(out, expected=expected)


def expects(operation):
    return (operation["expected"],) if "expected" in operation else None


def bowling(case):
    given = case["input"]
    steps = [step("roll", pins=p) for p in given["previousRolls"]]
    last = {"pins": given["roll"]} if case["property"] == "roll" else {}
    return {}, steps + [step(case["property"], (case["expected"],), **last)]


def linked_list(case):
    names = {"delete": "delete_value"}
    return {}, [step(names.get(o["operation"], o["operation"]), expects(o), **({"value": o["value"]} if "value" in o else {}))
                for o in case["input"]["operations"]]


def stopwatch(case):
    first, *rest = case["input"]["commands"]
    if first != {"command": "new"}:
        raise ValueError("a stopwatch case does not begin with `new`")
    return {}, [step(snake(o["command"]), expects(o), **({"by": o["by"]} if "by" in o else {})) for o in rest]


def simple_list(case):
    return {"initial_values": case["input"]["initialValues"]}, [
        step(snake(o["operation"]), expects(o), **({"value": o["value"]} if "value" in o else {})) for o in case["input"]["operations"]]


def buffer(case):
    steps = []
    for o in case["input"]["operations"]:
        found = ({"error": "should not succeed"},) if o.get("should_succeed") is False else expects(o)
        steps.append(step(o["operation"], found, **({"item": o["item"]} if "item" in o else {})))
    return {"capacity": case["input"]["capacity"]}, steps


SET_PAIR = [("set1", "list<int>"), ("set2", "list<int>")]
SET_ONE = [("elements", "list<int>")]
ROBOT = [("position", "Position"), ("direction", "str")]
CIPHER = [("phrase", "str"), ("key", "Key")]
RANGE = [("min_factor", "int"), ("max_factor", "int")]

SPECS = [
    {"id": "palindrome-products", "set": "fixed", "family": "numbers",
     "names": {"min": "min_factor", "max": "max_factor"},
     "records": fields(Palindrome=[("value", "option<int>"), ("factors", "list<tuple<int, int>>")]),
     "functions": [
         fn("smallest", RANGE, "Palindrome", True, "Each pair of factors has the smaller one first; with no palindrome there is no value and no factors.", True),
         fn("largest", RANGE, "Palindrome", True, any_order=True)]},
    {"id": "bowling", "set": "fixed", "family": "state", "cases": bowling,
     "object": {"name": "BowlingGame", "params": [], "operations": [
         fn("roll", [("pins", "int")], None, True, "Fails when that roll cannot happen at that point of a game."),
         fn("score", [], "int", True, "Fails when the game is not complete.")]}},
    {"id": "rest-api", "set": "fixed", "family": "state", "compare": FLOATS,
     "leave_out": lambda c: "its payload and its response have another shape than the rest" if c["input"]["url"] == "/add" else None,
     "remove": ["| Create user              | POST        | /add   | `{\"user\":<name of new user (unique)>}`                                    | N/A                                    | `<User object for new user>`                                                    |\n"],
     "records": fields(User=[("name", "str"), ("owes", "map<str, float>"), ("owed_by", "map<str, float>"), ("balance", "float")],
                       Database=[("users", "list<User>")], UserNames=[("users", "list<str>")],
                       Iou=[("lender", "str"), ("borrower", "str"), ("amount", "float")]),
     "functions": [
         fn("get", [("database", "Database"), ("url", "str"), ("payload", "option<UserNames>")], "Database",
            note="Each call is given the state before the request."),
         fn("post", [("database", "Database"), ("url", "str"), ("payload", "Iou")], "Database",
            note="The result holds only the users the response names.")]},
    {"id": "linked-list", "set": "fixed", "family": "state", "cases": linked_list, "remove": NOTE_FENCES,
     "object": {"name": "LinkedList", "params": [], "operations": [
         fn("push", [("value", "int")], None, note="Adds at the end."),
         fn("pop", [], "int", note="Removes from the end; never called on an empty list."),
         fn("shift", [], "int", note="Removes from the beginning; never called on an empty list."),
         fn("unshift", [("value", "int")], None, note="Adds at the beginning."),
         fn("delete_value", [("value", "int")], None, note="Removes one station with that number, if there is one."),
         fn("count", [], "int")]}},
    {"id": "split-second-stopwatch", "set": "fixed", "family": "state", "cases": stopwatch,
     "object": {"name": "Stopwatch", "note": "Every time is text, hours:minutes:seconds with two digits each: 04:23:06.",
                "params": [], "operations": [
                    fn("start", [], None, True, "A command fails when the state does not allow it."),
                    fn("stop", [], None, True), fn("lap", [], None, True), fn("reset", [], None, True),
                    fn("advance_time", [("by", "str")], None, note="Simulates the passage of time, in any state."),
                    fn("state", [], "str", note="ready, running or stopped."),
                    fn("current_lap", [], "str"),
                    fn("total", [], "str", note="The current lap and the previous ones together."),
                    fn("previous_laps", [], "list<str>")]}},
    {"id": "forth", "set": "fixed", "family": "state",
     "functions": [
         fn("evaluate", [("instructions", "list<str>")], "list<int>", True, "Runs the lines in order and returns the stack, its top last."),
         fn("evaluate_both", [("instructions_first", "list<str>"), ("instructions_second", "list<str>")], "list<list<int>>", True,
            "Runs two programs that share nothing and returns both stacks.")]},
    {"id": "simple-linked-list", "set": "fixed", "family": "state", "cases": simple_list, "remove": NOTE_FENCES,
     "leave_out": lambda c: "the source gives two contradictory orders for toList and asks to choose one; its first is kept"
     if "toList FIFO" in c.get("comments", []) else None,
     "object": {"name": "SimpleLinkedList", "note": "Built by pushing the initial values in order.",
                "params": [{"name": "initial_values", "type": "list<int>"}], "operations": [
                    fn("push", [("value", "int")], None),
                    fn("pop", [], "int", True, "Removes the value pushed last; fails on an empty list."),
                    fn("peek", [], "int", True, "The value pop would remove; fails on an empty list."),
                    fn("count", [], "int"),
                    fn("to_list", [], "list<int>", note="The values in the order pop would give them."),
                    fn("reverse", [], None)]}},
    {"id": "circular-buffer", "set": "fixed", "family": "state", "cases": buffer,
     "object": {"name": "CircularBuffer", "params": [{"name": "capacity", "type": "int"}], "operations": [
         fn("read", [], "int", True, "Removes and returns the oldest item; fails on an empty buffer."),
         fn("write", [("item", "int")], None, True, "Fails on a full buffer."),
         fn("overwrite", [("item", "int")], None),
         fn("clear", [], None, note="Empties the buffer.")]}},
    {"id": "ocr-numbers", "set": "fixed", "family": "text",
     "functions": [fn("convert", [("rows", "list<str>")], "str", True)]},
    {"id": "robot-simulator", "set": "fixed", "family": "state", "names": {"move": "move_robot"},
     "records": fields(Position=[("x", "int"), ("y", "int")], Robot=[("position", "Position"), ("direction", "str")]),
     "functions": [fn("create", ROBOT, "Robot", note="A direction is north, east, south or west."),
                   fn("move_robot", ROBOT + [("instructions", "str")], "Robot")]},
    {"id": "affine-cipher", "set": "fixed", "family": "text", "records": fields(Key=[("a", "int"), ("b", "int")]),
     "functions": [fn("encode", CIPHER, "str", True), fn("decode", CIPHER, "str", True)]},
    {"id": "custom-set", "set": "fixed", "family": "collections", "names": {"set": "elements", "union": "union_of"},
     "functions": [
         fn("empty", SET_ONE, "bool", note="A set is given and returned as a list of its elements, without repeats."),
         fn("contains", SET_ONE + [("element", "int")], "bool"),
         fn("subset", SET_PAIR, "bool", note="Whether the first is a subset of the second."),
         fn("disjoint", SET_PAIR, "bool"), fn("equal", SET_PAIR, "bool"),
         fn("add", SET_ONE + [("element", "int")], "list<int>", any_order=True),
         fn("intersection", SET_PAIR, "list<int>", any_order=True),
         fn("difference", SET_PAIR, "list<int>", note="The elements of the first that are not in the second.", any_order=True),
         fn("union_of", SET_PAIR, "list<int>", any_order=True)]},
]


def converted(call, signature, records, where):
    """A call's values from the source's form into the task file's."""
    params = [(p["name"], parse_type(p["type"])) for p in signature["params"]]
    optional = {n for n, t in params if t[0] == "option"}
    if not set(n for n, _ in params) - optional <= set(call["input"]) <= {n for n, _ in params}:
        raise ValueError(f"{where}: {signature['name']} is given {sorted(call['input'])}")
    out = dict(call, input={n: from_source(call["input"].get(n), t, records, f"{where}.{n}") for n, t in params})
    if "expected" in call:
        out["expected"] = from_source(call["expected"], parse_type(signature["result"]), records, f"{where}.expected")
    return out


def shown_cases(cases):
    """The cases at odd places, and the first of each function or operation, and of each one failing."""
    seen, shown = set(), []
    for place, case in enumerate(cases, 1):
        now = {(s["call"], "fails" in s) for s in case.get("steps", [case])}
        if place % 2 or now - seen:
            shown.append(case)
        seen |= now
    return shown


def standing_cases(data):
    """list_tasks.cases_of, on whole leaves."""
    found = list(leaves(data["cases"]))
    replaced = {c["reimplements"] for c in found if "reimplements" in c}
    return [c for c in found if c.get("uuid") not in replaced]


def build(source, spec):
    folder, names = source / "exercises" / spec["id"], spec.get("names", {})
    interface = {"records": spec.get("records", {})} | {k: spec[k] for k in ("functions", "object") if k in spec}
    records = records_of(interface)
    found = {s["name"]: s for s in (spec["functions"] if "functions" in spec else spec["object"]["operations"])}
    cases, left_out = [], []
    for case in standing_cases(json.loads((folder / "canonical-data.json").read_text(encoding="utf-8"))):
        reason = spec["leave_out"](case) if "leave_out" in spec else None
        if reason:
            left_out.append({"description": case["description"], "reason": reason})
            continue
        where = f"{spec['id']}: {case['description']}"
        if "cases" in spec:
            new, steps = spec["cases"](case)
            built = converted({"input": new}, {"name": "the construction", "params": spec["object"]["params"]}, records, where)
            cases.append({"description": case["description"], "new": built["input"],
                          "steps": [converted(s, found[s["call"]], records, where) for s in steps]})
        else:
            name = names.get(case["property"], snake(case["property"]))
            given = {names.get(k, snake(k)): v for k, v in case["input"].items()}
            cases.append({"description": case["description"]} | converted(step(name, (case["expected"],), **given), found[name], records, where))
    shown = shown_cases(cases)
    file_name, prose, removed = statement(folder, spec.get("remove", []))
    return {"id": spec["id"],
            "source": {"repository": REPOSITORY, "commit": COMMIT, "path": f"exercises/{spec['id']}",
                       "statement": file_name, "licence": LICENCE, "copyright": COPYRIGHT},
            "family": spec["family"], "prose": prose, "prose_removed": removed, "interface": interface,
            "names_changed": names | ({"delete": "delete_value"} if spec["id"] == "linked-list" else {}),
            "compare": spec.get("compare", {}), "examples": shown, "vectors": [c for c in cases if c not in shown], "left_out": left_out}


def main(argv):
    args = argv[1:]
    if not args or args[0].startswith("--"):
        print(__doc__.split("\n\n")[1], file=sys.stderr)
        return 2
    source = Path(args[0])
    out = Path(args[args.index("--out") + 1]) if "--out" in args else Path(__file__).resolve().parents[2] / "docs" / "eval" / "tasks" / "loop"
    commit = subprocess.run(["git", "-C", str(source), "rev-parse", "HEAD"], capture_output=True, text=True, check=True).stdout.strip()
    if commit != COMMIT:
        print(f"the source is at {commit}, not at {COMMIT}", file=sys.stderr)
        return 1
    for spec in SPECS:
        task = build(source, spec)
        path = out / spec["set"] / f"{spec['id']}.json"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(task, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"{spec['set']:9} {spec['id']:26} {len(task['examples'])} examples, {len(task['vectors'])} vectors, {len(task['left_out'])} left out")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
