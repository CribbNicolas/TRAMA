"""Does a list of cases, made before any change, hold the case that failed later? (T-031)

Usage:
  python3 tools/studies/rust/cases.py list DIR TASK [TASK ..]                  DIR/cases/<task>.list.json
  python3 tools/studies/rust/cases.py judge DIR first|second TASK [TASK ..]    DIR/cases/<task>.<judge>.json
  python3 tools/studies/rust/cases.py tasks DIR                                the tasks that have something to catch
  python3 tools/studies/rust/cases.py show DIR

DIR as replay.py and classes.py leave it. Set TRAMA_MODEL to choose the model; a process holds its TMPDIR.
"""

import json
import re
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[1] / "eval")]
import classes  # noqa: E402
import replay  # noqa: E402
import run  # noqa: E402

CEILING, WHOLE, AROUND = 120_000, 60_000, 200
LIST = """Below are an issue of a Rust project and the code it is about, as it is today. Nobody has started on it. Before anyone writes code, make the list of cases that the finished work will be checked against.

<issue>
{issue}
</issue>

<code>
{code}
</code>

At most 15 cases, the ones most worth checking first. Cover both what the issue asks for and what works today and has to keep working. Each case must be concrete enough to be written as a test as it stands: the exact input or situation, and the exact result expected. Do not guess at names, texts or formats that the issue and the code do not settle.

Answer with one fenced ```json block: a list of {{"case": number, "input": "...", "expected": "...", "kind": "asked" or "kept", "from": "the words of the issue or the place in the code it rests on"}}."""
JUDGE = """Before work on an issue of a Rust project began, a list of cases was made to check the work against. Several programmers then made changes, which failed. Say whether the list would have caught each failure, and whether the list is right.

<issue>
{issue}
</issue>

<list>
{cases}
</list>

<project_change>
{project}
</project_change>

{runs}

For each failed change: which case of the list, written as a test exactly as it stands, would fail on that change for the same reason as the failing case given? A case on the same subject that this change would pass does not count, and neither does one too vague to tell. If none, null.

For each case of the list: does the project's own change, which is right by definition, give a result that contradicts what the case expects? Say so only when the change shown makes it clear.

Answer with one fenced ```json block: {{"changes": [{{"change": number, "caught_by": number or null, "why": "one sentence"}}], "contradicted": [{{"case": number, "why": "one sentence"}}]}}."""


def classed(root: Path) -> dict:
    """For each task, its runs in A, B1 or B2, as (run, class, what the first reader says failed)."""
    found = defaultdict(list)
    for r in json.loads((root / "drawn.json").read_text(encoding="utf-8")):
        files = [root / f"{r['task']}.{reader}.json" for reader in ("first", "second")]
        if all(f.exists() for f in files):
            two = [json.loads(f.read_text(encoding="utf-8"))["classes"].get(r["id"], {"class": "D"}) for f in files]
            kept = max(two, key=lambda c: classes.ORDER.index(c["class"]))
            if kept["class"] in ("A", "B1", "B2"):
                found[r["task"]].append((r, kept["class"], kept["case"]))
    return found


def code_of(root: Path, task: str) -> str:
    src, parts = root / "work" / task / "src", []
    for line in replay.sh("git", "diff", "--name-status", "--no-renames", "base", "project", cwd=src).stdout.split("\n")[:-1]:
        status, name = line.split("\t")
        if status == "A" or not name.endswith(".rs") or replay.TEST.search(name):
            continue
        text = replay.sh("git", "show", f"base:{name}", cwd=src).stdout
        if len(text) > WHOLE:
            lines, keep = text.split("\n"), set()
            for at, size in re.findall(r"^@@ -(\d+)(?:,(\d+))? ", replay.sh("git", "diff", "-U0", "base", "project", "--", name, cwd=src).stdout, re.M):
                keep |= set(range(max(0, int(at) - AROUND), min(len(lines), int(at) + int(size or 1) + AROUND)))
            text, last = "", -1
            for n in sorted(keep):
                text += ("" if n == last + 1 else f"[lines {last + 2} to {n} left out]\n") + lines[n] + "\n"
                last = n
        parts.append(f'<file path="{name}">\n{text}\n</file>')
    return "\n".join(parts)


def ask(root: Path, out: Path, prompt: str):
    spent = sum(json.loads(f.read_text(encoding="utf-8"))["output"] for f in out.parent.glob("*.json"))
    if spent > CEILING:
        raise SystemExit(f"stopped: {spent:,} output tokens")
    answer, _ = run.provider_of("claude_code").call(run.PROTOCOL["model"]["model"], "high", "You are a careful engineer who knows Rust well. You have no tools.", prompt, {})
    found = json.loads(re.findall(r"```json\n(.*?)\n```", answer["text"], re.S)[-1])
    out.write_text(json.dumps({"found": found, "output": answer["usage"]["output"], "model": answer["model"]}, indent=1, ensure_ascii=False), encoding="utf-8")
    print(out.name, len(prompt), "characters asked,", answer["usage"]["output"], "tokens", flush=True)


def load(root: Path, task: str, what: str):
    file = root / "cases" / f"{task}.{what}.json"
    return json.loads(file.read_text(encoding="utf-8")) if file.exists() else None


def show(root: Path):
    total, caught, tasks, cases, wrong, output = defaultdict(float), defaultdict(float), {}, 0, 0, 0
    for task, runs in classed(root).items():
        made, two = load(root, task, "list"), [load(root, task, j) for j in ("first", "second")]
        if not made or None in two:
            print("not judged:", task)
            continue
        output += made["output"] + sum(t["output"] for t in two)
        bad = {c["case"] for t in two for c in t["found"]["contradicted"]}
        cases, wrong, mine = cases + len(made["found"]), wrong + len(bad), [0.0, 0.0]
        says = [{c["change"]: c["caught_by"] for c in t["found"]["changes"]} for t in two]
        for n, (r, kind, case) in enumerate(runs):
            by = says[0].get(n + 1), says[1].get(len(runs) - n)   # the second judge has them in the opposite order
            hit = None not in by and not set(by) & bad
            total[kind] += r["stands"]
            caught[kind] += r["stands"] * hit
            mine = [mine[0] + r["stands"] * hit, mine[1] + r["stands"]]
            print(f"{r['id']:44} {kind:3} x{r['stands']:.2f} {'caught' if hit else 'missed':7} {by}  {case[:130]}")
        tasks[task] = mine[0] / mine[1]
        print(f"    {len(made['found'])} cases, contradicted {sorted(bad)}")
    if tasks:
        print("\n" + ", ".join(f"{k} {caught[k]:.1f} of {total[k]:.1f}" for k in ("A", "B1", "B2")))
        print(f"1. caught {100 * sum(caught.values()) / sum(total.values()):.0f}% (half is asked)")
        print(f"2. half or more in {sum(v >= .5 for v in tasks.values())} of {len(tasks)} tasks (half is asked)")
        print(f"3. contradicted {wrong} of {cases} cases, {100 * wrong / cases:.0f}% (at most 15%); {output:,} output tokens")


def main():
    what, root = sys.argv[1], Path(sys.argv[2]).expanduser()
    (root / "cases").mkdir(exist_ok=True)
    if what == "show":
        return show(root)
    found = classed(root)
    if what == "tasks":
        return print(*found)
    for task in sys.argv[3:] if what == "list" else sys.argv[4:]:
        name = "list" if what == "list" else sys.argv[3]
        out, runs = root / "cases" / f"{task}.{name}.json", found[task]
        if out.exists():
            continue
        issue = classes.cut(runs[0][0]["issue"], 14_000)
        if what == "list":
            ask(root, out, LIST.format(issue=issue, code=code_of(root, task)))
            continue
        shown = "\n\n".join(f'<failed_change number="{n}">\nThe failing case: {case}\n{classes.cut(classes.diff_of(r["patch"], False) or classes.diff_of(r["patch"], True), 30_000)}\n</failed_change>'
                            for n, (r, _, case) in enumerate(runs if name == "first" else runs[::-1], 1))
        ask(root, out, JUDGE.format(issue=issue, cases=json.dumps(load(root, task, "list")["found"], indent=1, ensure_ascii=False),
                                    project=classes.cut(classes.diff_of((root / f"{task}.pr.diff").read_text(encoding="utf-8"), True), 45_000), runs=shown))


if __name__ == "__main__":
    main()
