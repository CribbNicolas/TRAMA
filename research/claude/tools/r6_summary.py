#!/usr/bin/env python3
"""Round 6: summary of r6_edits.py (JSONL) and r6_tok.mjs (TSV) per repository and pooled.
Usage: r6_summary.py MAX_FUNCS_PER_COMMIT NAME=EDITS.jsonl:COUNTS.tsv ...
Commits that change more than MAX_FUNCS_PER_COMMIT functions (mass reformatting, renames) are left out and counted."""
import csv, json, statistics as st, sys, collections
cap = int(sys.argv[1]); pooled = []
def q(v): return "/".join(str(round(x)) for x in st.quantiles(v, n=4)) if len(v) > 1 else str(v)
def report(name, rows):
    W = [r["whole"] for r in rows]; F = [r["file_edits"] for r in rows]; S = [r["scoped"] for r in rows]; M = [r["minimal"] for r in rows]
    print(f"== {name}: {len(rows)} function changes in {len({r['commit'] for r in rows})} commits")
    print(f"  lines q1/med/q3 {q([r['lines'] for r in rows])}; tokens whole {q(W)}; search/replace {q(F)}; scoped {q(S)}; no context {q(M)}")
    print(f"  sums: whole {sum(W)}, search/replace {sum(F)} (whole/sr {sum(W)/sum(F):.2f}); scoped/sr {sum(S)/sum(F):.2f}; no context/sr {sum(M)/sum(F):.2f}")
    print(f"  whole <= search/replace in {sum(w <= f for w, f in zip(W, F))} of {len(rows)}; median whole/sr {st.median(w / f for w, f in zip(W, F)):.2f}")
    N = [r["nodoc"] for r in rows]
    print(f"  without docstrings: whole {q(N)}; sum {sum(N)} (nodoc/sr {sum(N)/sum(F):.2f}); median nodoc/sr {st.median(n / f for n, f in zip(N, F)):.2f}; nodoc <= sr in {sum(n <= f for n, f in zip(N, F))}")
    for lo, hi in [(1, 8), (9, 16), (17, 32), (33, 10**9)]:
        b = [r for r in rows if lo <= r["lines"] <= hi]
        if not b: continue
        print(f"  {lo:>2}-{hi if hi < 10**9 else '':<3} lines: {len(b):>5}, whole<=sr {sum(r['whole'] <= r['file_edits'] for r in b):>5}, "
              f"median whole/sr {st.median(r['whole'] / r['file_edits'] for r in b):.2f}, median extra tokens of whole {st.median(r['whole'] - r['file_edits'] for r in b):.0f}")
    hk = [h for r in rows for h in r["hunks_detail"]]
    ins = sum(1 for m, f, s in hk if m[0] == ""); notu = sum(1 for m, f, s in hk if m[0] != "" and f[0] != m[0])
    notu_s = sum(1 for m, f, s in hk if m[0] != "" and s[0] != m[0])
    print(f"  hunks {len(hk)}: pure insertions {ins}; replaced text not unique in the file {notu}, not unique in the function {notu_s}")
for arg in sys.argv[2:]:
    name, paths = arg.split("=", 1); jp, tp = paths.split(":")
    J = [json.loads(l) for l in open(jp) if l.strip()]
    T = list(csv.DictReader(open(tp), delimiter="\t"))
    assert len(J) == len(T)
    per = collections.Counter(j["commit"] for j in J)
    rows = []
    for j, t in zip(J, T):
        if per[j["commit"]] > cap: continue
        rows.append({"commit": j["commit"], "lines": int(t["lines"]), "whole": int(t["whole"]), "file_edits": int(t["file_edits"]),
                     "scoped": int(t["scoped"]), "minimal": int(t["minimal"]), "nodoc": int(t["whole_nodoc"]), "hunks_detail": list(zip(j["minimal"], j["file_edits"], j["scoped"]))})
    print(f"(left out: {sum(1 for j in J if per[j['commit']] > cap)} changes in {sum(1 for c in per if per[c] > cap)} commits over {cap} functions)")
    report(name, rows); pooled += rows
if len(sys.argv) > 3: report("pooled", pooled)
