"""Make tasks of many rules that touch each other, with statements that settle every case (T-028, part 3).

Nobody who knows the language writes or picks a task. The subjects are the list below, fixed before the
first call. For each one, in calls with no context but the text here:
  1. an author writes a statement, a signature, a solution and a generator of inputs;
  2. two solvers, given the statement and four examples, write the function without seeing each other;
  3. the three programs run on the same 300 inputs, in a box. Where they differ, an arbiter reads the
     statement and one such input and says whether the statement settles it. If not, it is amended and
     the solvers start again; if it does, who was wrong is recorded, and the author's solution is
     repaired when it was the author's.
A task is kept when the statement settles every difference found, and for nothing else: how many solvers
were wrong is written down and decides nothing. A task not settled in four rounds is left out and named.

Usage:  python3 tools/eval/hard.py RUN [--subjects N]     writes docs/eval/tasks/hard and docs/eval/runs/RUN/hard.jsonl
"""

import argparse
import json
import os
import re
import secrets
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
import run  # noqa: E402
from tasklib import check_value, parse_type, records_of  # noqa: E402

TASKS = ROOT / "docs" / "eval" / "tasks" / "hard"
SUBJECTS = [
    ("parking-charges", "the charges of a car park from a list of entries and exits, with free minutes, daily limits, passes and lost tickets"),
    ("order-matching", "an exchange that matches buy and sell orders, with partial fills, cancellations, minimum quantities and orders that expire"),
    ("loan-desk", "a library's loans, returns, reservations in a queue, renewals, fines and blocked readers"),
    ("card-battle", "a turn-based fight between two rows of creatures with armour, poison, shields and effects at death"),
    ("league-table", "the final table of a league from its results, with several rules to break ties, points taken away and matches awarded"),
    ("warehouse-stock", "a warehouse with batches that expire, reservations, partial shipments, returns and adjustments"),
    ("phone-billing", "a monthly phone bill with plans that change in the middle of the month, shared allowances, bands of price and rounding"),
    ("lift-control", "two lifts that serve calls tick by tick, with capacity, doors that stay open and priorities"),
    ("shift-payroll", "weekly pay from shifts, with breaks, nights, overtime by day and by week, and holidays"),
    ("text-layout", "a paragraph set in lines of fixed width, with hyphenation points, forced breaks, indents and justification"),
    ("event-tickets", "the sale of numbered seats with holds that expire, groups that must sit together, refunds and a waiting list"),
    ("tax-return", "a household's tax with bands, deductions that shrink with income, credits, losses carried over and rounding"),
]
TYPES = ("Types are written so: int, float, bool, str, list<T>, map<str, T> (a dict), option<T> (the value or None), "
         "tuple<T, U>, and the name of a record. Use whole numbers for money and time; avoid float.")
AUTHOR = """Write a programming task about this subject: {subject}.

It must be hard for its rules and not for its algorithm: 12 to 18 rules that touch one another, so that the order in which they apply matters and corner cases meet. One pure function, no input or output, no clock, no randomness. A careful programmer needs 100 to 200 lines.

The statement must settle every case: two people who follow it to the letter give the same result on every valid input. Say what is valid input, the order in which rules apply, how ties are broken, how numbers are rounded. Name no programming language. Use no code fences inside the statement.

{types}

Answer with exactly four fenced blocks, in this order:
1. ```statement: the statement in markdown, 700 to 1300 words.
2. ```json: {{"name": "snake_case", "params": [{{"name": "...", "type": "..."}}], "result": "type", "fails": false, "records": {{"RecordName": [{{"name": "...", "type": "..."}}]}}}}. A record is a dict with those keys in Python.
3. ```python: the solution, a function with that name and those parameters. Standard library only.
4. ```python: `def inputs(rng)`, which takes a random.Random and returns one valid input as a dict from parameter to value, small enough to follow by hand but rich enough that many rules meet; every rule must come up often over many calls."""
SOLVER = """{statement}

Write the function `{signature}` in Python 3.14. Records are dicts with the keys given: {records}. {types}

Examples:
{examples}

Answer with one code block that holds the function and what it needs, and nothing else."""
ARBITER = """This is the statement of a programming task:

<statement>
{statement}
</statement>

Independent programs written from it give different results for this input:

{input}

{results}

Follow the statement to the letter for this input, step by step. Then answer with one fenced ```json block:
{{"settled": true or false, "right": ["A", ...], "reason": "one or two sentences: the rule at stake", "amended": null or "..."}}
"settled" is true when the statement leaves no doubt about the result; "right" then lists the programs whose result is that one, and may be empty. When a reasonable reader could give more than one of the results, "settled" is false and "amended" is the whole statement with the least change that settles this, with no code fences."""
BLOCK = re.compile(r"```(\w*)[^\n]*\n(.*?)\n```", re.S)

RUNNER = '''import importlib.util, json, random, sys, signal
def load(path):
    spec = importlib.util.spec_from_file_location("m_" + path, "/src/" + path + ".py"); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m
job = json.load(open("/src/job.json"))
def stop(*a): raise TimeoutError("too slow")
signal.signal(signal.SIGALRM, stop)
if job["inputs"] is None:
    make = load("inputs").inputs; out = []
    for i in range(job["count"]):
        signal.alarm(5); out.append(json.loads(json.dumps(make(random.Random(1000 + i))))); signal.alarm(0)
else:
    out = {}
    for name in job["programs"]:
        rows = []
        try: f = getattr(load(name), job["function"])
        except BaseException as e: out[name] = [{"error": repr(e)[:300]}] * len(job["inputs"]); continue
        for case in job["inputs"]:
            try:
                signal.alarm(5); rows.append({"value": json.loads(json.dumps(f(**json.loads(json.dumps(case)))))})
            except BaseException as e: rows.append({"error": repr(e)[:300]})
            finally: signal.alarm(0)
        out[name] = rows
sys.__stdout__.write("\\n@@" + json.dumps(out))
'''


def box(files: dict, job: dict):
    work = Path(tempfile.mkdtemp(prefix="trama-hard-"))
    try:
        for name, text in {**files, "runner": RUNNER}.items():
            (work / f"{name}.py").write_text(text + "\n", encoding="utf-8")
        (work / "job.json").write_text(json.dumps(job), encoding="utf-8")
        os.chmod(work, 0o755)
        name = "trama-hard-" + secrets.token_hex(8)
        try:
            done = subprocess.run(["docker", "run", "--rm", "--name", name, "--network", "none", "--read-only", "--tmpfs", "/tmp:rw,size=64m",
                                   "--memory", "1g", "--pids-limit", "64", "--cpus", "1", "--cap-drop", "ALL", "--security-opt", "no-new-privileges",
                                   "--user", f"{os.getuid()}:{os.getgid()}", "-v", f"{work}:/src:ro", run.PROTOCOL["box"]["images"]["python"],
                                   "python3", "-I", "-B", "/src/runner.py"], capture_output=True, text=True, timeout=300)
        except subprocess.TimeoutExpired:
            subprocess.run(["docker", "kill", name], capture_output=True)
            return None, "the box did not finish"
        if "\n@@" not in done.stdout:
            return None, done.stderr[-1500:]
        return json.loads(done.stdout.rsplit("\n@@", 1)[1]), ""
    finally:
        shutil.rmtree(work, ignore_errors=True)


def fits(value, tree, records) -> bool:
    try:
        check_value(value, tree, records)
        return True
    except ValueError:
        return False


def wrapped(function: dict, solution: str) -> str:
    """The author's solution, whose records are dicts, as the runner calls it: records are classes there."""
    records, name = records_of(function), function["name"]
    params = [(p["name"], parse_type(p["type"])) for p in function["params"]]
    classes = "\n\n".join(f"@dataclass\nclass {r}:\n" + "\n".join(f"    {f}: object" for f, _ in fields) for r, fields in records.items())
    return f'''{solution}


# What follows was added by tools/eval/hard.py: the solution takes and gives records as dicts.
from dataclasses import asdict, dataclass, is_dataclass  # noqa: E402


{classes}

_FIELDS = {records!r}
_solve = {name}


def _plain(value):
    if is_dataclass(value):
        return asdict(value)
    if isinstance(value, list):
        return [_plain(v) for v in value]
    return {{k: _plain(v) for k, v in value.items()}} if isinstance(value, dict) else value


def _made(value, tree):
    kind = tree[0]
    if kind == "record":
        return globals()[tree[1]](**{{n: _made(value[n], t) for n, t in _FIELDS[tree[1]]}})
    if kind == "option":
        return None if value is None else _made(value, tree[1])
    if kind == "list":
        return [_made(v, tree[1]) for v in value]
    if kind == "map":
        return {{k: _made(v, tree[2]) for k, v in value.items()}}
    return tuple(_made(v, t) for v, t in zip(value, tree[1])) if kind == "tuple" else value


def {name}({", ".join(n for n, _ in params)}):
    return _made(_solve({", ".join(f"_plain({n})" for n, _ in params)}), {parse_type(function["result"])!r})'''


class Maker:
    def __init__(self, name: str):
        self.log = ROOT / "docs" / "eval" / "runs" / name / "hard.jsonl"
        self.provider = run.provider_of("claude_code")
        self.model, self.effort = run.PROTOCOL["model"]["model"], run.PROTOCOL["model"]["effort"]

    def ask(self, subject: str, role: str, prompt: str) -> str:
        spent = sum(r.get("output", 0) for r in run.load_jsonl(self.log))
        if spent > run.PROTOCOL["run"]["ceiling_output_tokens"] * 0.9:
            sys.exit(f"{spent:,} output tokens spent: the run stops short of its ceiling")
        answer, _ = self.provider.call(self.model, self.effort, "You are a careful programmer. You have no tools.", prompt, {})
        run.append_jsonl(self.log, {"subject": subject, "role": role, "output": answer["usage"]["output"], "seconds": answer["seconds"],
                                    "model": answer["model"], "text": run.without_emails(answer["text"])})
        return answer["text"]

    def note(self, subject: str, **what):
        run.append_jsonl(self.log, {"subject": subject, **what})
        print(subject, {k: v for k, v in what.items() if k != "amended"}, flush=True)

    def make(self, subject: str, about: str):
        for attempt in (1, 2):
            blocks = BLOCK.findall(self.ask(subject, "author", AUTHOR.format(subject=about, types=TYPES)))
            why = None
            try:
                (_, statement), (_, signature), (_, solution), (_, maker) = blocks
                function = json.loads(signature)
                records, result = records_of(function), parse_type(function["result"])
                inputs, why = box({"inputs": maker}, {"inputs": None, "count": 304})
                if inputs is not None:
                    params = [(p["name"], parse_type(p["type"])) for p in function["params"]]
                    if not all(set(i) == {n for n, _ in params} and all(fits(i[n], t, records) for n, t in params) for i in inputs):
                        why = "an input does not have its declared type"
            except (ValueError, KeyError) as error:
                why = f"{type(error).__name__}: {error}"
            if not why:
                break
            self.note(subject, event="author's answer not usable", attempt=attempt, why=why[-400:])
        else:
            return
        shapes = "; ".join(f"{n}: " + ", ".join(f"{f['name']}: {f['type']}" for f in fields) for n, fields in function["records"].items()) or "none"
        call = f"{function['name']}(" + ", ".join(f"{p['name']}: {p['type']}" for p in function["params"]) + f") -> {function['result']}"
        programs, wrong, asked = {"author": solution}, 0, 0
        for turn in range(1, 5):
            shown, _ = box({"author": programs["author"]}, {"inputs": inputs[:4], "programs": ["author"], "function": function["name"]})
            examples = "\n".join(f"- input {json.dumps(i)}\n  result {json.dumps(r.get('value', r))}" for i, r in zip(inputs, shown["author"]))
            for who in ("first", "second"):
                if who not in programs:
                    asked += 1
                    code = BLOCK.findall(self.ask(subject, "solver", SOLVER.format(statement=statement, signature=call, records=shapes, types=TYPES, examples=examples)))
                    programs[who] = max((c for _, c in code), key=len, default="")
            out, why = box(programs, {"inputs": inputs, "programs": list(programs), "function": function["name"]})
            if out is None:
                return self.note(subject, event="left out", why=why)
            bad = [i for i in range(len(inputs)) if len({json.dumps(out[p][i], sort_keys=True) for p in programs}) > 1 or "error" in out["author"][i]]
            self.note(subject, event="compared", turn=turn, differ=len(bad), of=len(inputs),
                      off={p: sum(out[p][i] != out["author"][i] for i in range(len(inputs))) for p in programs if p != "author"})
            if not bad:
                if not all(fits(r["value"], result, records) for r in out["author"]):
                    return self.note(subject, event="left out", why="a result does not have its declared type")
                self.note(subject, event="kept", solvers_asked=asked, solvers_wrong=wrong, lines=programs["author"].count("\n") + 1)
                return self.write(subject, statement, function, programs["author"], inputs, out["author"])
            at = min(bad, key=lambda i: len(json.dumps(inputs[i])))
            order = ["author", "first", "second"]
            names = dict(zip("ABC", order[turn % 3:] + order[:turn % 3]))   # the arbiter cannot tell the author's
            text = self.ask(subject, "arbiter", ARBITER.format(
                statement=statement, input=json.dumps(inputs[at]), results="\n".join(f"Program {k}: {json.dumps(out[p][at])}" for k, p in names.items())))
            try:
                verdict = json.loads([c for k, c in BLOCK.findall(text) if k == "json"][-1])
            except (IndexError, ValueError):
                return self.note(subject, event="left out", why="the arbiter's answer cannot be read")
            self.note(subject, event="arbiter", turn=turn, **{k: verdict.get(k) for k in ("settled", "right", "reason")})
            right = {names[r] for r in verdict.get("right") or [] if r in names}
            if not verdict.get("settled"):
                if not verdict.get("amended"):
                    return self.note(subject, event="left out", why="not settled, and no amendment")
                statement = verdict["amended"]
                programs = {}
            else:
                losers = set(programs) - right
                wrong += len(losers - {"author"})
                programs = {p: c for p, c in programs.items() if p in right}
            if "author" not in programs:
                repaired = BLOCK.findall(self.ask(subject, "repair", SOLVER.format(statement=statement, signature=call, records=shapes, types=TYPES, examples="(none)")))
                programs["author"] = max((c for _, c in repaired), key=len, default="")
        self.note(subject, event="left out", why="not settled in four rounds")

    def write(self, subject, statement, function, solution, inputs, results):
        cases = [{"description": f"input {n}", "input": i, "expected": r["value"]} for n, (i, r) in enumerate(zip(inputs, results), 1)]
        head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True, text=True).stdout.strip()
        task = {"id": subject, "source": {"repository": "https://github.com/CribbNicolas/TRAMA", "commit": head, "path": "tools/eval/hard.py",
                                          "statement": "description.md", "licence": "that of this repository", "copyright": "the authors of TRAMA"},
                "family": "state", "prose": statement, "prose_removed": [], "function": dict(function, fails=False), "compare": {},
                "examples": cases[:4], "vectors": cases[4:64], "left_out": []}
        TASKS.mkdir(exist_ok=True)
        (TASKS / f"{subject}.json").write_text(json.dumps(task, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
        (TASKS.parent / "solutions" / f"{subject}.py").write_text(wrapped(function, solution) + "\n", encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("run")
    parser.add_argument("--subjects", type=int, default=len(SUBJECTS))
    args = parser.parse_args()
    run.refusals(args.run)
    maker = Maker(args.run)
    over = {r["subject"] for r in run.load_jsonl(maker.log) if r.get("event") in ("kept", "left out")}
    for subject, about in SUBJECTS[:args.subjects]:
        if subject not in over:
            maker.make(subject, about)


if __name__ == "__main__":
    main()
