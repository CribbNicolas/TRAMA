"""Which functions short programs reach for (T-027): counted in the example solutions of Exercism's Python track.

Usage:  python3 -I tools/studies/library/used.py TRACK      (TRACK: a clone of github.com/exercism/python)

Prints, for each name, how many solutions use it. The exercises of every task set of this repository
are left out, so that a function is not chosen for a task it is then measured on. Those of the held-back
sets are recognised by the word in the row of the SELECTION files and never printed. It reads the
solutions as data and runs none.
"""

import ast
import collections
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
TASKS = ROOT / "docs" / "eval" / "tasks"


def taken() -> set:
    named = {p.stem for d in ("fixed", "confirm", "loop/fixed") for p in (TASKS / d).glob("*.json")}
    for name in ("SELECTION.md", "SELECTION-loop.md"):
        for line in (TASKS / name).read_text(encoding="utf-8").split("\n"):
            slug = re.match(r"\| *\d+ \| `([\w-]+)` \|", line)
            if slug and "held" in line:
                named.add(slug[1])
    return named


def uses(tree) -> set:
    found = set()
    for x in ast.walk(tree):
        if isinstance(x, ast.Call):
            found.add(f"{x.func.id}()" if isinstance(x.func, ast.Name) else f".{x.func.attr}()" if isinstance(x.func, ast.Attribute) else "")
        elif isinstance(x, ast.BinOp) and isinstance(x.op, ast.Pow):
            found.add("**")
        elif isinstance(x, ast.Subscript) and isinstance(x.slice, ast.Slice):
            found.add("[a:b]")
        elif isinstance(x, (ast.Set, ast.SetComp)):
            found.add("set()")
        elif isinstance(x, ast.Import | ast.ImportFrom):
            found |= {f"import {x.module}"} if isinstance(x, ast.ImportFrom) else {f"import {a.name}" for a in x.names}
    return found - {""}


def main():
    skip, count, read = taken(), collections.Counter(), 0
    for folder in sorted((Path(sys.argv[1]) / "exercises" / "practice").iterdir()):
        example = folder / ".meta" / "example.py"
        if folder.name not in skip and example.exists():
            read += 1
            count.update(uses(ast.parse(example.read_text(encoding="utf-8"))))
    print(f"{read} solutions, {len(skip)} exercises left out")
    for name, n in count.most_common():
        if n >= 3:
            print(f"{n:4} {name}")


if __name__ == "__main__":
    main()
