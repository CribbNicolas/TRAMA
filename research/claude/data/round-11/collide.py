# Round 11: does a behaviour comparison on generated inputs (ADR-0012 decision 5: both versions on 200 inputs)
# see a change that only shows when two generated values are equal? Pairs of versions with one signature;
# three generator families; each "change" gets its own seed, as ADR-0012 derives one from the two hashes.
# Usage: python3 -I collide.py [SEEDS]   (default 200). Deterministic: random.Random(seed) only.
import random, sys

INPUTS = 200          # ADR-0012 decision 5: "behaviour same on 200 inputs"
PRINTABLE = [chr(c) for c in range(32, 127)]
STATUSES = ["Paid", "Pending", "Refunded"]

# ---- generators: a value of a type from a random source; `ctx` is per input ----
class Wide:
    """Type-derived, every value of the type equally likely: Int over 64 bits, Str of 0 to 10 printable
    ASCII characters, lists of 0 to 10 elements."""
    name = "wide: uniform over the type"
    def __init__(self, r, i): self.r = r
    def int(self): return self.r.randrange(-2**63, 2**63)
    def nat(self): return self.r.randrange(0, 2**63)
    def small_nat(self): return self.nat()
    def str(self): return "".join(self.r.choice(PRINTABLE) for _ in range(self.r.randrange(0, 11)))
    def length(self): return self.r.randrange(0, 11)
    def pick(self, xs): return self.r.choice(xs)

class Sized(Wide):
    """Size grows with the input's index (0 to 99, twice over 200 inputs); Int in [-size, size], Nat in
    [0, size], Str and lists of at most `size` elements. Small values first, as size-scaled generators do."""
    name = "sized: small values, growing"
    def __init__(self, r, i): self.r = r; self.size = i % 100
    def int(self): return self.r.randint(-self.size, self.size)
    def nat(self): return self.r.randint(0, self.size)
    def str(self): return "".join(self.r.choice(PRINTABLE) for _ in range(self.r.randint(0, self.size)))
    def length(self): return self.r.randint(0, self.size)

class Pool(Sized):
    """Sized, and within one input a drawn Int, Nat or Str repeats an earlier value of its type with
    probability 1/4 (the proposal of this round)."""
    name = "pool: sized, repeats an earlier value 1 in 4"
    def __init__(self, r, i):
        super().__init__(r, i); self.seen = {"int": [], "nat": [], "str": []}
    def _pooled(self, kind, fresh):
        pool = self.seen[kind]
        if pool and self.r.randrange(4) == 0: return self.r.choice(pool)
        v = fresh(); pool.append(v); return v
    def int(self): return self._pooled("int", super().int)
    def nat(self): return self._pooled("nat", super().nat)
    def str(self): return self._pooled("str", super().str)

class SizedLimits(Sized):
    """Sized, and one Int or Nat in 8 is a limit or a wide value instead (TRAMA-02 section 6's open proposal:
    "integers are generated with their limits at a stated rate")."""
    name = "sized with limits: 1 in 8 is a limit or wide"
    def _maybe(self, lo, hi, small):
        k = self.r.randrange(16)
        if k == 0: return self.r.choice([lo, hi])
        if k == 1: return self.r.randrange(lo, hi + 1)
        return small()
    def int(self): return self._maybe(-2**63, 2**63 - 1, super().int)
    def nat(self): return self._maybe(0, 2**63 - 1, super().nat)

GENERATORS = [Wide, Sized, SizedLimits, Pool]

# ---- pairs of versions: reference (TRAMA's reading, as proposed in round 10) and another reading ----
def grouped(orders):                  # group_by(.customer) |> map(sum_by): keys in order of first appearance
    t = {}
    for c, total, s in orders:
        if s == "Paid": t[c] = t.get(c, 0) + total
    return list(t.items())

def top_stable(o, n):  return sorted(grouped(o), key=lambda p: p[1], reverse=True)[:n]
def top_reverse(o, n): return sorted(grouped(o), key=lambda p: p[1])[::-1][:n]
def top_keytie(o, n):  return sorted(grouped(o), key=lambda p: (-p[1], p[0]))[:n]
def top_unstable(o, n):   # ties in an order unrelated to the input: a stand-in for an unstable selection
    return sorted(grouped(o), key=lambda p: (-p[1], hash_str(p[0])))[:n]
def hash_str(s):          # FNV-1a, fixed, so runs repeat (Python's own str hash is salted per process)
    h = 0xcbf29ce484222325
    for b in s.encode("utf-8"): h = ((h ^ b) * 0x100000001b3) % 2**64
    return h

def uniq_first(xs):
    seen, out = set(), []
    for x in xs:
        if x not in seen: seen.add(x); out.append(x)
    return out
def uniq_adjacent(xs): return [x for i, x in enumerate(xs) if i == 0 or xs[i - 1] != x]


def _ubf(ws):
    seen, out = set(), []
    for w in ws:
        if len(w) not in seen: seen.add(len(w)); out.append(w)
    return out
def uniq_by_len_last(ws):
    last = {}
    for w in ws: last[len(w)] = w
    return [last[k] for k in _keys_in_order(len(w) for w in ws)]
def _keys_in_order(ks):
    out, seen = [], set()
    for k in ks:
        if k not in seen: seen.add(k); out.append(k)
    return out

def tally_keep(ws):   # a map put again keeps the key's first position (Python dict)
    m = {}
    for w in ws: m[w] = m.get(w, 0) + 1
    return list(m.items())
def tally_move(ws):   # a key put again moves to the end
    m = {}
    for w in ws:
        c = m.pop(w, 0); m[w] = c + 1
    return list(m.items())

def divmod_floor(a, b): return None if b == 0 else (a // b, a % b)
def divmod_trunc(a, b):
    if b == 0: return None
    q = abs(a) // abs(b) * (1 if (a >= 0) == (b > 0) else -1)
    return (q, a - b * q)

def g_orders(g):
    return [(g.str(), g.int(), g.pick(STATUSES)) for _ in range(g.length())], g.nat()
def g_ints(g): return ([g.int() for _ in range(g.length())],)
def g_strs(g): return ([g.str() for _ in range(g.length())],)
def g_two(g):  return (g.int(), g.int())

PAIRS = [
    ("shop.top: stable against reverse of ascending", g_orders, top_stable, top_reverse),
    ("shop.top: stable against tie-break by key", g_orders, top_stable, top_keytie),
    ("shop.top: stable against ties in hash order", g_orders, top_stable, top_unstable),
    ("uniq: first occurrence against adjacent only", g_ints, uniq_first, uniq_adjacent),
    ("uniq_by(ws, len): first against last", g_strs, _ubf, uniq_by_len_last),
    ("a count in a map: a key put again keeps its place against moves to the end", g_strs, tally_keep, tally_move),
    ("divmod: floor against truncate (a control: needs no equal values)", g_two, divmod_floor, divmod_trunc),
]

def run(seeds):
    print("pair\tgenerator\tchanges seen (of %d seeds, %d inputs each)\tmedian and largest input index of the first difference" % (seeds, INPUTS))
    for label, gen, ref, other in PAIRS:
        for G in GENERATORS:
            seen, firsts = 0, []
            for seed in range(seeds):
                r = random.Random(seed * 1000003 + 17)
                for i in range(INPUTS):
                    args = gen(G(r, i))
                    if ref(*args) != other(*args):
                        seen += 1; firsts.append(i); break
            firsts.sort()
            med = "%d, %d" % (firsts[len(firsts) // 2], firsts[-1]) if firsts else "-"
            print("%s\t%s\t%d\t%s" % (label, G.name, seen, med))

run(int(sys.argv[1]) if len(sys.argv) > 1 else 200)
