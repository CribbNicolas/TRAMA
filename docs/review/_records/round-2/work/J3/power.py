import numpy as np, sys
rng = np.random.default_rng(7)
def sim(n, ratio, dsucc, s_e, s_int, reps=1, V=3, sims=1500, base=0.80, s_u=0.8, B=0):
    out = dict(cont_cost=0, cont_succ=0, cont_both=0, cont2of3=0, stop2of3=0, stop_v=0, hw_cost=0.0, hw_succ=0.0, cost2=0, succ2=0)
    from scipy.stats import norm, t as tdist
    a0 = norm.ppf(base)
    for _ in range(sims):
        u = rng.normal(0, 1, n)                       # shared task difficulty
        nv_cont = 0; nv_stop = 0; nc=0; ns=0
        for v in range(V):
            lc = {}; sc = {}
            for arm in (0, 1):
                inter = rng.normal(0, s_int, n)
                e = rng.normal(0, s_e, (reps, n))
                lc[arm] = (s_u*u + inter + e + (np.log(ratio) if arm else 0))
                # success: probit with task difficulty + task-x-arm noise
                p = norm.cdf((a0*np.sqrt(1+0.8**2+0.5**2) if False else 0) + 0)  # placeholder
                lat = -0.8*u + rng.normal(0, 0.5, n)
                thr = norm.ppf(1-(base + (dsucc if arm else 0)))*np.sqrt(0.8**2+0.5**2+1)
                sc[arm] = ((lat + rng.normal(0, 1, (reps, n))) > thr).astype(float)
            # cost: paired difference of task-mean log cost (geometric-mean ratio)
            d = lc[1].mean(0) - lc[0].mean(0)
            se = d.std(ddof=1)/np.sqrt(n); tc = tdist.ppf(0.975, n-1)
            up = d.mean() + tc*se
            # success: paired difference of task-mean success
            ds = sc[1].mean(0) - sc[0].mean(0)
            ses = ds.std(ddof=1)/np.sqrt(n)
            lo = ds.mean() - tc*ses
            c_ok = up <= 0; s_ok = lo >= -0.05
            out['cont_cost'] += c_ok; out['cont_succ'] += s_ok; out['cont_both'] += (c_ok and s_ok)
            out['hw_cost'] += tc*se; out['hw_succ'] += tc*ses
            nv_cont += (c_ok and s_ok); nc += c_ok; ns += s_ok
            # stop rule on point estimates; cost ratio as ratio of totals per solved (docs' metric)
            C1 = np.exp(lc[1]).sum()/max(sc[1].sum(),1); C0 = np.exp(lc[0]).sum()/max(sc[0].sum(),1)
            st = (C1/C0 >= 1.3) or (ds.mean() <= -0.10)
            nv_stop += st; out['stop_v'] += st
        out['cont2of3'] += nv_cont >= 2; out['stop2of3'] += nv_stop >= 2
        out['cost2'] += nc>=2; out['succ2'] += ns>=2
    k = sims*V
    return (out['cont_cost']/k, out['cont_succ']/k, out['cont_both']/k, out['cont2of3']/sims, out['stop_v']/k, out['stop2of3']/sims, np.exp(out['hw_cost']/k), 100*out['hw_succ']/k)
print("n reps ratio dsucc s_e s_int | P(cost ok) P(succ ok) P(both) P(continue 2of3) | P(stop/vendor) P(stop 2of3) | CI factor cost, halfwidth succ pts")
grid = []
for (s_e, s_int) in ((0.35,0.25),(0.5,0.4)):
    for n in (50,100,200,300,500):
        for ratio, ds in ((1.0,0.0),(0.9,0.0),(0.8,0.0),(0.7,0.0),(1.15,-0.03),(1.3,-0.05)):
            if n in (200,500) and ratio in (0.7,1.3): continue
            r = sim(n, ratio, ds, s_e, s_int, sims=600)
            print(n,1,ratio,ds,s_e,s_int,"|", " ".join(f"{x:.2f}" for x in r[:4]),"|"," ".join(f"{x:.2f}" for x in r[4:6]),"|",f"x{r[6]:.3f} +-{r[7]:.1f}")
print("with 3 reps per cell")
for (s_e, s_int) in ((0.35,0.25),(0.5,0.4)):
    for n in (100,300):
        for ratio, ds in ((1.0,0.0),(0.9,0.0),(0.8,0.0)):
            r = sim(n, ratio, ds, s_e, s_int, reps=3, sims=600)
            print(n,3,ratio,ds,s_e,s_int,"|", " ".join(f"{x:.2f}" for x in r[:4]),"|"," ".join(f"{x:.2f}" for x in r[4:6]),"|",f"x{r[6]:.3f} +-{r[7]:.1f}")
