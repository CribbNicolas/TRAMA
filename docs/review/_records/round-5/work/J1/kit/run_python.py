# Runs the Python arm against the hidden vectors. Usage: run_python.py prompts.json attempts.py
import json, sys, importlib.util
P = [p for p in json.load(open(sys.argv[1])) if p["pilot"]]
spec = importlib.util.spec_from_file_location("sol", sys.argv[2]); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
def run(t, a):
    if t == "apply_swaps": return m.apply_swaps(a[0], [tuple(x) for x in a[1]])
    if t == "ledger":
        r = m.ledger([m.Account(*x) for x in a[0]], [m.Transfer(*x) for x in a[1]]); return [[x.name, x.cents] for x in r]
    if t == "rpn":
        try: return {"ok": m.rpn(a[0])}
        except ValueError: return "error"
    if t == "parse_pairs": return [list(x) for x in m.parse_pairs(a[0])]
    if t == "checked_sum":
        r = m.checked_sum(a[0]); return "overflow" if r is None else {"ok": r}
    return getattr(m, t)(*a)
for p in P:
    bad = []
    for k, c in enumerate(p["cases"]):
        try: ok = run(p["id"], c["args"]) == c["expect"]
        except Exception as e: ok = False
        if not ok: bad.append(k)
    print(p["id"], len(p["cases"]) - len(bad), len(p["cases"]), bad, sep="\t")
