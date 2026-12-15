"""The eligible exercises of the task set (T-008), in the order the walk takes them.

Usage:  python3 -I tools/eval/list_tasks.py SOURCE

SOURCE is a clone of exercism/problem-specifications at the commit pinned in
docs/eval/tasks/SELECTION.md. An exercise is eligible when it has canonical data, is not
deprecated, asks for one function (one `property`) and has at least eight cases.

A case that a later case reimplements (the field `reimplements` names its uuid) is replaced by
it and not counted: keeping both would give two expected values for the same call.

The eligible slugs are sorted by name and shuffled with random.Random(1). The script prints the
figures of the source, then one slug per line, numbered. Offline; it reads only SOURCE.
"""

import json
import random
import statistics
import subprocess
import sys
from pathlib import Path

SEED = 1
MIN_CASES = 8


def leaves(cases):
    """The cases of a canonical-data file, with nested groups flattened, in file order."""
    for case in cases:
        if "cases" in case:
            yield from leaves(case["cases"])
        else:
            yield case


def cases_of(data):
    """The cases that stand: every leaf not reimplemented by a later one."""
    found = list(leaves(data["cases"]))
    replaced = {case["reimplements"] for case in found if "reimplements" in case}
    return [case for case in found if case.get("uuid") not in replaced]


def survey(source: Path):
    exercises = sorted(p.name for p in (source / "exercises").iterdir() if p.is_dir())
    figures = {"exercises": len(exercises), "with_data": 0, "deprecated": 0, "usable": 0,
               "one_function": 0, "failures": 0, "sizes": []}
    eligible = []
    for slug in exercises:
        folder = source / "exercises" / slug
        if (folder / ".deprecated").exists():
            figures["deprecated"] += 1
        if not (folder / "canonical-data.json").exists():
            continue
        figures["with_data"] += 1
        if (folder / ".deprecated").exists():
            continue
        cases = cases_of(json.loads((folder / "canonical-data.json").read_text(encoding="utf-8")))
        figures["usable"] += 1
        figures["sizes"].append(len(cases))
        if any(isinstance(c.get("expected"), dict) and "error" in c["expected"] for c in cases):
            figures["failures"] += 1
        if len({case["property"] for case in cases}) == 1:
            figures["one_function"] += 1
            if len(cases) >= MIN_CASES:
                eligible.append(slug)
    order = sorted(eligible)
    random.Random(SEED).shuffle(order)
    return figures, order


def main(argv):
    if len(argv) != 2:
        print(__doc__.split("\n\n")[1], file=sys.stderr)
        return 2
    source = Path(argv[1])
    commit = subprocess.run(["git", "-C", str(source), "rev-parse", "HEAD"], capture_output=True, text=True, check=True).stdout.strip()
    figures, order = survey(source)
    print(f"source: exercism/problem-specifications at {commit}")
    print(f"exercises {figures['exercises']}; deprecated {figures['deprecated']}; with canonical data {figures['with_data']}; "
          f"with data and not deprecated {figures['usable']}")
    print(f"of those: one function {figures['one_function']}; one function and at least {MIN_CASES} cases {len(order)}; "
          f"with a failure case {figures['failures']}; median cases {statistics.median(figures['sizes'])}")
    print(f"the walk, sorted then shuffled with random.Random({SEED}):")
    for number, slug in enumerate(order, 1):
        print(f"{number}\t{slug}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
