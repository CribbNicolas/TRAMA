#!/usr/bin/env python3
"""Census stop rule: analysis script (pure Python).
Rows: dict(prompt, vendor, arm, sample, tokens, solved) ; tokens = billed output INCLUDING reasoning; solved in {0,1,None}.
Rules applied:
  AS_WRITTEN  point reading of docs/eval: ratio of totals <= 0.8 and solved rate of the translated TRAMA subset >= Rust's rate.
  CORRECTED   per vendor, paired by prompt on log tokens: GO if upper95(ratio) < 0.8 and lower95(solve diff) > -margin;
              STOP if lower95(ratio) > 0.8 or upper95(solve diff) < -margin; else INCONCLUSIVE. Verdict = what >= 2 of 3 vendors say, else INCONCLUSIVE.
usage: analysis.py pilot tokens.json | analysis.py simulate
"""
import json, math, random, statistics as st, sys
from collections import defaultdict

def tq(df, p=0.95):  # Student t quantile, Cornish-Fisher expansion (good to 3 digits for df >= 5)
    z = st.NormalDist().inv_cdf(p); g1 = (z**3 + z) / 4; g2 = (5*z**5 + 16*z**3 + 3*z) / 96
    return z + g1/df + g2/df**2

def paired_ratio(rows, a="trama", b="rust"):
    by = defaultdict(lambda: defaultdict(list))
    for r in rows: by[r["prompt"]][r["arm"]].append(math.log(r["tokens"]))
    d = [st.mean(v[a]) - st.mean(v[b]) for v in by.values() if v[a] and v[b]]
    n = len(d); m = st.mean(d); se = st.stdev(d) / math.sqrt(n); t = tq(n - 1)
    return dict(n=n, ratio=math.exp(m), lo=math.exp(m - t*se), hi=math.exp(m + t*se), sd_log=st.stdev(d))

def totals_ratio(rows, a="trama", b="rust"):
    s = defaultdict(float)
    for r in rows: s[r["arm"]] += r["tokens"]
    return s[a] / s[b]

def cost_per_solved(rows, arm):
    tok = sum(r["tokens"] for r in rows if r["arm"] == arm); ok = sum(r["solved"] or 0 for r in rows if r["arm"] == arm)
    return tok / ok if ok else float("inf")

def solve_diff(rows, a="trama", b="rust"):
    """difference of solved rates, paired by prompt where both are scored; one-sided 95% bounds (t on per-prompt differences)."""
    by = defaultdict(lambda: defaultdict(list))
    for r in rows:
        if r["solved"] is not None: by[r["prompt"]][r["arm"]].append(r["solved"])
    d = [st.mean(v[a]) - st.mean(v[b]) for v in by.values() if v[a] and v[b]]
    n = len(d); m = st.mean(d); sd = st.stdev(d) if n > 1 else 0.0
    se = max(sd / math.sqrt(n), math.sqrt(0.5 / n) / n ** 0.5 * 0 + 1e-9); t = tq(max(n - 1, 5))
    # when every difference is 0 the t interval collapses; fall back to the rule of three for the lower bound
    lo = m - t*se if sd > 0 else -3.0 / n
    hi = m + t*se if sd > 0 else 3.0 / n
    pa = st.mean(x for v in by.values() for x in v[a]) if d else float("nan")
    pb = st.mean(x for v in by.values() for x in v[b]) if d else float("nan")
    return dict(n=n, diff=m, lo=lo, hi=hi, rate_a=pa, rate_b=pb)

def vendor_verdict(rows, margin):
    r = paired_ratio(rows); s = solve_diff(rows)
    if r["hi"] < 0.8 and s["lo"] > -margin: v = "GO"
    elif r["lo"] > 0.8 or s["hi"] < -margin: v = "STOP"
    else: v = "INCONCLUSIVE"
    return v, r, s

def corrected(rows, margin=0.10):
    out = {}
    for vendor in sorted({r["vendor"] for r in rows}):
        out[vendor] = vendor_verdict([r for r in rows if r["vendor"] == vendor], margin)
    votes = [v[0] for v in out.values()]; need = 2 if len(votes) >= 3 else len(votes)
    verdict = next((x for x in ("GO", "STOP") if votes.count(x) >= need), "INCONCLUSIVE")
    return verdict, out

def as_written(rows):
    ratio = totals_ratio(rows); s = solve_diff(rows)
    return ("GO" if ratio <= 0.8 and s["rate_a"] >= s["rate_b"] else "STOP"), ratio, s

# ---------- simulation ----------
def simulate(true_ratio, p_trama, p_rust, n_prompts=60, samples=3, n_translated=20, sd_prompt=0.45, sd_sample=0.35, rng=random):
    rows = []
    base = [rng.gauss(math.log(900), 0.9) for _ in range(n_prompts)]          # prompt identity dominates (annex A 3.3)
    eff = [rng.gauss(math.log(true_ratio), sd_prompt) for _ in range(n_prompts)]
    cells = [(p, v, s) for p in range(n_prompts) for v in "ABC" for s in range(samples)]
    translated = set(rng.sample(cells, n_translated)) if n_translated else set(cells)
    for (p, v, s) in cells:
        rows.append(dict(prompt=p, vendor=v, arm="rust", sample=s, tokens=math.exp(base[p] + rng.gauss(0, sd_sample)), solved=int(rng.random() < p_rust)))
        rows.append(dict(prompt=p, vendor=v, arm="trama", sample=s, tokens=math.exp(base[p] + eff[p] + rng.gauss(0, sd_sample)),
                         solved=(int(rng.random() < p_trama) if (p, v, s) in translated else None)))
    return rows

def run_sims(n=300, seed=7):
    rng = random.Random(seed)
    print("true_ratio pT   pR   n_tr | AS_WRITTEN: GO  | CORRECTED(margin .10): GO  STOP  INCONCL | pooled CORRECTED all-vendors: GO STOP")
    for (r, pt, pr, ntr) in [(1.0, .95, .95, 20), (0.8, .95, .95, 20), (0.75, .95, .95, 20), (0.65, .95, .95, 20), (0.65, .95, .95, 0),
                             (0.65, .80, .95, 20), (0.65, .80, .95, 0), (0.75, .95, .95, 0), (1.2, .95, .95, 0)]:
        aw = cg = cs = ci = pg = ps = 0
        for _ in range(n):
            rows = simulate(r, pt, pr, n_translated=ntr, rng=rng)
            aw += as_written(rows)[0] == "GO"
            if ntr: v = "n/a"
            else:
                v = corrected(rows)[0]; pv = vendor_verdict(rows, 0.10)[0]; pg += pv == "GO"; ps += pv == "STOP"
            cg += v == "GO"; cs += v == "STOP"; ci += v == "INCONCLUSIVE"
        f = lambda x: f"{x/n:5.2f}"
        print(f"   {r:4.2f}   {pt:.2f} {pr:.2f} {ntr or 'all':>4} |          {f(aw)}  |" + (f"        (needs all scored)            |" if ntr else f"                {f(cg)} {f(cs)}   {f(ci)}  |  {f(pg)} {f(ps)}"))

def binom_tail(n, k, p): return sum(math.comb(n, i) * p**i * (1-p)**(n-i) for i in range(k, n + 1))

def budget():
    P, models, samples = 60, 7, 3
    arms_in = dict(trama_instr=839, trama_ref=839+2603, python=0, rust=0, swift=3442, roc=3442, moonbit=3442)
    per_call_fixed, out = 250, 1500
    calls = P * len(arms_in) * models * samples
    tin = sum((per_call_fixed + r) for r in arms_in.values()) * P * models * samples
    print(f"budget as planned: first-attempt calls {calls}, input {tin/1e6:.1f}M, output+reasoning at {out}/call {calls*out/1e6:.1f}M;"
          f" one repair round on 40% adds {int(calls*.4)} calls and about {(tin*.4*1.1 + calls*.4*(out+out))/1e6:.1f}M")
    Pb, mb, sb = 120, 4, 2
    arms_b = dict(trama_ref=839+2603, rust=0, rust_guided=3442, python=0)
    cb = Pb * len(arms_b) * mb * sb; tb = sum(per_call_fixed + r for r in arms_b.values()) * Pb * mb * sb
    ca = 30 * 7 * 6 * 1; ta = sum((per_call_fixed + r) for r in arms_in.values()) * 30 * 6
    print(f"corrected: phase A {ca} calls (+{ca} repair), input {ta/1e6:.1f}M, output {ca*2*out/1e6:.1f}M; phase B {cb} calls, input {tb/1e6:.1f}M, output {cb*out/1e6:.1f}M;"
          f" meaning check {24*7*3} calls")

if __name__ == "__main__":
    if sys.argv[1] == "pilot":
        tk = json.load(open(sys.argv[2]))["per_task"]
        fam = dict(sieve_count="S", apply_swaps="S", ledger="S", rpn="S", caesar="T", rle="T", parse_pairs="T", truncate="T", midpoint="A", checked_sum="A", isqrt="A", format_cents="A")
        for tokz in ("o200k", "claude_legacy"):
            rows = [dict(prompt=t, vendor="self", arm=a, sample=0, tokens=v[a][tokz], solved=1) for t, v in tk.items() for a in ("trama", "rust", "python")]
            print(f"[{tokz}] AS_WRITTEN:", as_written(rows)[0], "ratio of totals T/R %.3f" % totals_ratio(rows), " T/P %.3f" % totals_ratio(rows, "trama", "python"))
            print("   paired T/R", {k: round(v, 3) for k, v in paired_ratio(rows).items()}, " CORRECTED:", corrected(rows)[0])
            for F in "STA":
                fr = [r for r in rows if fam[r["prompt"]] == F]
                print(f"   family {F}: totals T/R {totals_ratio(fr):.2f}  T/P {totals_ratio(fr, 'trama', 'python'):.2f}")
    elif sys.argv[1] == "simulate":
        run_sims()
        print("solving clause at n=20 translated, point reading: P(TRAMA passes | truly equal at .95, Rust observed .95) = %.2f; needs 20/20 when Rust observed > .95: %.2f; P(passes | TRAMA truly .80) = %.2f"
              % (binom_tail(20, 19, .95), .95**20, binom_tail(20, 19, .80)))
        z = (1.645 + 0.842) ** 2
        for p, d in ((.95, .05), (.95, .10), (.85, .10)): print(f"non-inferiority n per arm, rate {p}, margin {d}: {math.ceil(z * 2 * p * (1-p) / d**2)}")
        for sdp, N, k in ((0.45, 60, 3), (0.45, 120, 2), (0.45, 240, 2), (0.25, 120, 2)):
            se = math.sqrt((sdp**2 + 2 * 0.35**2 / k) / N); print(f"sd_prompt {sdp} N {N} k {k}: SE(log ratio) {se:.3f}; true ratio recognised as < 0.8 with 80% power: {math.exp(math.log(.8) - 2.487*se):.2f}")
        budget()
