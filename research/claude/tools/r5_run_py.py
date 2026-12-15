#!/usr/bin/env python3
"""Run one sample's Python solutions on generated cases; print JSON {prompt: [result...]}.
Usage: run_py.py CASES_JSON SAMPLE_PY_DIR. A raised exception is recorded as "EXC:<type>" (except where the
prompt encodes failure as a value: rpn -> "error", checked_sum -> "overflow")."""
import importlib.util, json, sys, pathlib, signal
C = json.load(open(sys.argv[1])); d = pathlib.Path(sys.argv[2])
def norm(x):
    if isinstance(x, (tuple, list)): return [norm(y) for y in x]
    return x
def call(m, t, a):
    if t == "apply_swaps": return m.apply_swaps(a[0], [tuple(x) for x in a[1]])
    if t == "ledger":
        try: accs = [m.Account(*x) for x in a[0]]; trs = [m.Transfer(*x) for x in a[1]]
        except TypeError: accs = [m.Account(name=x[0], cents=x[1]) for x in a[0]]; trs = [m.Transfer(x[0], x[1], x[2]) for x in a[1]]
        return [[x.name, x.cents] for x in m.ledger(accs, trs)]
    if t == "rpn":
        try: r = m.rpn(a[0])
        except (ValueError, ArithmeticError, IndexError): return "error"
        return "error" if r is None else {"ok": r}
    if t == "checked_sum":
        try: r = m.checked_sum(a[0])
        except OverflowError: return "overflow"
        return "overflow" if r is None else {"ok": r}
    return norm(getattr(m, t)(*a))
class TO(Exception): pass
def alarm(*_): raise TO()
signal.signal(signal.SIGALRM, alarm)
out = {}
for t, cases in C.items():
    spec = importlib.util.spec_from_file_location(t, d / f"{t}.py"); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    res = []
    for a in cases:
        signal.alarm(5)
        try: r = call(m, t, json.loads(json.dumps(a)))
        except TO: r = "TIMEOUT"
        except Exception as e: r = "EXC:" + type(e).__name__
        finally: signal.alarm(0)
        res.append(r)
    out[t] = res
print(json.dumps(out, ensure_ascii=False))
