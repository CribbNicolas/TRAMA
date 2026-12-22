"""Judge the TRAMA answers of a run: do their types hold, and do they pass every case (T-027).

Usage:  python3 tools/evaluator/judge.py docs/eval/runs/<run id> [--write]
        python3 tools/evaluator/judge.py --answer    one answer, for the runner (tools/eval/trama.py)

It calls no model. Each answer runs in a process of its own; the evaluator gives a program no way to
touch files or the network, so no box is needed. A case has 10 seconds, as in the protocol, but this
evaluator is many times slower than a compiled program: a case that runs out of it is run again with
six times as much and reported as slow. --write leaves the result in <run>/judged.json.

  solved      the types hold and every case of the source is right
  wrong       the types hold and some case is not right
  ill typed   the types do not hold: a compiler of TRAMA would refuse the program
  unsupported the evaluator does not cover something the program uses
"""

import subprocess
import os
import json
import resource
import signal
import sys
from concurrent.futures import ProcessPoolExecutor
from multiprocessing import get_context
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(HERE), str(ROOT / "tools" / "eval")]
import cell  # noqa: E402
import drive  # noqa: E402
from check import TypeProblem, Unsupported, unify, Mismatch  # noqa: E402
from evaluate import NONE, Failure, Panic, Program, V, some  # noqa: E402
from tasklib import parse_type, records_of  # noqa: E402
from tree import ParseError, parse  # noqa: E402


class Slow(BaseException):
    pass


def value(x, t, records):
    kind = t[0]
    if kind == "list":
        return tuple(value(v, t[1], records) for v in x)
    if kind == "tuple":
        return tuple(value(v, p, records) for v, p in zip(x, t[1]))
    if kind == "map":
        return {k: value(v, t[2], records) for k, v in x.items()}
    if kind == "option":
        return NONE if x is None else some(value(x, t[1], records))
    if kind in ("int", "float", "bool", "str"):
        return float(x) if kind == "float" else x
    return V((t[1], *[value(x[f], p, records) for f, p in records[t[1]]]))


def plain(x, t, records):
    """A result in the form the reporters of tools/eval/drive.py print."""
    kind = t[0]
    if kind == "list":
        return [plain(v, t[1], records) for v in x]
    if kind == "tuple":
        return {"__tuple__": [plain(v, p, records) for v, p in zip(x, t[1])]}
    if kind == "map":
        return {k: plain(v, t[2], records) for k, v in x.items()}
    if kind == "option":
        return None if x == NONE else plain(x[1], t[1], records)
    if kind in ("int", "float", "bool", "str"):
        return x
    return {"__record__": {f: plain(v, p, records) for (f, p), v in zip(records[t[1]], x[1:])}}


def limited(call, seconds):
    def late(*_):
        raise Slow()
    signal.signal(signal.SIGALRM, late)
    signal.alarm(seconds)
    try:
        return call()
    finally:
        signal.alarm(0)


def signature(program, task):
    """The function the task asks for, with the types it asks for."""
    import trama
    wanted = Program(trama.header(task["function"])).checker.functions[task["function"]["name"]].aux
    found = program.checker.functions.get(task["function"]["name"])
    if found is None:
        raise TypeProblem("T2002", "1:1", "the function asked for is not there")
    try:
        assert len(found.aux[0]) == len(wanted[0])
        for (_, a), (_, b) in zip(found.aux[0] + [(None, found.aux[1])], wanted[0] + [(None, wanted[1])]):
            unify(a, b)
    except (Mismatch, AssertionError):
        raise TypeProblem("T3001", found.at, "the signature is not the one asked for") from None


def one_case(program, task, case, seconds=(10, 60)):
    function, records = task["function"], records_of(task["function"])
    args = [value(case["input"][p["name"]], parse_type(p["type"]), records) for p in function["params"]]

    def call():
        try:
            return {"value": plain(program.functions[function["name"]](*args), parse_type(function["result"]), records)}, None
        except Failure:
            return {"failure": True}, None
        except (Panic, RecursionError, MemoryError) as error:
            return {}, f"{type(error).__name__}: {error}"
    slow = False
    try:
        out, why = limited(call, seconds[0])
    except Slow:
        slow = True
        try:
            if not seconds[1]:
                raise Slow()
            out, why = limited(call, seconds[1])
        except Slow:
            out, why = {}, f"no answer in {sum(seconds)} s"
    verdict, got = drive.judge(json.dumps(out), case, task, "rust")
    return {"verdict": verdict, "slow": slow, "why": why or got}


def laws_of(program):
    """What the laws without parameters say: holds, broken or panics."""
    out = {"ill typed": len(program.law_problems)}
    for name, law in program.laws.items():
        if program.checker.laws[name].aux[0]:
            said = "with parameters, not run"
        else:
            try:
                said = "holds" if limited(law, 10) else "broken"
            except (Panic, Failure, Slow, RecursionError):
                said = "panics or fails"
        out[said] = out.get(said, 0) + 1
    return {k: v for k, v in out.items() if v}


def judge(source, task, typed=False):
    result = {"cases": [], "laws": {}, "problem": None}
    try:
        program = Program(source, typed)
        signature(program, task)
    except (TypeProblem, Unsupported, ParseError) as problem:
        kind = {TypeProblem: "ill typed", Unsupported: "unsupported", ParseError: "does not parse"}[type(problem)]
        return dict(result, verdict=kind, problem=str(problem))
    try:
        for label, case in drive.cases_of(task):
            result["cases"].append(dict(one_case(program, task, case), case=label))
        result["laws"] = laws_of(program)
    except Unsupported as problem:
        return dict(result, verdict="unsupported", problem=str(problem))
    result["law_problems"] = list(program.law_problems.values())
    result["notes"] = program.checker.notes
    source_ok = all(c["verdict"] == "ok" for c in result["cases"] if not c["case"].startswith("added"))
    return dict(result, verdict="solved" if source_ok else "wrong")


def work(job):
    name, source, path = job
    trial = cell.variant_of(name.split("/")[1])[1].get("trial")
    if trial:   # the trial is chosen when the evaluator starts, so it judges in a process of its own
        task = drive.with_added(json.loads(Path(path).read_text(encoding="utf-8")), path)
        done = subprocess.run([sys.executable, __file__, "--answer"], input=json.dumps({"source": source, "task": task, "typed": True}),
                              capture_output=True, text=True, encoding="utf-8", env=dict(os.environ, TRAMA_TRIAL=trial), check=True)
        return name, json.loads(done.stdout)
    typed = cell.variant_of(name.split("/")[1])[1].get("typed", False)
    resource.setrlimit(resource.RLIMIT_AS, (3 << 30, 3 << 30))
    sys.setrecursionlimit(20000)
    task = drive.with_added(json.loads(Path(path).read_text(encoding="utf-8")), path)
    return name, judge(source, task, typed)


def side_by_side(function, jobs, seconds):
    """The results of a function over the jobs, six at a time, in their order; TimeoutError when they take too long.

    The six processes are started once: starting more of them later, from a process that already has
    threads, was seen to hang."""
    pool = ProcessPoolExecutor(6, mp_context=get_context("fork"))
    try:
        return list(pool.map(function, jobs, timeout=seconds))
    except TimeoutError:
        pool.kill_workers()
        raise
    finally:
        pool.shutdown(wait=False, cancel_futures=True)


def answers(run, language="trama"):
    """{cell: the code of its last attempt}."""
    out = {}
    for line in (run / "calls.jsonl").read_text(encoding="utf-8").split("\n"):
        if line:
            call = json.loads(line)
            if call["cell"].split("/")[1].split("@")[0] == language and "result" in (call["raw"] or {}):
                out[call["cell"]] = cell.extract_code(call["raw"]["result"])
    return out


def one_answer():
    """For the runner: {source, task, typed} on the standard input, the judgement on the output."""
    given = json.loads(sys.stdin.read())
    resource.setrlimit(resource.RLIMIT_AS, (3 << 30, 3 << 30))
    sys.setrecursionlimit(20000)
    print(json.dumps(judge(given["source"], given["task"], given.get("typed", False))))
    return 0


def main(argv):
    if argv[1] == "--answer":
        return one_answer()
    run = Path(argv[1]).resolve()
    kind = json.loads((run / "run.json").read_text(encoding="utf-8")).get("set", "fixed")
    if "held-back" in kind:
        raise SystemExit("the held-back set is reported as totals only: this tool does not read it.")
    tasks = ROOT / "docs" / "eval" / "tasks" / kind
    jobs = [(name, code or "", str(tasks / f"{name.split('/')[0]}.json")) for name, code in answers(run).items()]
    judged = dict(side_by_side(work, jobs, 600))
    tally, laws = {}, {}
    print("| Answer | Verdict | Cases right | Added cases right | Note |\n|---|---|---:|---:|---|")
    for name, r in judged.items():
        tally[r["verdict"]] = tally.get(r["verdict"], 0) + 1
        for k, v in r["laws"].items():
            laws[k] = laws.get(k, 0) + v
        groups = [[c for c in r["cases"] if c["case"].startswith("added") is a] for a in (False, True)]
        right = [f"{sum(c['verdict'] == 'ok' for c in g)} of {len(g)}" if g else "–" for g in groups]
        bad = next((c for c in r["cases"] if c["verdict"] != "ok"), None)
        slow = sum(c["slow"] for c in r["cases"])
        note = r["problem"] or (f"{bad['case']}: {bad['verdict']}, {str(bad['why'])[:120]}" if bad else "") + (f" {slow} slow" if slow else "")
        print(f"| {name} | {r['verdict']} | {right[0]} | {right[1]} | {note} |")
    print("\nAnswers: " + "; ".join(f"{v} {k}" for k, v in sorted(tally.items())) + ".")
    print("Laws: " + "; ".join(f"{v} {k}" for k, v in sorted(laws.items())) + ".")
    if "--write" in argv:
        (run / "judged.json").write_text(json.dumps(judged, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
