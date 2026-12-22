"""Play a program that grows: one call per checkpoint, each given the program of the one before (T-028).

The problems are those of SlopCodeBench (github.com/gabeorlanski/scb-problems, Apache-2.0), read from a
clone outside the repository. Their authors mark every file with a canary and ask that the data stay out
of training corpora. So the statements go to the model with their canary, as they were written, and
statements, tests, programs and test names stay in the directory of the clone: only counts, tokens and
hashes are written under docs/eval/runs.

A checkpoint is one call with no tools: the model is given the statement and its own last program, and
answers with the whole new one. The hidden tests of that checkpoint and of all before it run in a box
without network. The model sees no test and no result, and the next checkpoint starts from its program
whether it passed or not.

Usage:
  python3 tools/eval/evolve.py reference PROBLEM...            the reference solutions against the tests
  python3 tools/eval/evolve.py play RUN PROBLEM... [--effort high] [--sample 1]
  python3 tools/eval/evolve.py show RUN                        one row per checkpoint

The box needs the image `trama-pytest:8.4.2`: the Python image of docs/eval/protocol.json with
`pip install pytest==8.4.2`. The clone is ~/.cache/trama/scb/problems unless TRAMA_SCB says otherwise.
"""

import argparse
import concurrent.futures
import hashlib
import json
import os
import re
import secrets
import shutil
import subprocess
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
import run  # noqa: E402

SCB = Path(os.environ.get("TRAMA_SCB", Path.home() / ".cache" / "trama" / "scb"))
IMAGE = os.environ.get("TRAMA_PYTEST_IMAGE", "trama-pytest:8.4.2")   # a reference solution may need libraries
CEILING = run.PROTOCOL["run"]["ceiling_output_tokens"]
SYSTEM = ("You write programs in Python 3.14 with its standard library only. You have no tools. "
          "Answer with one code block that holds the whole program, one file named main.py, and nothing else.")
FENCE = re.compile(r"```[^\n`]*\n(.*?)\n?```\s*(?=\Z|\n)", re.S)


def problem_dir(problem: str) -> Path:
    return SCB / "problems" / problem


def checkpoints(problem: str) -> int:
    return len(list(problem_dir(problem).glob("checkpoint_*.md")))


def statement(problem: str, n: int) -> str:
    """The statement as its authors wrote it, canary included, with the name of the program filled in."""
    text = (problem_dir(problem) / f"checkpoint_{n}.md").read_text(encoding="utf-8")
    return text.replace("%%%ENTRYPOINT:entry_command%%%", "python main.py").replace("%%%ENTRYPOINT:entry_file%%%", "main.py")


def prompt(problem: str, n: int, program: str) -> str:
    if n == 1:
        return statement(problem, 1)
    return (f"This is main.py as it stands:\n\n```python\n{program}\n```\n\nExtend it as follows. What it did before "
            f"still holds unless this says otherwise.\n\n{statement(problem, n)}")


def judge(problem: str, n: int, files: Path, entry: str) -> list:
    """The hidden tests of checkpoints 1 to n against the program in `files`: one box for each
    checkpoint, three at a time, so that a broken import in one does not hide the others."""
    def one(k: int) -> list:
        name = "trama-evolve-" + secrets.token_hex(8)
        script = (f"cp -r /tests /tmp/tests; cp -r /src /tmp/src; cd /tmp/tests; python -m pytest /tmp/tests/test_checkpoint_{k}.py -q -p no:cacheprovider --tb=short "
                  f"--junitxml=/tmp/r.xml --rootdir=/tmp/tests --entrypoint='python /tmp/src/{entry}' "
                  f"--checkpoint=checkpoint_{n} >/tmp/o 2>&1; cat /tmp/r.xml || tail -c 3000 /tmp/o")
        command = ["docker", "run", "--rm", "--name", name, "--network", "none", "--read-only", "--tmpfs", "/tmp:rw,exec,size=256m",
                   "--memory", "1g", "--pids-limit", "128", "--cpus", "1", "--cap-drop", "ALL", "--security-opt", "no-new-privileges",
                   "--user", f"{os.getuid()}:{os.getgid()}", "-e", "PYTHONDONTWRITEBYTECODE=1", "-e", "HOME=/tmp",
                   "-v", f"{problem_dir(problem) / 'tests'}:/tests:ro", "-v", f"{files}:/src:ro", IMAGE, "sh", "-c", script]
        try:
            done = subprocess.run(command, capture_output=True, text=True, timeout=600)
        except subprocess.TimeoutExpired:
            subprocess.run(["docker", "kill", name], capture_output=True)
            return [{"checkpoint": k, "test": "(the box did not finish)", "ok": False, "why": "time"}]
        try:
            tree = ET.fromstring(done.stdout)
        except ET.ParseError:
            sys.exit(f"{problem}, tests of checkpoint {k}: no report from the box: {(done.stdout + done.stderr)[-800:]}")
        rows = []
        for case in tree.iter("testcase"):
            if case.find("skipped") is not None:
                continue
            bad = next((case.find(t) for t in ("failure", "error") if case.find(t) is not None), None)
            rows.append({"checkpoint": k, "test": case.get("name"), "ok": bad is None,
                         "why": None if bad is None else ((bad.get("message") or "") + "\n" + (bad.text or ""))[:6000]})
        return rows
    with concurrent.futures.ThreadPoolExecutor(3) as pool:
        return [row for rows in pool.map(one, range(1, n + 1)) for row in rows]


def counts(rows: list, n: int) -> dict:
    new, old = [r for r in rows if r["checkpoint"] == n], [r for r in rows if r["checkpoint"] < n]
    return {"new": len(new), "new_failed": sum(not r["ok"] for r in new),
            "old": len(old), "old_failed": sum(not r["ok"] for r in old)}


def reference(problems: list, only: int = 0):
    for problem in problems:
        for n in [only] if only else range(1, checkpoints(problem) + 1):
            base = next(p for p in (problem_dir(problem) / s / f"checkpoint_{n}" for s in ("solutions", "solution")) if p.exists())
            names = [p.name for p in base.glob("*.py")]
            entry = next((e for e in (f"{problem}.py", "main.py") if e in names), names[0] if len(names) == 1 else None)
            if entry is None:
                print(problem, n, "no single entry among", names)
                continue
            rows = judge(problem, n, base, entry)
            print(problem, n, entry, counts(rows, n), [f"{r['checkpoint']}:{r['test']}" for r in rows if not r["ok"]][:6], flush=True)


def play(args):
    run.refusals(args.run)
    provider = run.provider_of("claude_code")
    log = ROOT / "docs" / "eval" / "runs" / args.run / "checkpoints.jsonl"
    done = {(r["problem"], r["sample"], r["effort"], r["checkpoint"]) for r in run.load_jsonl(log)}
    for problem in args.problems:
        program = ""
        for n in range(1, checkpoints(problem) + 1):
            here = SCB / "runs" / args.run / f"{problem}-{args.effort}-{args.sample}" / str(n)
            if (problem, args.sample, args.effort, n) in done:
                program = (here / "src" / "main.py").read_text(encoding="utf-8").rstrip("\n")
                continue
            spent = sum(r["output"] for r in run.load_jsonl(log))
            if spent > CEILING * 0.9:
                sys.exit(f"{spent:,} output tokens spent: the run stops short of the ceiling of {CEILING:,}")
            answer, _ = provider.call(run.PROTOCOL["model"]["model"], args.effort, SYSTEM, prompt(problem, n, program), {})
            shutil.rmtree(here, ignore_errors=True)
            (here / "src").mkdir(parents=True)
            (here / "answer.json").write_text(json.dumps(run.without_emails(answer), ensure_ascii=False), encoding="utf-8")
            blocks = FENCE.findall(answer["text"])
            new = max(blocks, key=len) if blocks else program
            (here / "src" / "main.py").write_text(new + "\n", encoding="utf-8")
            rows = judge(problem, n, here / "src", "main.py")
            (here / "tests.json").write_text(json.dumps(rows, ensure_ascii=False, indent=1), encoding="utf-8")
            usage = answer["usage"]
            row = {"problem": problem, "sample": args.sample, "effort": args.effort, "checkpoint": n, **counts(rows, n),
                   "answered": bool(blocks), "output": usage["output"], "input": usage["input"] + usage["cache_write"] + usage["cache_read"],
                   "seconds": answer["seconds"], "lines": new.count("\n") + 1, "lines_before": program.count("\n") + 1 if program else 0,
                   "sha256": hashlib.sha256(new.encode()).hexdigest(), "model": answer["model"], "claude_code": provider.version()}
            run.append_jsonl(log, row)
            program = new
            print({k: row[k] for k in ("problem", "checkpoint", "new", "new_failed", "old", "old_failed", "output", "lines")}, flush=True)


def show(args):
    rows = run.load_jsonl(ROOT / "docs" / "eval" / "runs" / args.run / "checkpoints.jsonl")
    print("| Problem | Effort | Sample | Checkpoint | New tests failed | Earlier tests failed | Output tokens | Lines |\n|---|---|---:|---:|---:|---:|---:|---:|")
    for r in rows:
        print(f"| {r['problem']} | {r['effort']} | {r['sample']} | {r['checkpoint']} | {r['new_failed']} of {r['new']} | "
              f"{r['old_failed']} of {r['old']} | {r['output']:,} | {r['lines']} |")
    clean = sum(not r["new_failed"] and not r["old_failed"] for r in rows)
    print(f"\n{clean} of {len(rows)} checkpoints pass every test; {sum(not r['new_failed'] for r in rows)} pass the new ones; "
          f"{sum(r['output'] for r in rows):,} output tokens.")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = parser.add_subparsers(dest="command", required=True)
    p = commands.add_parser("reference")
    p.add_argument("problems", nargs="+")
    p.add_argument("--checkpoint", type=int, default=0, help="this one only")
    p = commands.add_parser("play")
    p.add_argument("run")
    p.add_argument("problems", nargs="+")
    p.add_argument("--effort", default="high")
    p.add_argument("--sample", type=int, default=1)
    commands.add_parser("show").add_argument("run")
    args = parser.parse_args()
    {"reference": lambda a: reference(a.problems, a.checkpoint), "play": play, "show": show}[args.command](args)


if __name__ == "__main__":
    main()
