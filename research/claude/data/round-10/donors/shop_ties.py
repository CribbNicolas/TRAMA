# Round 10: spec/examples/shop.trama's `top` under three readings of `sort_desc` on ties, against its four laws.
# Usage: python3 -I shop_ties.py CASES_OUT [RUST_RESULTS]
#   Writes the generated cases to CASES_OUT (read by shop_ties.rs). With RUST_RESULTS, also checks the laws on
#   what the two Rust spellings returned for the same cases.
# `top` is TRAMA's pipeline: filter Paid, group_by customer (keys in order of first appearance, every element),
# sum each group, sort_desc by total, take n. Only the tie rule of `sort_desc` varies.
import heapq, sys

N_CASES = 2000

def xorshift(seed):
    s = seed
    while True:
        s ^= (s << 13) & 0xFFFFFFFFFFFFFFFF
        s ^= s >> 7
        s ^= (s << 17) & 0xFFFFFFFFFFFFFFFF
        yield s

def gen():
    r = xorshift(0x9E3779B97F4A7C15)
    below = lambda n: next(r) % n
    cases = []
    for _ in range(N_CASES):
        size = below(2)  # half the cases small (4 customers), half large (40), so a selection algorithm's own path is reached
        customers, count = (4, below(9)) if size == 0 else (40, below(80))
        orders = [("c%d" % below(customers), 1 + below(4), "Paid" if below(4) else "Pending") for _ in range(count)]
        cases.append((orders, below(5) if size == 0 else below(30)))
    return cases

def grouped(orders):
    totals = {}
    for c, t, s in orders:
        if s == "Paid":
            totals[c] = totals.get(c, 0) + t
    return list(totals.items())

READINGS = {
    "stable: equal totals keep input order": lambda g, n: sorted(g, key=lambda p: p[1], reverse=True)[:n],
    "reverse of an ascending stable sort": lambda g, n: sorted(g, key=lambda p: p[1])[::-1][:n],
    "heapq.nlargest (a top-k selection)": lambda g, n: heapq.nlargest(n, g, key=lambda p: p[1]),
    # Added after review: the round-4 J2 Rust arm's habit for top_words and group_totals (ties by key, ascending).
    "tie-break by key (round-4 Rust arm, top_words)": lambda g, n: sorted(g, key=lambda p: (-p[1], p[0]))[:n],
}

def laws(top, orders, n, top_paid_only, top_next):
    paid_only = [o for o in orders if o[2] == "Paid"]
    totals = [p[1] for p in top]
    return {
        "top_is_bounded": len(top) <= n,
        "top_is_sorted": totals == sorted(totals, reverse=True),
        "top_ignores_unpaid": top == top_paid_only,
        "prefix (not in shop.trama): top(o, n) == take(top(o, n + 1), n)": top == top_next[:n],
    }

def report(name, results, cases, base):
    passed = {}
    differ = 0
    for (orders, n), (top, top_paid, top_next), b in zip(cases, results, base):
        for law, ok in laws(top, orders, n, top_paid, top_next).items():
            passed[law] = passed.get(law, 0) + ok
        differ += top != b
    print("%s\tcases whose result differs from the stable reading\t%d" % (name, differ))
    for law, k in passed.items():
        print("%s\t%s\t%d of %d" % (name, law, k, len(cases)))

def main():
    cases = gen()
    with open(sys.argv[1], "w") as f:
        for orders, n in cases:
            f.write("%d;%s\n" % (n, ",".join("%s:%d:%s" % o for o in orders)))
    run = lambda rd: [(rd(grouped(o), n), rd(grouped([x for x in o if x[2] == "Paid"]), n), rd(grouped(o), n + 1))
                      for o, n in cases]
    base = [r[0] for r in run(READINGS["stable: equal totals keep input order"])]
    print("all\tcases\t%d" % len(cases))
    print("all\ttop_of_empty holds under every reading\t%s" % all(rd([], 3) == [] for rd in READINGS.values()))
    print("all\tcases with a tie at the cut (the n-th and the (n+1)-th total are equal)\t%d" % sum(
        1 for o, n in cases if 0 < n < len(grouped(o)) and sorted((p[1] for p in grouped(o)), reverse=True)[n - 1:n + 1][0]
        == sorted((p[1] for p in grouped(o)), reverse=True)[n]))
    for name, rd in READINGS.items():
        report(name, run(rd), cases, base)
    if len(sys.argv) > 2:
        rust = {}
        for line in open(sys.argv[2]):
            spelling, i, which, items = line.rstrip("\n").split("\t")
            pairs = [(p.split(":")[0], int(p.split(":")[1])) for p in items.split(",") if p]
            rust.setdefault(spelling, {}).setdefault(int(i), {})[which] = pairs
        for spelling, per in rust.items():
            report("Rust " + spelling, [(per[i]["n"], per[i]["paid"], per[i]["next"]) for i in range(len(cases))], cases, base)

main()
