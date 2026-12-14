import sys
sys.path.insert(0, "py")
import random
from t01_top_words import top_words
from t02_key_value import parse_pairs
from t03_merge_intervals import merge
from t04_rpn import rpn
from t05_group_totals import totals, Sale
from t06_lru import Lru
from t07_ledger import Ledger, LedgerError
from t08_tokenizer import tokenize
from t09_histogram import histogram
from t10_matmul import matmul
from t11_sieve import primes
from t12_lis import lis
from t13_running_median import running_median
from t14_components import components
from t15_k_nearest import nearest
from t16_edit_distance import edit_distance

def fails(f, *a):
    try:
        f(*a)
    except Exception:
        return True
    return False

res = {}
def check(name, cond):
    res[name] = res.get(name, True) and bool(cond)

check("01", top_words("a b a c b a", 2) == [("a", 3), ("b", 2)] and top_words("", 3) == [])
check("02", parse_pairs("a=1\n\n b = x=y \n") == {"a": "1", "b": "x=y"} and fails(parse_pairs, "a=1\nbad") and fails(parse_pairs, "=3"))
check("03", merge([(5, 6), (1, 3), (2, 4), (6, 9)]) == [(1, 4), (5, 9)] and merge([]) == [] and merge([(1, 10), (2, 3)]) == [(1, 10)])
check("04", rpn("3 4 + 2 *".split()) == 14 and fails(rpn, ["1", "+"]) and fails(rpn, ["1", "0", "/"]) and fails(rpn, ["x"]) and fails(rpn, ["1", "2"]) and fails(rpn, []))
check("05", totals([Sale("n", 3), Sale("s", 10), Sale("n", 4)]) == [("s", 10), ("n", 7)])
c = Lru(2); c.put("a", 1); c.put("b", 2); c.get("a"); c.put("c", 3)
check("06", c.get("b") is None and c.get("a") == 1 and c.get("c") == 3)
c.put("a", 9); c.put("d", 4)
check("06", c.get("c") is None and c.get("a") == 9)
l = Ledger(); l.open("a", 10); l.open("b")
l.transfer("a", "b", 4)
check("07", l.balance("a") == 6 and l.balance("b") == 4 and fails(l.transfer, "a", "b", 7) and fails(l.transfer, "a", "z", 1) and l.balance("a") == 6 and fails(l.open, "a"))
l.transfer("a", "a", 3)
check("07", l.balance("a") == 6)
check("08", tokenize("x1 = (42+y)*3") == [("ident", "x1"), ("op", "="), ("lparen", "("), ("num", 42), ("op", "+"), ("ident", "y"), ("rparen", ")"), ("op", "*"), ("num", 3)] and fails(tokenize, "a $ b"))
h = histogram(b"aab\x00\xff")
check("09", h[97] == 2 and h[98] == 1 and h[0] == 1 and h[255] == 1 and sum(h) == 5)
check("10", matmul([1, 2, 3, 4, 5, 6], [7, 8, 9, 10, 11, 12], 2, 3, 2) == [58, 64, 139, 154] and fails(matmul, [1], [1, 2], 1, 1, 1))
check("11", primes(30) == [2, 3, 5, 7, 11, 13, 17, 19, 23, 29] and primes(1) == [] and primes(2) == [2])
def lis_len(xs):
    best = [1] * len(xs)
    for i in range(len(xs)):
        for j in range(i):
            if xs[j] < xs[i]:
                best[i] = max(best[i], best[j] + 1)
    return max(best, default=0)
random.seed(1)
for _ in range(200):
    xs = [random.randint(0, 20) for _ in range(random.randint(0, 15))]
    r = lis(xs)
    it = iter(xs)
    check("12", len(r) == lis_len(xs) and all(a < b for a, b in zip(r, r[1:])) and all(any(v == w for w in it) for v in r))
for _ in range(200):
    xs = [float(random.randint(0, 9)) for _ in range(random.randint(0, 12))]
    w = random.randint(1, 5)
    exp = []
    for i in range(len(xs) - w + 1):
        s = sorted(xs[i:i + w])
        exp.append(s[w // 2] if w % 2 else (s[w // 2 - 1] + s[w // 2]) / 2)
    check("13", running_median(xs, w) == exp)
g = [[1, 1, 0, 0], [0, 1, 0, 1], [0, 0, 0, 1], [1, 0, 1, 0]]
check("14", components([[bool(v) for v in row] for row in g]) == 4 and components([]) == 0)
pts = [(0, 0), (5, 5), (1, 1), (-2, 0), (9, 9)]
check("15", nearest(pts, (0.5, 0.5), 3) == [(0, 0), (1, 1), (-2, 0)] and nearest(pts, (0, 0), 0) == [] and len(nearest(pts, (0, 0), 99)) == 5)
check("16", edit_distance("kitten", "sitting") == 3 and edit_distance("", "abc") == 3 and edit_distance("abc", "abc") == 0 and edit_distance("a", "") == 1)
print(res, all(res.values()))
