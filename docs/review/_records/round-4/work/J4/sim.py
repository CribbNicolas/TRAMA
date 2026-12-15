"""Simulation of the decision rule of docs/eval/README.md (reviewer J4, round 4).

Variances are anchored on Wu, Anderson, Guha (arXiv 2607.22807v2): per model, a
mixed model on log(output tokens) with a random intercept per problem, 100
problems, one run per cell.  Their 95% CIs give the SE of a language contrast:
  Sonnet 4.6  Rust 1.16 [1.07,1.26]  -> SE 0.041 -> residual sd 0.29, ICC 0.97
  GPT-5.5     Rust 1.36 [1.24,1.49]  -> SE 0.047 -> residual sd 0.33, ICC 0.94
  GLM-5.2     Rust 1.57 [1.28,1.93]  -> SE 0.105 -> residual sd 0.74, ICC 0.73
between-problem sd = residual * sqrt(ICC/(1-ICC))  -> 1.7, 1.3, 1.2.

Model per vendor, task t, arm a, run r:
  log cost = b_t + delta_a + i_{t,a} + e_{t,a,r}     (+ a penalty when the run fails)
  b_t ~ N(0, sd_task);  i ~ N(0, 0.6*sd_res);  e ~ N(0, 0.8*sd_res)
  solved ~ Bernoulli(logistic(alpha_a + u_t)), u_t ~ N(0, 1.5)
  failed runs cost exp(1.0) times more (they run to the limit), capped at cap.
  model time = cost * exp(N(0, 0.15)) with the same true ratio.
  speed: per-task log run-time ratio TRAMA/target ~ N(log s, 0.5), on tasks both solved.
Rule (per vendor), as written in docs/eval "The decision rule":
  unit       = sum of cost over all runs / number of solved runs
  pillars    = UB(token ratio vs target) < 0.8 and UB(time ratio vs target) < 1.0
               and success diff >= -5 points and median speed ratio <= 1.25
  gate       = for some baseline: est token ratio <= 1, est time ratio <= 1, success diff >= -5
  stop       = for both baselines: token ratio >= 1.3 or time ratio >= 1.3 or success diff <= -10
  overall    = 2 of 3 vendors; precedence pillars > gate > stop > between.
UB is the 97.5th percentile of a bootstrap over tasks (the plan does not state the level).
"""
import sys
import numpy as np

rng = np.random.default_rng(20261214)
ARMS = ("trama", "target", "python")


def logistic(x):
    return 1.0 / (1.0 + np.exp(-x))


def alpha_for(p_mean, sd_u=1.5):
    # find alpha such that E[logistic(alpha+u)] = p_mean
    u = np.random.default_rng(1).normal(0, sd_u, 20000)
    lo, hi = -10.0, 10.0
    for _ in range(50):
        mid = (lo + hi) / 2
        if logistic(mid + u).mean() < p_mean:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def one_vendor(n, R, eff, sd_res, sd_task, B=300, cap_log=4.0):
    """Returns dict of point estimates and bounds for one vendor."""
    b = rng.normal(0, sd_task, n)
    u = rng.normal(0, 1.5, n)
    delta = {"trama": 0.0, "target": -np.log(eff["rT"]), "python": -np.log(eff["rP"])}
    p_base = eff.get("p_base", 0.93)
    alpha = {
        "trama": alpha_for(min(0.999, max(0.01, p_base + eff["d"]))),
        "target": alpha_for(p_base),
        "python": alpha_for(p_base),
    }
    cost, tim, ok = {}, {}, {}
    for a in ARMS:
        inter = rng.normal(0, 0.6 * sd_res, n)[:, None]
        e = rng.normal(0, 0.8 * sd_res, (n, R))
        solved = rng.random((n, R)) < logistic(alpha[a] + u)[:, None]
        lc = b[:, None] + delta[a] + inter + e + np.where(solved, 0.0, 1.0)
        lc = np.minimum(lc, cap_log + delta[a] * 0)  # same cap for every arm
        cost[a] = np.exp(lc)
        tim[a] = cost[a] * np.exp(rng.normal(0, 0.15, (n, R)))
        ok[a] = solved
    # speed of result, TRAMA / target, on tasks solved by both (first run)
    sp = np.exp(rng.normal(np.log(eff["s"]), 0.5, n))
    both = ok["trama"][:, 0] & ok["target"][:, 0]

    def unit(x, s, idx):
        return x[idx].sum() / max(1, s[idx].sum())

    idx0 = np.arange(n)
    est = {}
    boot = rng.integers(0, n, (B, n))
    for base in ("target", "python"):
        for name, x in (("tok", cost), ("time", tim)):
            point = unit(x["trama"], ok["trama"], idx0) / unit(x[base], ok[base], idx0)
            # vectorised bootstrap over tasks
            st = x["trama"].sum(1)[boot].sum(1) / np.maximum(1, ok["trama"].sum(1)[boot].sum(1))
            sb = x[base].sum(1)[boot].sum(1) / np.maximum(1, ok[base].sum(1)[boot].sum(1))
            r = st / sb
            est[(name, base)] = (point, np.percentile(r, 2.5), np.percentile(r, 97.5))
        est[("succ", base)] = 100 * (ok["trama"].mean() - ok[base].mean())
        # geometric-mean (paired log) estimator, for comparison of interval width
        d = np.log(cost["trama"]).mean(1) - np.log(cost[base]).mean(1)
        se = d.std(ddof=1) / np.sqrt(n)
        est[("geo", base)] = (np.exp(d.mean()), np.exp(d.mean() - 1.96 * se), np.exp(d.mean() + 1.96 * se))
    est["speed"] = np.median(sp[both]) if both.any() else np.inf
    return est


def classify(est):
    tokT, timT = est[("tok", "target")], est[("time", "target")]
    pill = (tokT[2] < 0.8 and timT[2] < 1.0 and est[("succ", "target")] >= -5 and est["speed"] <= 1.25)
    pill_geo = (est[("geo", "target")][2] < 0.8 and est[("succ", "target")] >= -5 and est["speed"] <= 1.25)
    gate = any(
        est[("tok", b)][0] <= 1.0 and est[("time", b)][0] <= 1.0 and est[("succ", b)] >= -5
        for b in ("target", "python")
    )
    stop = all(
        est[("tok", b)][0] >= 1.3 or est[("time", b)][0] >= 1.3 or est[("succ", b)] <= -10
        for b in ("target", "python")
    )
    return pill, gate, stop, pill_geo


def run(n, R, eff, vendors, sims=300):
    out = dict(pillars=0, gate=0, stop=0, between=0, pillars_geo=0)
    width_sum, width_geo = [], []
    for _ in range(sims):
        res = []
        for sd_res, sd_task in vendors:
            est = one_vendor(n, R, eff, sd_res, sd_task)
            res.append(classify(est))
            t = est[("tok", "target")]
            g = est[("geo", "target")]
            width_sum.append(t[2] / t[1])
            width_geo.append(g[2] / g[1])
        p = sum(r[0] for r in res) >= 2
        g = sum(r[1] for r in res) >= 2
        s = sum(r[2] for r in res) >= 2
        out["pillars_geo"] += sum(r[3] for r in res) >= 2
        if p:
            out["pillars"] += 1
        elif g:
            out["gate"] += 1
        elif s:
            out["stop"] += 1
        else:
            out["between"] += 1
    for k in out:
        out[k] = round(100 * out[k] / sims)
    out["ci_ratio_sum"] = round(float(np.median(width_sum)), 2)   # UB/LB of the ratio-of-sums interval
    out["ci_ratio_geo"] = round(float(np.median(width_geo)), 2)
    return out


SCEN = {
    # rT: true token (and time) ratio TRAMA/target; rP: TRAMA/Python; d: success diff; s: run-time ratio
    "A equal to both (A/A)":            dict(rT=1.00, rP=1.00, d=0.00, s=1.00),
    "B project's own prior":            dict(rT=1.08, rP=1.40, d=-0.03, s=1.10),
    "C as cheap as Python, Rust=1.3x":  dict(rT=0.77, rP=1.00, d=0.00, s=1.10),
    "D target threshold exactly 0.80":  dict(rT=0.80, rP=1.04, d=0.00, s=1.10),
    "E strong win 0.65":                dict(rT=0.65, rP=0.85, d=0.00, s=1.10),
    "F very strong win 0.50":           dict(rT=0.50, rP=0.65, d=0.00, s=1.10),
    "G strong win, success -5 pts":     dict(rT=0.65, rP=0.85, d=-0.05, s=1.10),
    "H strong win, speed 1.25x":        dict(rT=0.65, rP=0.85, d=0.00, s=1.25),
    "I bad 1.3x target, -10 pts":       dict(rT=1.30, rP=1.70, d=-0.10, s=1.30),
    "J worse than both by 15%":         dict(rT=1.15, rP=1.50, d=-0.05, s=1.10),
}
VEND = {
    "frontier (Sonnet/GPT-like)": [(0.29, 1.7), (0.33, 1.3), (0.50, 1.3)],
    "noisy (GLM-like)":           [(0.50, 1.3), (0.74, 1.2), (0.74, 1.2)],
}

if __name__ == "__main__":
    sims = int(sys.argv[1]) if len(sys.argv) > 1 else 300
    for vname, vend in VEND.items():
        print(f"\n=== vendors: {vname} ===")
        for n, R in ((20, 3), (100, 1), (100, 3), (300, 1), (600, 1)):
            print(f"\n-- n={n} tasks, R={R} runs per cell --")
            print(f"{'scenario':34s} pill gate betw stop | pill(geo) | CI ratio sum/geo")
            for sname, eff in SCEN.items():
                o = run(n, R, eff, vend, sims)
                print(f"{sname:34s} {o['pillars']:4d} {o['gate']:4d} {o['between']:4d} {o['stop']:4d} |"
                      f" {o['pillars_geo']:6d}    | {o['ci_ratio_sum']:.2f} / {o['ci_ratio_geo']:.2f}")
