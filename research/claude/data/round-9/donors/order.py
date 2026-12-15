# Round 9, Python: the nearest spelling of J3's adversarial cases that have a run-time answer.
# A failure (TRAMA `fail`) is an exception class of its own; a panic is any other exception.
import itertools

class Empty(Exception): pass
class BadA(Exception): pass
class BadB(Exception): pass
class Stop(Exception): pass
class Zero(Exception): pass

def run(cid, f):
    try:
        r = repr(f())
    except (Empty, BadA, BadB, Stop, Zero) as e:
        r = "fail " + type(e).__name__
    except Exception as e:
        r = "panic " + type(e).__name__
    print(cid + "\t" + r)

def head(xs):
    if not xs: raise Empty()
    return xs[0]

def a1(xs):
    try: return xs[0] + head(xs)
    except Empty: return 0
run("A1 xs[0] + head(xs) on [], failure caught", lambda: a1([]))
run("A2 len(xs) > 0 and xs[0] == 1 on []", lambda: len([]) > 0 and [][0] == 1)
def fa(): raise BadA()
def fb(): raise BadB()
run("A3 add(fa(), fb())", lambda: (lambda x, y: x + y)(fa(), fb()))
def boom(): raise Stop()
def a4(xs):
    out = list(xs)
    try:
        out[len(out)] = boom()
        return out
    except Stop: return []
run("A4 out[len(out)] = boom(), Stop caught", lambda: a4([]))
def a5(xs, i, j):
    out = list(xs)
    out[i], out[j] = out[j], 7
    return out
run("A5 out[i], out[j] = out[j], 7 with i = j = 0", lambda: a5([1, 2], 0, 0))
def b1_rebind(xs):
    out = list(xs)
    for x in out: out = out + [x]
    return out
run("B1 rebinding: out = out + [x]", lambda: b1_rebind([1, 2]))
def b1_append(xs):
    out = list(xs); n = 0
    for x in out:
        out.append(x); n += 1
        if n > 100: return "runs past 100 iterations"
    return out
run("B1 in place: out.append(x)", lambda: b1_append([1, 2]))
def b2():
    m = {1: 1}
    for k, v in m.items(): m[k + 1] = v
    return len(m)
run("B2 a dict that gains keys while iterated", b2)
def b2_copy():
    m = {1: 1}
    for k, v in list(m.items()): m[k + 1] = v
    return len(m)
run("B2 over list(m.items())", b2_copy)
def b3(xs):
    rest = list(xs); total = 0
    for i in range(0, len(rest)):
        rest = rest[:-1]
        if i < len(rest): total += rest[i]
    return total
run("B3 for i in range(0, len(rest))", lambda: b3([1, 2, 3, 4]))
def b3_count(xs):
    rest = list(xs); n = 0
    for i in range(0, len(rest)):
        rest = rest[:-1]; n += 1
    return n
run("B3b iterations of range(0, len(rest)) when the body shortens rest", lambda: b3_count([1, 2, 3, 4]))
def inv(x):
    if x == 0: raise Zero()
    return 100 // x
def caught(f):
    try: return f()
    except Zero: return []
run("G5 [inv(x) for x in xs][:1]", lambda: caught(lambda: [inv(x) for x in [5, 0]][:1]))
run("G5 list(islice(map(inv, xs), 1))", lambda: caught(lambda: list(itertools.islice(map(inv, [5, 0]), 1))))
def key(x):
    if x == 0: raise Zero()
    return x
run("G6 sorted([0], key=key)", lambda: caught(lambda: sorted([0], key=key)))
calls = []
sorted([3, 1, 2, 5, 4], key=lambda x: (calls.append(x), x)[1])
run("G6b key calls when sorting 5 elements", lambda: len(calls))
def i1(ws):
    counts = {}
    for w in ws: counts[w] += 1
    return counts
run("I1 counts[w] += 1 on an absent key", lambda: i1(["a"]))
run("I2 update keeps the place", lambda: (lambda m: (m.__setitem__("a", 3), list(m))[1])({"a": 1, "b": 2}))
run("I3 len({'a': 1, 'a': 2})", lambda: len({"a": 1, "a": 2}))
run("I5 len(range(5, 2))", lambda: len(range(5, 2)))
def j2():
    t = [1]
    try:
        t = t + [2]
        if len(t) > 1: raise Stop()
        r = 0
    except Stop: r = 1
    return len(t) + r
run("J2 updates before a caught failure", j2)
def k1(xs):
    out = list(xs)
    out.append(len(out))
    out.extend(out)
    return out
run("K1 out.append(len(out)); out.extend(out)", lambda: k1([5]))
