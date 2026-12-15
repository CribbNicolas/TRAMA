#!/usr/bin/env python3
"""Walk exercism problem-specifications: eligibility as T-008 states it, and which exercises are a list of operations.
Usage: exercism_ops.py EXERCISES_DIR"""
import json, os, sys
root = sys.argv[1]
def cases(cs):
    for c in cs:
        if "cases" in c:
            yield from cases(c["cases"])
        else:
            yield c
rows = []
for ex in sorted(os.listdir(root)):
    p = os.path.join(root, ex)
    cd = os.path.join(p, "canonical-data.json")
    if not os.path.exists(cd):
        continue
    dep = os.path.exists(os.path.join(p, ".deprecated"))
    d = json.load(open(cd))
    cs = list(cases(d.get("cases", [])))
    props = sorted({c.get("property") for c in cs})
    opkeys = set()
    nops = 0
    for c in cs:
        inp = c.get("input", {}) or {}
        for k, v in inp.items():
            if isinstance(v, list) and v and isinstance(v[0], dict) and any(x in v[0] for x in ("operation", "op", "command", "method")):
                opkeys.add(k)
                for o in v:
                    nops += 1
    rows.append(dict(ex=ex, dep=dep, ncases=len(cs), props=props, opkeys=sorted(opkeys), nops=nops))
withdata = [r for r in rows if not r["dep"]]
one = [r for r in withdata if len(r["props"]) == 1]
elig = [r for r in one if r["ncases"] >= 8]
print("with data", len(rows), "not deprecated", len(withdata), "one property", len(one), "eligible", len(elig))
print("\nOPERATION LISTS (not deprecated):")
for r in withdata:
    if r["opkeys"]:
        print(f'  {r["ex"]:24} props={r["props"]} cases={r["ncases"]} ops={r["nops"]} eligible={r in elig}')
print("\nMORE THAN ONE PROPERTY (not deprecated):")
for r in withdata:
    if len(r["props"]) > 1:
        print(f'  {r["ex"]:24} {r["props"]}')
