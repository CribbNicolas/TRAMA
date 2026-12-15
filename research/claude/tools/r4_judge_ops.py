#!/usr/bin/env python3
"""Judge the five state programs (Python) on every case of exercism's canonical data at a given checkout.
Usage: judge_ops.py EXERCISES_DIR SAMPLE_PY_DIR. Only positions the data constrains are compared:
an operation with `expected` (a value or an error object), `should_succeed: false` (must be "error"),
and for bank-account the last operation's result. The `concurrent` cases of bank-account are skipped."""
import importlib.util, json, os, sys
exdir, pydir = sys.argv[1], sys.argv[2]
def cases(cs):
    for c in cs:
        if "cases" in c: yield from cases(c["cases"])
        else: yield c
def load(name):
    spec = importlib.util.spec_from_file_location(name, os.path.join(pydir, name + ".py"))
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m.run
def enc(v):
    if isinstance(v, dict) and "error" in v: return "error"
    if isinstance(v, list): return "[" + ",".join(str(x) for x in v) + "]"
    return str(v)
TASKS = {"simple-linked-list": ("simple_linked_list", {"toList": "to_list"}),
         "linked-list": ("linked_list", {}), "circular-buffer": ("circular_buffer", {}),
         "split-second-stopwatch": ("stopwatch", {"advanceTime": "advance", "currentLap": "current_lap", "previousLaps": "previous_laps"}),
         "bank-account": ("bank_account", {})}
total = passed = 0
fails = []
for ex, (task, ren) in TASKS.items():
    run = load(task)
    for c in cases(json.load(open(os.path.join(exdir, ex, "canonical-data.json")))["cases"]):
        raw = c["input"].get("operations") or c["input"].get("commands")
        if any(o.get("operation") == "concurrent" for o in raw): continue
        ops, want = [], []
        for o in raw:
            name = o.get("operation") or o.get("command")
            if name == "new": continue
            name = ren.get(name, name)
            arg = o.get("value", o.get("item", o.get("amount", o.get("by", ""))))
            if arg == "" and task != "stopwatch": arg = 0
            ops.append((name, arg))
            if "expected" in o: want.append(enc(o["expected"]))
            elif o.get("should_succeed") is False: want.append("error")
            else: want.append(None)
        if task == "bank_account": want[-1] = enc(c["expected"])
        args = (c["input"]["capacity"], ops) if task == "circular_buffer" else \
               (c["input"].get("initialValues", []), ops) if task == "simple_linked_list" else (ops,)
        total += 1
        try:
            got = run(*args)
            ok = len(got) == len(ops) and all(w is None or w == g for w, g in zip(want, got))
        except Exception as e:
            got, ok = repr(e), False
        passed += ok
        if not ok: fails.append((task, c["description"], got, want))
print(json.dumps({"cases": total, "passed": passed}))
for f in fails: print("FAIL", f)
