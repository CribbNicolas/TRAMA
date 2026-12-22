"""Write the task files of the coarse tests (T-008) from the source, by the decisions in SPECS.

Usage:  python3 -I tools/eval/build_tasks.py SOURCE [--out DIR]

SOURCE is a clone of exercism/problem-specifications at COMMIT. DIR defaults to docs/eval/tasks.
The exercises taken, and their sets, are those of docs/eval/tasks/SELECTION.md. Everything a person
decided per task is in SPECS below: the function in neutral types, how results are compared, what
was removed from the statement, and which cases were left out and why. Those of the held-back tasks
are in held_back_specs.py, which a session that works on the language does not open. The rest is
mechanical:

- the statement is the exercise's instructions.md (description.md when there is none), without
  its first heading, with the removals applied; each removal is kept in `prose_removed`;
- cases are those of list_tasks.cases_of, in file order; parameters and record fields take
  the source's names in snake_case;
- `examples` are the first two cases that succeed and the first that fails, if any; `vectors` are
  all the others.

Running it again writes the same files. Offline; it reads only SOURCE.
"""

import json
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import held_back_specs  # noqa: E402
from list_tasks import cases_of  # noqa: E402
from task_spec import FLOATS, NOTE_FENCES, fn  # noqa: E402
from tasklib import from_source, parse_type, records_of, snake  # noqa: E402

COMMIT = "81954f93026566a011560c8ae3a9a58f18c6b0fd"
REPOSITORY = "https://github.com/exercism/problem-specifications"
LICENCE = "MIT"
COPYRIGHT = "Copyright (c) 2014, 2019, 2021 Exercism"

SPECS = [
    # The fixed set.
    {"id": "armstrong-numbers", "set": "fixed", "family": "numbers",
     "function": fn("is_armstrong_number", [("number", "int")], "bool"),
     "leave_out": {"scenario": "big-integer", "reason": "the number does not fit a 64-bit int"}},
    {"id": "alphametics", "set": "fixed", "family": "numbers",
     "function": fn("solve", [("puzzle", "str")], "option<map<str, int>>")},
    {"id": "sum-of-multiples", "set": "fixed", "family": "numbers",
     "function": fn("sum", [("factors", "list<int>"), ("limit", "int")], "int")},
    {"id": "pig-latin", "set": "fixed", "family": "text",
     "function": fn("translate", [("phrase", "str")], "str")},
    {"id": "isogram", "set": "fixed", "family": "text",
     "function": fn("is_isogram", [("phrase", "str")], "bool")},
    {"id": "bob", "set": "fixed", "family": "text",
     "function": fn("response", [("hey_bob", "str")], "str")},
    {"id": "yacht", "set": "fixed", "family": "collections",
     "function": fn("score", [("dice", "list<int>"), ("category", "str")], "int"),
     "remove": NOTE_FENCES},
    {"id": "state-of-tic-tac-toe", "set": "fixed", "family": "collections",
     "function": fn("gamestate", [("board", "list<str>")], "str", fails=True)},
    {"id": "sublist", "set": "fixed", "family": "collections",
     "function": fn("sublist", [("list_one", "list<int>"), ("list_two", "list<int>")], "str")},
    {"id": "camicia", "set": "fixed", "family": "state",
     "function": fn("simulate_game", [("player_a", "list<str>"), ("player_b", "list<str>")], "GameResult",
                    records={"GameResult": [("status", "str"), ("cards", "int"), ("tricks", "int")]}),
     "remove": ["\n~~~~exercism/advanced\nFor those who want to take on a more exciting challenge, the hunt for other records "
                "for the longest game with an end is still open.\nThere are 653,534,134,886,878,245,000 (approximately 654 "
                "quintillion) possibilities, and we haven't calculated them all yet!\n~~~~\n"]},
    {"id": "save-the-cow", "set": "fixed", "family": "state",
     "function": fn("guess", [("word", "str"), ("guesses", "list<str>")], "GameState", fails=True,
                    records={"GameState": [("state", "str"), ("masked_word", "str"), ("remaining_failures", "int")]})},
] + held_back_specs.SPECS


# The confirmation set (T-027): docs/eval/tasks/SELECTION-confirm.md.
CONFIRM = [
    {"id": "word-count", "family": "text", "function": fn("count_words", [("sentence", "str")], "map<str, int>")},
    {"id": "house", "family": "text", "function": fn("recite", [("start_verse", "int"), ("end_verse", "int")], "list<str>")},
    {"id": "rotational-cipher", "family": "text", "function": fn("rotate", [("text", "str"), ("shift_key", "int")], "str")},
    {"id": "pangram", "family": "text", "function": fn("is_pangram", [("sentence", "str")], "bool")},
    {"id": "change", "family": "numbers",
     "function": fn("find_fewest_coins", [("coins", "list<int>"), ("target", "int")], "list<int>", fails=True),
     "compare": {"any_order": True}},
    {"id": "perfect-numbers", "family": "numbers", "function": fn("classify", [("number", "int")], "str", fails=True),
     "remove": ["Depending on your language track, you may also need to implement a way to determine whether a given number is "
                "[abundant](#abundant) or [deficient](#deficient).\n"]},
    {"id": "leap", "family": "numbers", "function": fn("leap_year", [("year", "int")], "bool")},
    {"id": "largest-series-product", "family": "numbers",
     "function": fn("largest_product", [("digits", "str"), ("span", "int")], "int", fails=True)},
    {"id": "binary-search", "family": "collections",
     "function": fn("find", [("array", "list<int>"), ("value", "int")], "int", fails=True)},
    {"id": "saddle-points", "family": "collections",
     "function": fn("saddle_points", [("matrix", "list<list<int>>")], "list<Point>", records={"Point": [("row", "int"), ("column", "int")]}),
     "compare": {"any_order": True}},
    {"id": "dominoes", "family": "collections", "function": fn("can_chain", [("dominoes", "list<tuple<int, int>>")], "bool")},
]
SPECS += [dict(spec, set="confirm") for spec in CONFIRM]


def statement(folder: Path, removals):
    path = folder / "instructions.md"
    if not path.exists():
        path = folder / "description.md"
    text = path.read_text(encoding="utf-8")
    first, rest = text.split("\n", 1)
    if not first.startswith("# "):
        raise ValueError(f"{path}: expected a heading on the first line")
    removed = []
    for part in removals:
        if rest.count(part) != 1:
            raise ValueError(f"{path}: the removal {part[:50]!r} occurs {rest.count(part)} times")
        rest = rest.replace(part, "\n" if part.startswith("\n") and part.endswith("\n") else "")
        removed.append(part.strip("\n"))
    while "\n\n\n" in rest:
        rest = rest.replace("\n\n\n", "\n\n")
    return path.name, rest.strip("\n") + "\n", removed


def build(source: Path, spec):
    folder = source / "exercises" / spec["id"]
    function = spec["function"]
    records = records_of(function)
    params = [(p["name"], parse_type(p["type"])) for p in function["params"]]
    result = parse_type(function["result"])
    cases, left_out = [], []
    rule = spec.get("leave_out")
    for case in cases_of(json.loads((folder / "canonical-data.json").read_text(encoding="utf-8"))):
        if rule and rule["scenario"] in case.get("scenarios", []):
            left_out.append({"description": case["description"], "reason": rule["reason"]})
            continue
        given = {snake(key): value for key, value in case["input"].items()}
        if sorted(given) != sorted(name for name, _ in params):
            raise ValueError(f"{spec['id']}: case {case['description']!r} has inputs {sorted(given)}")
        entry = {"description": case["description"],
                 "input": {name: from_source(given[name], tree, records, f"{spec['id']}.{name}") for name, tree in params}}
        expected = case["expected"]
        if isinstance(expected, dict) and set(expected) == {"error"}:
            if not function["fails"]:
                raise ValueError(f"{spec['id']}: a failure case, but the function does not fail")
            entry["fails"] = expected["error"]
        else:
            entry["expected"] = from_source(expected, result, records, f"{spec['id']}.expected")
        cases.append(entry)
    shown = [c for c in cases if "fails" not in c][:2] + [c for c in cases if "fails" in c][:1]
    shown.sort(key=cases.index)
    file_name, prose, removed = statement(folder, spec.get("remove", []))
    return {
        "id": spec["id"],
        "source": {"repository": REPOSITORY, "commit": COMMIT, "path": f"exercises/{spec['id']}",
                   "statement": file_name, "licence": LICENCE, "copyright": COPYRIGHT},
        "family": spec["family"],
        "prose": prose,
        "prose_removed": removed,
        "function": function,
        "compare": spec.get("compare", {}),
        "examples": shown,
        "vectors": [c for c in cases if c not in shown],
        "left_out": left_out,
    }


def main(argv):
    args = argv[1:]
    if not args or args[0].startswith("--"):
        print(__doc__.split("\n\n")[1], file=sys.stderr)
        return 2
    source = Path(args[0])
    out = Path(args[args.index("--out") + 1]) if "--out" in args else Path(__file__).resolve().parents[2] / "docs" / "eval" / "tasks"
    commit = subprocess.run(["git", "-C", str(source), "rev-parse", "HEAD"], capture_output=True, text=True, check=True).stdout.strip()
    if commit != COMMIT:
        print(f"the source is at {commit}, not at {COMMIT}", file=sys.stderr)
        return 1
    for spec in SPECS:
        task = build(source, spec)
        path = out / spec["set"] / f"{spec['id']}.json"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(task, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"{spec['set']:9} {spec['id']:26} {len(task['examples'])} examples, {len(task['vectors'])} vectors, "
              f"{len(task['left_out'])} left out")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
