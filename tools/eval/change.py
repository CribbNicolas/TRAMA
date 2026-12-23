"""Changes to programs that exist (T-029): made without knowing the languages compared, then played in each.

Usage:
  python3 tools/eval/change.py make RUN TASK [TASK ..]     writes docs/eval/runs/RUN/<task>.json and <task>.jsonl
  python3 tools/eval/change.py play RUN --from MAKE_RUN    writes docs/eval/runs/RUN/{calls,verdicts}.jsonl
  python3 tools/eval/change.py show RUN [RUN ..]           the table, the ratios and the rule of the expectation

`make`, for a task of the set `hard`, in calls that know nothing of this project:
  1. an author, given the statement, the signature and the reference, asks for a change of several rules,
     and writes the new solution as edits, `changed` (an input of today made one where the change matters)
     and `carried` (an input of today said in the new types, for which nothing changes);
  2. a solver, given the program and the change and not the statement, writes the edits;
  3. both run on 240 changed inputs and on the 64 carried ones, whose results must be those of today.
     Where they differ, an arbiter says whether the text settles it, amends it if not, and says who is
     right; whoever is not writes again. A change not settled in four rounds is left out and named.

`play` gives the model a right program in one language (the same model wrote both, in `hard-opus-one` and
`long-opus`), the change, the new types and four examples; not the old statement. It answers with edits. An
edit that does not apply, a file that is refused and an example that fails are told, at most three
attempts. The last file is judged on 40 more changed inputs and 20 carried ones, never shown.
"""

import argparse
import json
import math
import random
import re
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import box  # noqa: E402
import cell  # noqa: E402
import hard  # noqa: E402
import run  # noqa: E402
import trama  # noqa: E402
from render import py_header  # noqa: E402
from tasklib import parse_type, records_of  # noqa: E402

RUNS = run.ROOT / "docs" / "eval" / "runs"
CEILING = {"make": 90_000, "play": 65_000}   # output tokens of one run, below the protocol's; a run stops at nine tenths
ARMS = {"python": ("hard-opus-one", "python"), "hebra": ("long-opus", "trama@hebra-long")}
EDITS = """Write each edit so:

<<<<<<< OLD
lines of the file as they are now, copied exactly
=======
the lines that take their place
>>>>>>> NEW

The OLD lines of an edit are whole lines and occur exactly once in the file; take as few as make them unique. To insert, repeat a line beside the place. Edits do not overlap."""
EDIT = re.compile(r"^<{7} OLD[^\n]*\n(.*?)^={7}[^\n]*\n(.*?)^>{7} NEW", re.S | re.M)

AUTHOR = """This is the statement of a function that is in use:

<statement>
{statement}
</statement>

Its signature: {function}

The program, in Python, where records are dicts:

```python
{program}
```

Its users now ask for a change. Write it. The change must:
- be one request with 4 to 6 rules that belong together and touch several places of the program and several of today's rules, such as a new kind of event or item, a value that may now be absent, a rule that now depends on something it did not;
- add one or more fields to the records of the input (or a parameter), and leave the result's type as it is;
- leave a way to say every input of today in the new types, with values of the new fields for which every result is that of today;
- settle every case, for a reader who has the program but NOT the statement: speak of fields and values by their names, never of numbered rules; say in what order the new rules apply with today's.

{types}

Answer with exactly four fenced blocks, in this order:
1. ```change: the request in plain prose or a list, 200 to 400 words, no code fences inside.
2. ```json: the whole new signature, in the form of the one above.
3. ```edits: the edits that make the program do it.
4. ```python: two functions. `def changed(rng, old)` takes a random.Random and a valid input of today (a dict from parameter to value) and returns a valid input in the new types in which the new rules matter; each must come up often over many calls. `def carried(old)` returns the same input in the new types, with nothing that the change alters.

{edits}"""
SOLVER = """This is a program in Python, where records are dicts:

```python
{program}
```

The change asked for. Whatever it does not mention stays as it is.

<change>
{change}
</change>

The signature after the change: {function}

Examples after the change:
{examples}

Answer with the edits that make the change, and nothing else. {edits}"""
ARBITER = """A function had this statement:

<statement>
{statement}
</statement>

This change was then asked for; whatever it does not mention stays as it was:

<change>
{change}
</change>

Two programs made from it give different results for this input:

{input}

{results}

Follow the text to the letter for this input. Then answer with one fenced ```json block:
{{"settled": true or false, "amended": null or "...", "right": ["A" and/or "B"], "reason": "one or two sentences: the rule at stake"}}
"settled" is true when the text leaves no doubt about the result. When a reasonable reader could give more than one, it is false and "amended" is the whole text of the change with the least alteration that settles this. "right" lists the programs whose result is the one of the text (as amended), and may be empty."""


def apply(program: str, answer: str):
    """(the program with the edits of the answer, "") or (None, what is wrong with them)."""
    edits = EDIT.findall(answer)
    if not edits:
        return None, "The answer has no edit in the form asked for."
    spans, text = [], program.rstrip("\n") + "\n"
    for n, (old, new) in enumerate(edits, 1):
        found = [m for m in range(len(text)) if text.startswith(old, m) and (m == 0 or text[m - 1] == "\n")] if old.strip() else []
        if len(found) != 1:
            return None, f"Edit {n} was not applied, and neither were the others: its OLD lines occur {len(found)} times in the file."
        spans.append((found[0], found[0] + len(old), new, n))
    spans.sort()
    for (_, end, _, a), (start, _, _, b) in zip(spans, spans[1:]):
        if start < end:
            return None, f"No edit was applied: edits {a} and {b} overlap."
    for start, end, new, _ in reversed(spans):
        text = text[:start] + new + text[end:]
    return text, ""


def spent(folder: Path) -> int:
    for _ in range(5):
        try:
            return _spent(folder)
        except ValueError:   # another process of the same run is half-way through writing a line
            time.sleep(1)
    return _spent(folder)


def _spent(folder: Path) -> int:
    return sum(r.get("output", 0) or r.get("usage", {}).get("output", 0) for p in folder.glob("*.jsonl") for r in run.load_jsonl(p))


# Making

def same(a, b) -> bool:
    return json.dumps(a, sort_keys=True) == json.dumps(b, sort_keys=True)


class Making:
    def __init__(self, name: str, subject: str):
        self.folder, self.subject = RUNS / name, subject
        self.log = self.folder / f"{subject}.jsonl"
        self.provider = run.provider_of("claude_code")
        self.task = json.loads((hard.TASKS / f"{subject}.json").read_text(encoding="utf-8"))
        self.program = (hard.TASKS.parent / "solutions" / f"{subject}.py").read_text(encoding="utf-8").split("\n\n\n# What follows was added")[0] + "\n"
        rows = run.load_jsonl(RUNS / "hard-make" / "hard.jsonl")
        self.generator = [hard.BLOCK.findall(r["text"])[3][1] for r in rows if r["subject"] == subject and r.get("role") == "author"][-1]

    def ask(self, role: str, prompt: str) -> str:
        if spent(self.folder) > CEILING["make"] * 0.9:
            sys.exit(f"{spent(self.folder):,} output tokens spent: the run stops short of its ceiling")
        model = run.PROTOCOL["model"]
        answer, _ = self.provider.call(model["model"], model["effort"], "You are a careful programmer. You have no tools.", prompt, {})
        run.append_jsonl(self.log, {"role": role, "output": answer["usage"]["output"], "seconds": answer["seconds"], "model": answer["model"],
                                    "text": run.without_emails(answer["text"])})
        return answer["text"]

    def note(self, **what):
        run.append_jsonl(self.log, what)
        print(self.subject, {k: v for k, v in what.items() if k != "amended"}, flush=True)

    def inputs_of(self, helpers: str, last: str, count: int):
        module = f"_ns = {{}}\nexec({self.generator!r}, _ns)\n_old = _ns['inputs']\n{helpers}\n{last}"
        return hard.box({"inputs": module}, {"inputs": None, "count": count})

    def author(self):
        """(change, function, program, changed inputs, carried inputs) of a usable answer, or None."""
        old, why = self.task["function"], ""
        prompt = AUTHOR.format(statement=self.task["prose"], function=json.dumps(old), program=self.program, types=hard.TYPES, edits=EDITS)
        written = [r["text"] for r in run.load_jsonl(self.log) if r.get("role") == "author"]   # of a sitting that was cut
        for attempt in (1, 2):
            text = written.pop(0) if written else self.ask("author", prompt + (f"\n\nAn earlier answer to this could not be used: {why}" if why else ""))
            try:
                blocks = re.findall(r"^```(change|json|edits|python)[^\n]*\n(.*?)\n```", text, re.S | re.M)
                if [k for k, _ in blocks] != ["change", "json", "edits", "python"]:
                    raise ValueError(f"the blocks are {[k for k, _ in blocks]}")
                change, helpers = blocks[0][1], blocks[3][1]
                function = dict(json.loads(blocks[1][1]), fails=False)
                records, before = records_of(function), records_of(old)
                if function["result"] != old["result"] or any(records.get(r) != before[r] for r in reached(parse_type(old["result"]), before)):
                    raise ValueError("the type of the result changed")
                program, why = apply(self.program, blocks[2][1])
                if why:
                    raise ValueError(why)
                changed, why = self.inputs_of(helpers, "def inputs(rng):\n    return changed(rng, _old(rng))", 240)
                if changed is None:
                    raise ValueError(why)
                today = [c["input"] for c in self.task["examples"] + self.task["vectors"]]
                carried, why = self.inputs_of(helpers, f"import json\n_all = iter(json.loads({json.dumps(today)!r}))\ndef inputs(rng):\n    return carried(next(_all))", len(today))
                if carried is None:
                    raise ValueError(why)
                params = [(p["name"], parse_type(p["type"])) for p in function["params"]]
                if not all(set(i) == {n for n, _ in params} and all(hard.fits(i[n], t, records) for n, t in params) for i in changed + carried):
                    raise ValueError("an input does not have its declared type")
                out, why = hard.box({"author": program}, {"inputs": carried, "programs": ["author"], "function": function["name"]})
                expected = [c["expected"] for c in self.task["examples"] + self.task["vectors"]]
                if out is None or not all(same(r.get("value"), e) for r, e in zip(out["author"], expected)):
                    raise ValueError(why or "the new program gives other results than today's for carried(old)")
                return change, function, program, changed, carried
            except (ValueError, KeyError, TypeError) as error:
                why = f"{type(error).__name__}: {error}"[-500:]
                self.note(event="author's answer not usable", attempt=attempt, why=why)
        return None

    def make(self):
        made = self.author()
        if made is None:
            return self.note(event="left out", why="no usable answer of the author")
        change, function, program, changed, carried = made
        everything, programs, wrong = changed + carried, {"author": program}, 0
        today = [c["expected"] for c in self.task["examples"] + self.task["vectors"]]
        for turn in range(1, 5):
            for who in ("author", "solver"):
                for _ in (1, 2):
                    if who in programs:
                        break
                    other = next(iter(programs.values()), None)
                    shown = hard.box({"p": other}, {"inputs": changed[:4], "programs": ["p"], "function": function["name"]})[0]["p"] if other else []
                    examples = "\n".join(f"- input {json.dumps(i)}\n  result {json.dumps(r.get('value', r))}" for i, r in zip(changed, shown)) or "(none)"
                    text = self.ask(who if who == "solver" else "repair", SOLVER.format(
                        program=self.program, change=change, function=json.dumps(function), examples=examples, edits=EDITS))
                    new, why = apply(self.program, text)
                    if new is None:
                        self.note(event="edits not applied", who=who, why=why)
                    else:
                        programs[who] = new
            if len(programs) < 2:
                return self.note(event="left out", why="edits that do not apply")
            out, why = hard.box(programs, {"inputs": everything, "programs": list(programs), "function": function["name"]})
            if out is None:
                return self.note(event="left out", why=why)
            broken = sum(not same(r.get("value"), e) for r, e in zip(out["solver"][len(changed):], today))
            bad = [i for i in range(len(everything)) if not same(out["author"][i], out["solver"][i]) or "error" in out["author"][i]]
            self.note(event="compared", turn=turn, differ=len(bad), of=len(everything), carried_broken_by_solver=broken)
            if not bad:
                kept = [r.get("value") for r in out["author"]]
                alters = sum(not same(a, b) for a, b in zip(kept, self.unchanged(changed, function)))
                self.note(event="kept", solver_wrong=wrong, alters=alters, of=len(changed))
                return self.write(change, function, programs["author"], everything, kept, len(changed))
            at = min(bad, key=lambda i: len(json.dumps(everything[i])))
            names = dict(zip("AB", ["author", "solver"][::1 if turn % 2 else -1]))   # the arbiter cannot tell the author's
            text = self.ask("arbiter", ARBITER.format(statement=self.task["prose"], change=change, input=json.dumps(everything[at]),
                                                      results="\n".join(f"Program {k}: {json.dumps(out[p][at])}" for k, p in names.items())))
            try:
                verdict = json.loads([c for k, c in hard.BLOCK.findall(text) if k == "json"][-1])
            except (IndexError, ValueError):
                return self.note(event="left out", why="the arbiter's answer cannot be read")
            self.note(event="arbiter", turn=turn, **{k: verdict.get(k) for k in ("settled", "right", "reason")})
            right = {names[r] for r in verdict.get("right") or [] if r in names}
            if not verdict.get("settled"):
                if not verdict.get("amended"):
                    return self.note(event="left out", why="not settled, and no amendment")
                change = verdict["amended"]
            else:
                wrong += "solver" not in right
            programs = {p: c for p, c in programs.items() if p in right}
        self.note(event="left out", why="not settled in four rounds")

    def unchanged(self, inputs, function):
        """What the program of today gives for the changed inputs, whose new parameters are left out."""
        names = [p["name"] for p in self.task["function"]["params"]]
        out, _ = hard.box({"old": self.program}, {"inputs": [{n: i.get(n) for n in names} for i in inputs], "programs": ["old"], "function": function["name"]})
        return [r.get("value") for r in out["old"]] if out else [None] * len(inputs)

    def write(self, change, function, program, inputs, results, changed):
        cases = [{"description": f"changed {n}" if n <= changed else f"carried {n - changed}", "input": i, "expected": r}
                 for n, (i, r) in enumerate(zip(inputs, results), 1)]
        task = {"id": self.subject, "change": change, "function": function, "compare": {}, "examples": cases[:4],
                "vectors": cases[4:44] + cases[changed:changed + 20], "solution": program}
        (self.folder / f"{self.subject}.json").write_text(json.dumps(task, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")


def reached(tree, records) -> set:
    """The records a type holds, and those they hold."""
    if tree[0] == "record":
        return {tree[1]}.union(*(reached(t, records) for _, t in records[tree[1]]))
    parts = tree[1] if tree[0] == "tuple" else [t for t in tree[1:] if isinstance(t, tuple)]
    return set().union(*(reached(t, records) for t in parts)) if parts else set()


# Playing

PLAY_SYSTEM = "You change a program that exists, written in {language}. Answer with the edits that make the change, and nothing else. {edits}\n\n{line}"
PLAY = """The file:

```{fence}
{program}```

The change asked for. Whatever it does not mention stays as it is.

<change>
{change}
</change>

The types and the signature after the change (the body is left out):

```{fence}
{header}```

Examples after the change:
{examples}"""


def program_of(arm: str, subject: str) -> str:
    folder, language = ARMS[arm]
    calls = [c for c in run.load_jsonl(RUNS / folder / "calls.jsonl") if c["cell"] == f"{subject}/{language}/1"]
    return cell.extract_code(calls[-1]["raw"]["result"])


def system_of(arm: str) -> str:
    variant = cell.variant_of("trama@hebra-long")[1]
    text = PLAY_SYSTEM.format(language="Python" if arm == "python" else "TRAMA", edits=EDITS, line=variant["line"])
    return text if arm == "python" else text + "\n\n" + trama.reference(run.ROOT / variant["reference"])


def judged(arm: str, task: dict, program: str, cases: list) -> dict:
    if arm == "python":
        return box.run(task, "python", program, [(c["description"], c) for c in cases])
    return trama.judge_running(program, dict(task, examples=cases), len(cases), True, "hebra-long")


def play_cell(provider, folder: Path, task: dict, arm: str, bound: dict):
    key, program = f"{task['id']}/{arm}", program_of(arm, task["id"])
    base = "python" if arm == "python" else "trama"
    header = py_header(task["function"]) if arm == "python" else trama.header(task["function"])
    prompt = PLAY.format(fence=base, program=program.rstrip("\n") + "\n", change=task["change"], header=header, examples=cell.example_lines(task, base))
    state, first, kinds = {"cell": key}, None, []
    for attempt in (1, 2, 3):
        answer, state = provider.call(run.PROTOCOL["model"]["model"], run.PROTOCOL["model"]["effort"], system_of(arm), prompt, state, *modes(folder))
        run.append_jsonl(folder / "calls.jsonl", {"cell": key, "attempt": attempt, "usage": answer["usage"], "seconds": answer["seconds"],
                                                  "model": answer["model"], "text": answer["text"], "feedback": prompt if attempt > 1 else None})
        new, said = apply(program, answer["text"])
        if new is not None:
            program = new
            result = judged(arm, task, program, task["examples"])
            good = result["built"] and all(c["verdict"] == "ok" for c in result["cases"])
            if first is None:
                first = right(judged(arm, task, program, task["vectors"]))
            kinds.append("ok" if good else "an example fails" if result["built"] else "refused")
            if good:
                break
            said = cell.feedback(result, base)
        else:
            first = first or [0, 0]
            kinds.append("edits not applied")
        prompt = cell.cut(said, bound) + "\n\nThe edits that were applied stay. Answer with the edits that correct the file as it is now."
        if new is None:
            prompt = cell.cut(said, bound) + "\n\nThe file is as it was before this answer. Send all the edits again."
    row = {"cell": key, "task": task["id"], "arm": arm, "attempts": attempt, "steps": kinds, "first": first, "last": right(judged(arm, task, program, task["vectors"])),
           "of": [40, 20], "program": program}
    run.append_jsonl(folder / "verdicts.jsonl", row)
    print(key, kinds, "first", first, "last", row["last"], flush=True)


def right(result: dict) -> list:
    """[changed inputs right, carried inputs right] of the hidden ones."""
    ok = [c["verdict"] == "ok" for c in result["cases"]] if result["built"] else []
    return [sum(ok[:40]), sum(ok[40:])]


def modes(folder: Path) -> tuple:
    c = json.loads((folder / "calibration.json").read_text(encoding="utf-8"))
    return c["usage_mode"], c["cost_mode"]


def play(name: str, source: str):
    folder, provider = RUNS / name, run.provider_of("claude_code")
    tasks = [json.loads(p.read_text(encoding="utf-8")) for p in sorted((RUNS / source).glob("*.json"))]
    done = {v["cell"] for v in run.load_jsonl(folder / "verdicts.jsonl")}
    calls = run.load_jsonl(folder / "calls.jsonl")
    if any(c["cell"] not in done and not c["cell"].startswith("bare/") for c in calls):
        sys.exit("a cell was interrupted: move its calls to discarded.jsonl first")
    for arm in ARMS:   # what the system text alone costs to read, to be taken away
        if not any(c["cell"] == f"bare/{arm}" for c in calls):
            answer, _ = provider.call(run.PROTOCOL["model"]["model"], run.PROTOCOL["model"]["effort"], system_of(arm), "Reply with the single word: ok", {}, *modes(folder))
            run.append_jsonl(folder / "calls.jsonl", {"cell": f"bare/{arm}", "attempt": 1, "usage": answer["usage"], "seconds": answer["seconds"], "model": answer["model"], "text": answer["text"]})
    for task in tasks:
        for arm in ARMS:
            if f"{task['id']}/{arm}" in done:
                continue
            if spent(folder) > CEILING["play"] * 0.9:
                sys.exit(f"{spent(folder):,} output tokens spent: the run stops short of its ceiling")
            play_cell(provider, folder, task, arm, run.PROTOCOL["loop"]["feedback"])
    print(f"{spent(folder):,} output tokens")


# Showing

def taken(usage: dict) -> int:
    return usage["input"] + usage["cache_write"] + usage["cache_read"]


def show(names: list):
    pairs, rows = {}, []
    for name in names:
        calls, verdicts = run.load_jsonl(RUNS / name / "calls.jsonl"), run.load_jsonl(RUNS / name / "verdicts.jsonl")
        for v in verdicts:
            bare = next(taken(c["usage"]) for c in calls if c["cell"] == f"bare/{v['arm']}")
            mine, before, cost = [c for c in calls if c["cell"] == v["cell"]], 0, 0.0
            for c in mine:   # output 1, new input 1/5, input read again 1/50: the ratios of the public prices
                now = taken(c["usage"]) - bare
                cost += c["usage"]["output"] + (now - before) / 5 + before / 50
                before = now
            row = {"run": name, "task": v["task"], "arm": v["arm"], "read": taken(mine[0]["usage"]) - bare, "output": sum(c["usage"]["output"] for c in mine),
                   "total": round(cost), "with_reference": round(cost + bare / 5), "seconds": round(sum(c["seconds"] for c in mine)), "attempts": v["attempts"], "first": v["first"], "last": v["last"], "of": v["of"]}
            rows.append(row)
            pairs.setdefault((name, v["task"]), {})[v["arm"]] = row
            print(f"{name:14} {v['task']:16} {v['arm']:7} read {row['read']:6,} output {row['output']:6,} total {row['total']:6,} "
                  f"attempts {v['attempts']} {v['steps']} first {v['first']} last {v['last']}")
    for group in [[n] for n in names] + [names] if len(names) > 1 else [names]:
        both = [p for (n, _), p in pairs.items() if n in group and len(p) == 2]
        print(f"\n{' + '.join(group)}: {len(both)} pairs, Hebra over Python")
        for what in ("read", "output", "total", "with_reference", "seconds"):
            logs, rng = [math.log(p["hebra"][what] / p["python"][what]) for p in both], random.Random(1)
            means = sorted(sum(rng.choice(logs) for _ in logs) / len(logs) for _ in range(10_000))
            print(f"  {what:15} {math.exp(sum(logs) / len(logs)):.2f} ({math.exp(means[250]):.2f} to {math.exp(means[9749]):.2f})")
        for arm in ARMS:
            print(f"  {arm:7} right at first {sum(p[arm]['first'] == p[arm]['of'] for p in both)}, at last {sum(p[arm]['last'] == p[arm]['of'] for p in both)}, "
                  f"carried broken in {sum(p[arm]['last'][1] < p[arm]['of'][1] for p in both)}, of {len(both)}; attempts {sum(p[arm]['attempts'] for p in both)}")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    m = sub.add_parser("make")
    m.add_argument("run")
    m.add_argument("tasks", nargs="+")
    p = sub.add_parser("play")
    p.add_argument("run")
    p.add_argument("--from", dest="source", required=True)
    s = sub.add_parser("show")
    s.add_argument("runs", nargs="+")
    args = parser.parse_args()
    if args.command == "show":
        return show(args.runs)
    run.refusals(args.run)
    if args.command == "play":
        return play(args.run, args.source)
    for subject in args.tasks:
        Making(args.run, subject).make()


if __name__ == "__main__":
    main()
