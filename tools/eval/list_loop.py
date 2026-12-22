"""The order of the walk for the task set of T-017: longest example solution first.

Usage:  python3 -I tools/eval/list_loop.py SOURCE PYTHON_TRACK

SOURCE is a clone of exercism/problem-specifications and PYTHON_TRACK one of exercism/python, at the
commits pinned in docs/eval/tasks/SELECTION-loop.md. A candidate is an exercise of SOURCE that has
canonical data, is not deprecated, has at least eight cases and is in neither set of T-008
(docs/eval/tasks/SELECTION.md). Its length is the tokens (o200k_base, the pinned js-tiktoken of
tools/package-lock.json, so `npm ci` in tools/ comes first) of `.meta/example.py` in the track.

The longest comes first and equal lengths go by name. An exercise the track has no example for comes
after all the others, by its number of cases. Prints a Markdown table; it runs no exercise's code,
calls no model and shows no statement.
"""

import json
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from list_tasks import MIN_CASES, cases_of  # noqa: E402

COUNT = """import { getEncoding } from "js-tiktoken"; import fs from "node:fs";
const e = getEncoding("o200k_base");
console.log(JSON.stringify(JSON.parse(fs.readFileSync(0, "utf8")).map((t) => e.encode(t, [], []).length)));"""


def commit(folder):
    return subprocess.run(["git", "-C", str(folder), "rev-parse", "HEAD"], capture_output=True, text=True, check=True).stdout.strip()


def taken_already():
    """The slugs of T-008's two sets, from the table of its walk."""
    text = (HERE.parents[1] / "docs" / "eval" / "tasks" / "SELECTION.md").read_text(encoding="utf-8")
    return {m[1] for m in re.finditer(r"^\| \d+ \| `([^`]+)` \|.*\*\*(?:fixed|held back)\*\*", text, re.M)}


def candidates(source):
    done = taken_already()
    for folder in sorted((source / "exercises").iterdir()):
        data = folder / "canonical-data.json"
        if folder.name in done or not data.exists() or (folder / ".deprecated").exists():
            continue
        cases = cases_of(json.loads(data.read_text(encoding="utf-8")))
        if len(cases) >= MIN_CASES:
            yield folder.name, len(cases), len({c["property"] for c in cases})


def main(argv):
    if len(argv) != 3:
        print(__doc__.split("\n\n")[1], file=sys.stderr)
        return 2
    source, track = Path(argv[1]), Path(argv[2])
    rows = list(candidates(source))
    example = {s: track / "exercises" / "practice" / s / ".meta" / "example.py" for s, _, _ in rows}
    have = [s for s, _, _ in rows if example[s].exists()]
    out = subprocess.run(["node", "--input-type=module", "-e", COUNT], cwd=HERE.parent, capture_output=True, text=True, check=True,
                         input=json.dumps([example[s].read_text(encoding="utf-8") for s in have]))
    length = dict(zip(have, json.loads(out.stdout)))
    rows.sort(key=lambda r: (r[0] not in length, -length.get(r[0], r[1]), r[0]))
    print(f"exercism/problem-specifications at {commit(source)}; exercism/python at {commit(track)}; "
          f"{len(taken_already())} exercises taken by T-008; {len(rows)} candidates\n")
    print("| # | Exercise | Tokens of the example | Cases | Functions |\n|---|---|---|---|---|")
    for n, (slug, cases, functions) in enumerate(rows, 1):
        print(f"| {n} | `{slug}` | {length.get(slug, 'none')} | {cases} | {functions} |")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
