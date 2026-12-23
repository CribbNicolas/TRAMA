"""Two readers class each failure of T-030, apart, and the rule is applied.

Usage:
  python3 tools/studies/rust/classes.py read DIR first|second TASK [TASK ..]   DIR/<task>.<reader>.json
  python3 tools/studies/rust/classes.py show DIR

DIR as replay.py leaves it. A reader is one call for each task, with no tools and no word of this
project: the issue as the agents had it, the project's change, and each drawn change with the tests it
fails. The second reader gets the runs in the opposite order. Set TRAMA_MODEL to choose the model.
"""

import json
import re
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[1] / "eval")]
import replay  # noqa: E402
import run  # noqa: E402

ORDER = "A B1 B2 C D".split()   # from the most to the least favourable to the idea
PROMPT = """An issue of a Rust project was given to several programmers, each working alone. None saw the project's own change or its tests. Their changes were then tested with the tests that came with the project's own change, and failed. Say why each one failed.

<issue>
{issue}
</issue>

<project_change>
{project}
</project_change>

{runs}

Give each change exactly one class:
- A: something that worked before is broken, and the issue did not ask for that.
- B1: part of the request is missing or wrong, and the issue itself holds the case that shows it: an example, a value, or a rule stated in words.
- B2: part of the request is missing or wrong, but the issue does not hold the case; a careful reader would still accept that it follows from the issue.
- C: the tests ask for what the issue does not say and does not imply: a name, a signature, a text, a format, or one choice among several that are reasonable.
- D: other: the environment, an unsteady test, or no real failure.

Look at what the failing tests check, and at what the change does with that case. A test that does not compile against the change because it uses a name the issue never gives is C. When several causes meet, give the class of the cause without which most of the failing tests would pass.

Answer with one fenced ```json block: a list of {{"change": number, "class": "...", "case": "the failing case in one sentence", "in_issue": "the words of the issue that hold the case, or null", "why": "one or two sentences"}}."""


def cut(text: str, size: int) -> str:
    return text if len(text) <= size else text[:size] + f"\n[{len(text) - size} more characters left out]"


def diff_of(patch: str, tests: bool) -> str:
    """The files of a patch, those of the tests last, without lock files and change logs."""
    parts = [p for p in re.split(r"(?m)^(?=diff --git )", patch) if p.startswith("diff --git")]
    name = [(p.split("\n", 1)[0].split(" b/")[-1], p) for p in parts]
    keep = [(n, p) for n, p in name if not re.search(r"Cargo\.lock$|CHANGELOG|\.md$", n)]
    return "".join(cut(p, 12_000) for n, p in keep if not replay.TEST.search(n)) + ("".join(cut(p, 12_000) for n, p in keep if replay.TEST.search(n)) if tests else "")


def said_of(row: dict, broke: list, missing: list) -> str:
    if not row["tests"] or (row["errors"] and len(broke) + len(missing) > 50):
        return "The tests do not compile against this change:\n" + "\n".join(row["errors"])
    lines = [f"Tests that passed before any change and fail now ({len(broke)}): " + ", ".join(broke[:12]),
             f"Tests that came with the project's change and fail ({len(missing)}): " + ", ".join(missing[:12])]
    return "\n".join(lines) + ("\nCompile errors: " + "\n".join(row["errors"][:6]) if row["errors"] else "") + "\nEnd of the output:\n" + row["tail"][-3500:]


def read(root: Path, reader: str, tasks: list):
    provider = run.provider_of("claude_code")
    for task in tasks:
        out = root / f"{task}.{reader}.json"
        if out.exists():
            continue
        rows = json.loads((root / f"{task}.replay.json").read_text(encoding="utf-8"))
        drawn = [r for r in json.loads((root / "drawn.json").read_text(encoding="utf-8")) if r["task"] == task]
        drawn = [r for r in (drawn if reader == "first" else drawn[::-1]) if any(replay.failing(rows, r["id"]))]
        if not drawn:
            out.write_text(json.dumps({"classes": {}, "output": 0}), encoding="utf-8")
            continue
        runs = "\n\n".join(f"<change number=\"{n}\">\n{cut(diff_of(r['patch'], False) or 'Only files of the tests, which the project\'s own then replaced:' + chr(10) + diff_of(r['patch'], True), 30_000)}\n\n{said_of(rows[r['id']], *replay.failing(rows, r['id']))}\n</change>" for n, r in enumerate(drawn, 1))
        prompt = PROMPT.format(issue=cut(drawn[0]["issue"], 14_000), project=cut(diff_of((root / f"{task}.pr.diff").read_text(encoding="utf-8"), True), 45_000), runs=runs)
        answer, _ = provider.call(run.PROTOCOL["model"]["model"], "high", "You are a careful reviewer of Rust code. You have no tools.", prompt, {})
        found = json.loads(re.findall(r"```json\n(.*?)\n```", answer["text"], re.S)[-1])
        out.write_text(json.dumps({"classes": {drawn[c["change"] - 1]["id"]: c for c in found}, "output": answer["usage"]["output"], "model": answer["model"]}, indent=1, ensure_ascii=False), encoding="utf-8")
        print(task, reader, [c["class"] for c in found], answer["usage"]["output"], flush=True)


def show(root: Path):
    drawn, weight, tasks, agree, output, missing = json.loads((root / "drawn.json").read_text(encoding="utf-8")), defaultdict(float), defaultdict(set), 0, 0, []
    readers, read_runs = {}, 0
    for r in drawn:
        for reader in ("first", "second"):
            file = root / f"{r['task']}.{reader}.json"
            if file.exists() and file not in readers:
                readers[file] = json.loads(file.read_text(encoding="utf-8"))
        two = [readers.get(root / f"{r['task']}.{reader}.json") for reader in ("first", "second")]
        if None in two:
            missing.append(r["id"])
            continue
        classes = [t["classes"].get(r["id"], {"class": "D"})["class"] for t in two]
        read_runs += 1
        agree += classes[0] == classes[1]
        kept = max(classes, key=ORDER.index)
        weight[kept] += r["stands"]
        tasks[kept].add(r["task"])
        print(f"{r['id']:48} {classes[0]:3}{classes[1]:3} -> {kept:3} x{r['stands']:.2f}  {(two[0]['classes'].get(r['id']) or {}).get('case', 'fails nothing when run again')[:150]}")
    total, counted = sum(weight.values()), sum(weight[c] for c in ("A", "B1", "B2"))
    print("\n" + ", ".join(f"{c} {weight[c]:.0f} ({100 * weight[c] / total:.0f}%, {len(tasks[c])} tasks)" for c in ORDER))
    print(f"the readers agree on {agree} of {read_runs}; {sum(t['output'] for t in readers.values()):,} output tokens; not classed: {missing or 'none'}")
    print(f"the rule: A and B1 are {100 * (weight['A'] + weight['B1']) / counted:.0f}% of the failures that are not C or D (a third is asked); "
          f"{len(tasks['A'] | tasks['B1'] | tasks['B2'])} tasks counted (ten are asked)" if counted else "nothing to count")


if __name__ == "__main__":
    if sys.argv[1] == "read":
        read(Path(sys.argv[2]).expanduser(), sys.argv[3], sys.argv[4:])
    else:
        show(Path(sys.argv[2]).expanduser())
