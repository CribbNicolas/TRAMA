"""Write the task files of the coarse tests (T-008) from the source, by the decisions in SPECS.

Usage:  python3 -I tools/eval/build_tasks.py SOURCE [--out DIR]

SOURCE is a clone of exercism/problem-specifications at COMMIT. DIR defaults to docs/eval/tasks.
The exercises taken, and their sets, are those of docs/eval/tasks/SELECTION.md. Everything a person
decided per task is in SPECS below: the function in neutral types, how results are compared, what
was removed from the statement, and which cases were left out and why. The rest is mechanical:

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
from list_tasks import cases_of  # noqa: E402
from tasklib import from_source, parse_type, records_of, snake  # noqa: E402

COMMIT = "81954f93026566a011560c8ae3a9a58f18c6b0fd"
REPOSITORY = "https://github.com/exercism/problem-specifications"
LICENCE = "MIT"
COPYRIGHT = "Copyright (c) 2014, 2019, 2021 Exercism"
FLOATS = {"float_tolerance": 1e-9}

NOTE_FENCES = ["~~~~exercism/note\n", "\n~~~~\n"]


def fn(name, params, result, fails=False, records=None):
    return {"name": name, "params": [{"name": n, "type": t} for n, t in params], "result": result,
            "fails": fails, "records": {k: [{"name": n, "type": t} for n, t in v] for k, v in (records or {}).items()}}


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
    # The held-back set.
    {"id": "food-chain", "set": "held-back", "family": "text",
     "function": fn("recite", [("start_verse", "int"), ("end_verse", "int")], "list<str>"),
     "remove": ["While you could copy/paste the lyrics, or read them from a file, this problem is much more "
                "interesting if you approach it algorithmically.\n"]},
    {"id": "scrabble-score", "set": "held-back", "family": "text",
     "function": fn("score", [("word", "str")], "int")},
    {"id": "word-search", "set": "held-back", "family": "text",
     "function": fn("search", [("grid", "list<str>"), ("words_to_search_for", "list<str>")], "map<str, option<Location>>",
                    records={"Location": [("start", "Point"), ("end", "Point")],
                             "Point": [("column", "int"), ("row", "int")]}),
     "remove": ["For example:\n\n```text\njefblpepre\ncamdcimgtc\noivokprjsm\npbwasqroua\nrixilelhrs\nwolcqlirpc\n"
                "screeaumgr\nalxhpburyi\njalaycalmp\nclojurermt\n```\n\nThere are several programming languages hidden "
                "in the above square.\n"]},
    {"id": "two-bucket", "set": "held-back", "family": "numbers",
     "function": fn("measure", [("bucket_one", "int"), ("bucket_two", "int"), ("goal", "int"), ("start_bucket", "str")],
                    "Measure", fails=True,
                    records={"Measure": [("moves", "int"), ("goal_bucket", "str"), ("other_bucket", "int")]})},
    {"id": "resistor-color-tolerance", "set": "held-back", "family": "numbers",
     "function": fn("label_decoder", [("colors", "list<str>")], "Label",
                    records={"Label": [("value", "float"), ("unit", "str"), ("tolerance", "option<str>")]}),
     "compare": FLOATS,
     "remove": ["In [`Resistor Color Trio`][resistor-color-trio-exercise] you decoded the first three color bands.\n",
                "\n[resistor-color-trio-exercise]: https://exercism.org/tracks/python/exercises/resistor-color-trio\n"]},
    {"id": "prism", "set": "held-back", "family": "numbers",
     "function": fn("find_sequence", [("start", "Start"), ("prisms", "list<Prism>")], "Hits",
                    records={"Start": [("x", "float"), ("y", "float"), ("angle", "float")],
                             "Prism": [("id", "int"), ("x", "float"), ("y", "float"), ("angle", "float")],
                             "Hits": [("sequence", "list<int>")]})},
    {"id": "poker", "set": "held-back", "family": "collections",
     "function": fn("best_hands", [("hands", "list<str>")], "list<str>"),
     "compare": {"any_order": True}},
    {"id": "flower-field", "set": "held-back", "family": "collections",
     "function": fn("annotate", [("garden", "list<str>")], "list<str>")},
    {"id": "game-of-life", "set": "held-back", "family": "collections",
     "function": fn("tick", [("matrix", "list<list<int>>")], "list<list<int>>")},
]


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
