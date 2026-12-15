"""Round 13: what the first run of T-009 can resolve.

Simulates the 44 cells of T-009's first run (11 tasks, Python and Rust,
2 samples) from the pilot's own figures, and asks two things:
  1. how far the Rust/Python ratio moves between repeats of the same run;
  2. whether T-009's control between samples (sample 1 over sample 2,
     geometric mean over tasks, inside 0.8 to 1.25) tells a run that can
     resolve "a quarter" from one that cannot.
s_len and tau come from round 4's programs (r13_spread.py): about 0.09 and 0.40
on small tasks, 0.04 and 0.07 on the state tasks; 0.30 is an assumed upper
value for s_len. Whether a cell needs a correction is either independent per
cell or fixed per task and language: both are shown.
Standard library only; fixed seed; prints a TSV.
"""
import math, random, statistics, sys

N_TASKS, SAMPLES, REPS = 11, 2, 20000
FIRST, CORR = 1000.0, 1450.0          # T-009 pilot: output per first attempt / per correction
P_CORR = 1 / 3                        # T-009: a correction for one cell in three
Q = math.log(1.25)                    # the creator's quarter
T975 = {11: 2.228, 20: 2.093}          # Student t, n - 1 degrees of freedom

def cell(base, s_len, p, rng):
    tok = base * math.exp(rng.gauss(0, s_len))
    if rng.random() < p:
        tok += base * CORR / FIRST * math.exp(rng.gauss(0, s_len))
    return tok

def run(true_ratio, s_len, tau, corr_mode, rng, n=N_TASKS, samples=SAMPLES):
    lr, d_py, d_rs = [], [], []
    for _ in range(n):
        b_py = FIRST * math.exp(rng.gauss(0, 0.6))            # task size; cancels in the ratio
        b_rs = b_py * true_ratio * math.exp(rng.gauss(0, tau))  # task x language
        if corr_mode == "cell":
            p_py = p_rs = P_CORR
        else:  # "task": whether a task needs a correction is fixed per task and language
            p_py = 1.0 if rng.random() < P_CORR else 0.0
            p_rs = 1.0 if rng.random() < P_CORR else 0.0
        py = [cell(b_py, s_len, p_py, rng) for _ in range(samples)]
        rs = [cell(b_rs, s_len, p_rs, rng) for _ in range(samples)]
        lr.append(math.log(statistics.fmean(rs) / statistics.fmean(py)))
        d_py.append(math.log(py[0] / py[1]))
        d_rs.append(math.log(rs[0] / rs[1]))
    est = statistics.fmean(lr)
    half = T975[n] * statistics.stdev(lr) / math.sqrt(n)
    ctrl_ok = abs(statistics.fmean(d_py)) <= Q and abs(statistics.fmean(d_rs)) <= Q
    need = math.ceil((2.0 * statistics.stdev(lr) / Q) ** 2)
    return est, half, ctrl_ok, need

def main():
    rng = random.Random(13)
    print("scenario\ttrue\ts_len\ttau\tcorr\tsd_ratio_x\trange95_lo\trange95_hi\tP_ctrl_pass\tP_obs_gt_1.25\tP_half_le_q\tmedian_tasks_needed\tP_ctrl_pass_given_half_gt_q")
    k = 0
    for corr in ("cell", "task"):
        for s_len in (0.09, 0.30):
            for tau in (0.07, 0.40):
                for true in (1.0, 1.3):
                    k += 1
                    rows = [run(true, s_len, tau, corr, rng) for _ in range(REPS)]
                    ests = [r[0] for r in rows]
                    sd = statistics.stdev(ests)
                    srt = sorted(ests)
                    lo, hi = math.exp(srt[int(.025 * REPS)]), math.exp(srt[int(.975 * REPS)])
                    pc = sum(r[2] for r in rows) / REPS
                    pg = sum(r[0] > Q for r in rows) / REPS
                    ph = sum(r[1] <= Q for r in rows) / REPS
                    med = statistics.median(r[3] for r in rows)
                    bad = [r for r in rows if r[1] > Q]
                    pcb = (sum(r[2] for r in bad) / len(bad)) if bad else float("nan")
                    print(f"S{k}\t{true}\t{s_len}\t{tau}\t{corr}\t{math.exp(sd):.3f}\t{lo:.2f}\t{hi:.2f}\t{pc:.2f}\t{pg:.2f}\t{ph:.2f}\t{med:.0f}\t{pcb:.2f}")

def sizes():
    """Same cells spent on samples or on tasks: true ratio 1.0, s_len 0.09, tau 0.40 (round 4's small tasks)."""
    rng = random.Random(1313)
    print("table\tcorr\ttasks\tsamples\tcells\tsd_ratio_x\trange95_lo\trange95_hi\tP_half_le_q")
    for corr in ("cell", "task"):
        for n, s in ((11, 2), (11, 3), (20, 2)):
            rows = [run(1.0, 0.09, 0.40, corr, rng, n, s) for _ in range(REPS)]
            ests = sorted(r[0] for r in rows)
            sd = statistics.stdev(ests)
            print(f"sizes\t{corr}\t{n}\t{s}\t{2*n*s}\t{math.exp(sd):.3f}\t{math.exp(ests[int(.025*REPS)]):.2f}\t{math.exp(ests[int(.975*REPS)]):.2f}\t{sum(r[1] <= Q for r in rows)/REPS:.2f}")

if __name__ == "__main__":
    main()
    print()
    sizes()
