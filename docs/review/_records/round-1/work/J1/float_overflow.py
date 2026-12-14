"""Evidence for finding F4: reordered F32 sums against the left-to-right reference,
and checked 64-bit addition split into chunks."""
import math, random, struct

def f32(x): return struct.unpack('f', struct.pack('f', x))[0]

def seq(xs):
    s = 0.0
    for x in xs: s = f32(s + x)
    return s

def chunked(xs, lanes=8, chunk=65536):
    tot = 0.0
    for c in range(0, len(xs), chunk):
        acc = [0.0] * lanes
        for i, x in enumerate(xs[c:c + chunk]): acc[i % lanes] = f32(acc[i % lanes] + x)
        s = 0.0
        for a in acc: s = f32(s + a)
        tot = f32(tot + s)
    return tot

random.seed(1)
for n in (1000, 65536, 1_000_000):
    sq = [f32(f32(random.uniform(0, 1)) ** 2) for _ in range(n)]
    a, b, exact = seq(sq), chunked(sq), math.fsum(sq)
    print(n, "reference", a, "planned", b, "relative difference", abs(a - b) / abs(a),
          "reference error", abs(a - exact) / exact)

MAX = 2**63 - 1
def checked(xs):
    s = 0
    for x in xs:
        s += x
        if not -2**63 <= s <= MAX: return "PANIC"
    return s
print("sequential", checked([-1, MAX, 1]), "| chunks:", checked([-1]), checked([MAX, 1]))
