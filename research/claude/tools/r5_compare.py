#!/usr/bin/env python3
"""Compare implementations case by case. Usage: compare.py CASES_JSON NAME=RESULTS_JSON... Prints, per prompt, the cases
where not all implementations agree, and the count of panics, exceptions and timeouts per implementation."""
import json, sys
C = json.load(open(sys.argv[1]))
impls = [(a.split("=", 1)[0], json.load(open(a.split("=", 1)[1]))) for a in sys.argv[2:]]
total = 0
for t in C:
    dis = []
    for k, a in enumerate(C[t]):
        rs = [r[t][k] for _, r in impls]
        if any(x != rs[0] for x in rs): dis.append((a, rs))
    bad = {n: sum(1 for x in r[t] if isinstance(x, str) and (x in ("PANIC", "TIMEOUT") or x.startswith("EXC:"))) for n, r in impls}
    bad = {n: c for n, c in bad.items() if c}
    if dis or bad:
        total += len(dis)
        print(f"{t}: {len(dis)} of {len(C[t])} cases disagree; failures {bad}")
        for a, rs in dis[:3]:
            print("   in ", json.dumps(a, ensure_ascii=False)[:150])
            print("   out", json.dumps(dict(zip([n for n, _ in impls], rs)), ensure_ascii=False)[:300])
print("cases with disagreement:", total, "of", sum(map(len, C.values())))
