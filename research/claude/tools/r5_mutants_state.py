#!/usr/bin/env python3
"""Mutation test of exercism's canonical data, through the round-4 state programs. For each of the five tasks, every
single-point mutant of one sample's Python (as in r5_mutants.py) is run on every canonical case (scored as
r4_judge_ops.py scores) and on random operation sequences. A mutant that passes all canonical cases and disagrees with
the original on some sequence is a wrong program the canonical data would call solved.
Usage: r5_mutants_state.py EXERCISES_DIR SAMPLE_PY_DIR SEED N"""
import json, os, random, sys, types, pathlib, signal
here = pathlib.Path(__file__).parent
g = {}; exec((here / "r5_mutants.py").read_text().split("class TO")[0].split("P = {p")[0], g)
exec("CMP = " + (here / "r5_mutants.py").read_text().split("CMP = ")[1].split("def mutants")[0], g)
exec("def mutants" + (here / "r5_mutants.py").read_text().split("def mutants")[1].split("class TO")[0], g)
mutants = g["mutants"]
exdir, pydir, seed, N = sys.argv[1], pathlib.Path(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
def cases(cs):
    for c in cs:
        if "cases" in c: yield from cases(c["cases"])
        else: yield c
def enc(v):
    if isinstance(v, dict) and "error" in v: return "error"
    if isinstance(v, list): return "[" + ",".join(str(x) for x in v) + "]"
    return str(v)
TASKS = {"simple-linked-list": ("simple_linked_list", {"toList": "to_list"}), "linked-list": ("linked_list", {}),
         "circular-buffer": ("circular_buffer", {}),
         "split-second-stopwatch": ("stopwatch", {"advanceTime": "advance", "currentLap": "current_lap", "previousLaps": "previous_laps"}),
         "bank-account": ("bank_account", {})}
def canon(ex, task, ren):
    out = []
    for c in cases(json.load(open(os.path.join(exdir, ex, "canonical-data.json")))["cases"]):
        raw = c["input"].get("operations") or c["input"].get("commands")
        if any(o.get("operation") == "concurrent" for o in raw): continue
        ops, want = [], []
        for o in raw:
            name = o.get("operation") or o.get("command")
            if name == "new": continue
            arg = o.get("value", o.get("item", o.get("amount", o.get("by", ""))))
            if arg == "" and task != "stopwatch": arg = 0
            ops.append((ren.get(name, name), arg))
            want.append(enc(o["expected"]) if "expected" in o else "error" if o.get("should_succeed") is False else None)
        if task == "bank_account": want[-1] = enc(c["expected"])
        args = (c["input"]["capacity"], ops) if task == "circular_buffer" else (c["input"].get("initialValues", []), ops) if task == "simple_linked_list" else (ops,)
        out.append((args, want))
    return out
R = random.Random(seed)
OPS = {"simple_linked_list": ["push", "pop", "peek", "count", "to_list", "reverse"], "linked_list": ["push", "pop", "unshift", "shift", "delete", "count"],
       "circular_buffer": ["write", "overwrite", "read", "clear"], "stopwatch": ["start", "stop", "lap", "reset", "advance", "state", "current_lap", "previous_laps", "total"],
       "bank_account": ["open", "close", "deposit", "withdraw", "balance"]}
def gen(task):
    ops = []
    if task == "bank_account" and R.random() < 0.7: ops.append(("open", 0))
    for _ in range(R.randint(0, 14)):
        o = R.choice(OPS[task])
        if task == "stopwatch": ops.append((o, "%02d:%02d:%02d" % (R.randint(0, 3), R.randint(0, 59), R.randint(0, 59)) if o == "advance" else ""))
        elif o in ("push", "unshift", "delete", "write", "overwrite"): ops.append((o, R.randint(-3, 9)))
        elif o in ("deposit", "withdraw"): ops.append((o, R.choice([0, -1, 1, 5, 50, 100, R.randint(1, 300)])))
        else: ops.append((o, 0))
    if task == "circular_buffer": return (R.choice([1, 2, 3, 5]), ops)
    if task == "simple_linked_list": return ([R.randint(-3, 9) for _ in range(R.randint(0, 4))], ops)
    return (ops,)
class TO(Exception): pass
def alarm(*_): raise TO()
signal.signal(signal.SIGALRM, alarm)
def go(run, args):
    signal.alarm(2)
    try: return run(*args)
    except TO: return "TIMEOUT"
    except Exception as e: return "EXC:" + type(e).__name__
    finally: signal.alarm(0)
summary = {"mutants": 0, "fail_canonical": 0, "pass_canonical_agree": 0, "pass_canonical_disagree": 0}
for ex, (task, ren) in TASKS.items():
    src = (pydir / f"{task}.py").read_text()
    m0 = types.ModuleType(task); exec(src, m0.__dict__)
    C = canon(ex, task, ren); X = [gen(task) for _ in range(N)]
    base = [go(m0.run, a) for a in X]
    for name, msrc in mutants(src):
        summary["mutants"] += 1
        m = types.ModuleType(task)
        try: exec(msrc, m.__dict__)
        except Exception: summary["fail_canonical"] += 1; continue
        ok = True
        for args, want in C:
            got = go(m.run, args)
            if not isinstance(got, list) or len(got) != len(want) or any(w is not None and w != x for w, x in zip(want, got)): ok = False; break
        if not ok: summary["fail_canonical"] += 1; continue
        bad = [(a, b, go(m.run, a)) for a, b in zip(X, base)]
        bad = [t for t in bad if t[1] != t[2]]
        if bad:
            summary["pass_canonical_disagree"] += 1
            a, b, r = min(bad, key=lambda t: len(json.dumps(t[0])))
            print(f"{task} {name}: passes all {len(C)} canonical cases, wrong on {len(bad)} of {N} sequences; e.g. {json.dumps(a)[:160]} -> {json.dumps(r)[:120]} (original {json.dumps(b)[:120]})")
        else: summary["pass_canonical_agree"] += 1
print(json.dumps(summary))
