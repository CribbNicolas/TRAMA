# Round 10, Python: the nearest spelling of prelude entries whose meaning a habit may carry in another way.
# One line per spelling: case id, spelling, result.
import heapq, itertools
from collections import defaultdict

def out(cid, spelling, value):
    print(cid + "\t" + spelling + "\t" + repr(value))

xs = ["a1", "b1", "a2"]
k = lambda s: s[0]
out("L1 group_by", "itertools.groupby", [(key, list(g)) for key, g in itertools.groupby(xs, k)])
d = defaultdict(list)
for x in xs: d[k(x)].append(x)
out("L1 group_by", "defaultdict loop", list(d.items()))

ys = [3, 1, 3, 2, 1]
out("L2 uniq", "list(set(xs))", list(set(ys)))
out("L2 uniq", "list(dict.fromkeys(xs))", list(dict.fromkeys(ys)))

zs = ["ab", "ac", "b"]
out("L3 uniq_by", "{key: x for x in xs}.values()", list({k(x): x for x in zs}.values()))
seen = set(); first = []
for x in zs:
    if k(x) not in seen: seen.add(k(x)); first.append(x)
out("L3 uniq_by", "seen-set loop", first)

ps = [("a", 1), ("b", 2), ("c", 1)]
names = lambda r: [p[0] for p in r]
out("L4 sort_desc", "sorted(key, reverse=True)", names(sorted(ps, key=lambda p: p[1], reverse=True)))
out("L4 sort_desc", "sorted(key)[::-1]", names(sorted(ps, key=lambda p: p[1])[::-1]))
out("L4 sort_desc", "sorted(key=-p[1])", names(sorted(ps, key=lambda p: -p[1])))
out("L4 sort_desc |> take(2)", "heapq.nlargest(2, key)", names(heapq.nlargest(2, ps, key=lambda p: p[1])))

big = [(i % 2, i) for i in range(1000)]
s = sorted(big, key=lambda p: p[0])
out("L5 sort_by stable", "sorted(key) on 1000 pairs", all(s[i][1] < s[i + 1][1] for i in range(len(s) - 1) if s[i][0] == s[i + 1][0]))

out("L6 sum, Int", "sum([2**63 - 1, 1])", sum([2**63 - 1, 1]))

for a, b in [(-7, 2), (7, -2), (-7, -2)]:
    out("N1 divmod(%d, %d)" % (a, b), "divmod", divmod(a, b))
    out("N1 divmod(%d, %d)" % (a, b), "(int(a / b), math.fmod)", (int(a / b), int(__import__("math").fmod(a, b))))

t = [chr(0x1F600), chr(0xFF61)]
out("T1 sort by code point", "sorted", ["U+%04X" % ord(c) for c in sorted(t)])
