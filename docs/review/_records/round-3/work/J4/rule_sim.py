#!/usr/bin/env python3
"""What the decision rule of docs/eval does under known true effects (J4 review).
Design of step 4: 100 tasks x 2 arms x 3 vendors x 9 repetitions = 5,400 runs (= 270M tokens at 50k per run).
log cost = task + arm*delta + task-by-arm (sd s_ta) + run noise (sd s_w). Success: Bernoulli(p_task + d)."""
import math, random, statistics as st, sys
random.seed(7)
T, R, V = 100, 9, 3
def vendor(delta, s_w, s_ta, d_succ):
    dc, ds = [], []
    for _ in range(T):
        u = random.gauss(0, s_ta)
        a = st.fmean(random.gauss(delta + u, s_w) for _ in range(R))
        b = st.fmean(random.gauss(0, s_w) for _ in range(R))
        dc.append(a - b)
        p = random.betavariate(4, 1)
        pa = min(1, max(0, p + d_succ + random.gauss(0, 0.05)))
        ds.append(sum(random.random() < pa for _ in range(R)) / R - sum(random.random() < p for _ in range(R)) / R)
    m, se = st.fmean(dc), st.stdev(dc) / math.sqrt(T)
    ms, ses = st.fmean(ds), st.stdev(ds) / math.sqrt(T)
    cont = m <= 0 and m + 1.98 * se < math.log(1.3) and ms >= -0.05 and ms - 1.98 * ses > -0.10
    stop = m >= math.log(1.3) or ms <= -0.10
    return cont, stop, se, ses
def decide(delta, s_w, s_ta, d):
    res = [vendor(delta, s_w, s_ta, d) for _ in range(V)]
    if sum(r[0] for r in res) >= 2: return "continue"
    if sum(r[1] for r in res) >= 2: return "stop"
    return "between"
def run(ratio, s_w=0.6, s_ta=0.25, d=0.0, n=400):
    out = {"continue": 0, "stop": 0, "between": 0}; final = {"continue": 0, "stop": 0}
    for _ in range(n):
        r = decide(math.log(ratio), s_w, s_ta, d); out[r] += 1
        if r == "between": r = decide(math.log(ratio), s_w, s_ta, d); r = "stop" if r != "continue" else r   # a second "between" counts as stop
        final[r] += 1
    return out, final
c, s, se, ses = vendor(0, .6, .25, 0)
print(f"per-vendor standard error: log cost ratio {se:.3f} (95% interval about x{math.exp(-1.98*se):.2f}..x{math.exp(1.98*se):.2f}); success difference {ses*100:.1f} points")
print("true ratio | first run: continue / between / stop | after the one repeat: continue / stop")
for ratio in (0.90, 0.95, 1.00, 1.03, 1.05, 1.10, 1.20, 1.30):
    o, f = run(ratio); n = sum(o.values())
    print(f"   {ratio:.2f}    |   {o['continue']/n:5.0%} / {o['between']/n:5.0%} / {o['stop']/n:5.0%}          |   {f['continue']/n:5.0%} / {f['stop']/n:5.0%}")
print("same, true ratio 1.00, true success difference -3 points:")
o, f = run(1.0, d=-0.03); n = sum(o.values()); print(f"   first run continue {o['continue']/n:.0%}; final continue {f['continue']/n:.0%}, stop {f['stop']/n:.0%}")
