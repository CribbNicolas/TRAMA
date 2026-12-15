#!/usr/bin/env python3
"""Judge one sample's Python solutions on the census kit's hidden vectors, all 24 prompts.
Usage: judge_py.py PROMPTS_JSON SAMPLE_PY_DIR   (runs each file in its own module)"""
import importlib.util, json, sys, pathlib, dataclasses
P = json.load(open(sys.argv[1]))
d = pathlib.Path(sys.argv[2])

def norm(x):
    if isinstance(x, tuple): return [norm(y) for y in x]
    if isinstance(x, list): return [norm(y) for y in x]
    return x

def run(m, t, a):
    if t == "apply_swaps": return m.apply_swaps(a[0], [tuple(x) for x in a[1]])
    if t == "ledger":
        try: accs = [m.Account(*x) for x in a[0]]; trs = [m.Transfer(*x) for x in a[1]]
        except TypeError: accs = [m.Account(name=x[0], cents=x[1]) for x in a[0]]; trs = [m.Transfer(x[0], x[1], x[2]) for x in a[1]]
        return [[x.name, x.cents] for x in m.ledger(accs, trs)]
    if t == "rpn":
        try: r = m.rpn(a[0])
        except (ValueError, ArithmeticError, IndexError) : return "error"
        return "error" if r is None else {"ok": r}
    if t == "checked_sum":
        try: r = m.checked_sum(a[0])
        except OverflowError: return "overflow"
        return "overflow" if r is None else {"ok": r}
    return norm(getattr(m, t)(*a))

tot_ok = tot = 0
for p in P:
    f = d / f"{p['id']}.py"
    spec = importlib.util.spec_from_file_location(p["id"], f); m = importlib.util.module_from_spec(spec)
    sys.modules[p["id"]] = m; spec.loader.exec_module(m)
    bad = []
    for k, c in enumerate(p["cases"]):
        try: ok = run(m, p["id"], c["args"]) == c["expect"]
        except Exception as e: ok = False; err = repr(e)[:60]
        if not ok: bad.append(k)
    tot += len(p["cases"]); tot_ok += len(p["cases"]) - len(bad)
    if bad: print(p["id"], f"{len(p['cases'])-len(bad)}/{len(p['cases'])}", "failing", bad)
print("cases passed", tot_ok, "of", tot)
