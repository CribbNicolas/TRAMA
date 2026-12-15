"""Round 13: run-to-run and task-by-language spread in round 4's programs.

Reads lengths.tsv (from r13_lengths.mjs): o200k tokens of first-attempt programs
by Opus 5.5, three samples per task and language. Estimates
  s_len: sd of log tokens between samples of one task and language (pooled);
  tau:   sd across tasks of the log Rust/Python ratio, net of sampling.
Program length only: no prose, no corrections. Prints a TSV.
"""
import math, statistics, sys
from collections import defaultdict

rows = [l.rstrip("\n").split("\t") for l in open(sys.argv[1])][1:]
tok = defaultdict(dict)
for st, task, lang, smp, n in rows:
    tok[(st, task, lang)][smp] = int(n)

def stats(sets):
    keys = sorted({(st, t) for (st, t, _l) in tok if st in sets})
    within = []
    lr = []
    for st, t in keys:
        means = {}
        for lang in ("py", "rs"):
            xs = [math.log(v) for v in tok[(st, t, lang)].values()]
            m = statistics.fmean(xs)
            within += [(x - m) ** 2 for x in xs]
            means[lang] = m
        lr.append(means["rs"] - means["py"])
    k = 3
    s2 = sum(within) / (len(keys) * 2 * (k - 1))
    var_lr = statistics.variance(lr)
    tau2 = max(0.0, var_lr - 2 * s2 / k)
    n = len(keys)
    gm = math.exp(statistics.fmean(lr))
    return n, math.sqrt(s2), math.sqrt(var_lr), math.sqrt(tau2), gm, lr

print("sets\ttasks\ts_len\tsd_log_ratio\ttau\tgeo_mean_rs_over_py\tmin_ratio\tmax_ratio")
for name, sets in (("kit", {"kit"}), ("state", {"state"}), ("both", {"kit", "state"})):
    n, s, sd, tau, gm, lr = stats(sets)
    print(f"{name}\t{n}\t{s:.3f}\t{sd:.3f}\t{tau:.3f}\t{gm:.3f}\t{math.exp(min(lr)):.2f}\t{math.exp(max(lr)):.2f}")
