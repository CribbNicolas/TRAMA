#!/usr/bin/env python3
"""Random inputs for the 24 census-kit prompts, inside the ranges each signature states, biased to edges.
Usage: gen_cases.py SEED N > cases.json   (N cases per prompt)"""
import json, random, sys
seed, N = int(sys.argv[1]), int(sys.argv[2])
R = random.Random(seed)
MIN, MAX = -2**63, 2**63 - 1
def i64():
    return R.choice([R.randint(-10, 10), R.randint(-1000, 1000), R.randint(MIN, MAX), MIN, MAX, MIN + 1, MAX - 1, 0, -1, 1,
                     R.choice([2**31, 2**32, 2**62, -2**62, 2**53 + 1])])
def nat(hi):
    return R.choice([0, 1, 2, R.randint(0, 20), R.randint(0, hi), hi])
def lst(f, maxlen=8):
    return [f() for _ in range(R.choice([0, 1, 2, R.randint(0, maxlen)]))]
ASCII = "aAbBzZyY09 \t\n.,;=!-_"
UNI = "é́ñ日本語🙂ß İ"
def text(alpha=ASCII + UNI, maxlen=12):
    return "".join(R.choice(alpha) for _ in range(R.choice([0, 1, R.randint(0, maxlen)])))
G = {
 "sieve_count": lambda: [R.choice([0, 1, 2, 3, 4, R.randint(0, 100), R.randint(0, 10**6), 10**6, 999983, 999984])],
 "rotate_left": lambda: [lst(i64), R.choice([0, 1, R.randint(0, 20), R.randint(0, MAX), MAX])],
 "apply_swaps": lambda: (lambda xs: [xs, [[R.choice([0, 1, R.randint(0, len(xs) + 2), R.randint(0, MAX), MAX]),
                                           R.choice([0, 1, R.randint(0, len(xs) + 2), R.randint(0, MAX), MAX])] for _ in range(R.randint(0, 6))]])(lst(i64)),
 "histogram": lambda: [lst(lambda: R.choice([R.randint(-2, 11), i64()]), 15)],
 "ledger": lambda: (lambda names: [[[n, R.choice([0, 1, R.randint(0, 200), 2**62 - 1])] for n in names],
                                   [[R.choice(names + ["x", ""]), R.choice(names + ["x", ""]), R.choice([0, 1, R.randint(0, 300)])] for _ in range(R.randint(0, 6))]])(
                    R.sample(["a", "b", "c", "", "A", "é"], R.randint(0, 4))),
 "life_step": lambda: (lambda h, w: [[[R.random() < 0.4 for _ in range(w)] for _ in range(h)]])(R.choice([0, 1, R.randint(1, 5)]), R.choice([0, 1, R.randint(1, 5)])),
 "running_max": lambda: [lst(i64)],
 "rpn": lambda: [[R.choice(["1", "2", "-3", "0", "+", "-", "*", "-0", "+5", "x", "", " 1", "007", "9223372036854775807", "-9223372036854775808", "--1", "1.5"])
                  for _ in range(R.choice([0, 1, 3, R.randint(0, 7)]))]],
 "word_count": lambda: [text()],
 "is_palindrome": lambda: [text("aAbB09 .,!-xX\t", 10)],
 "caesar": lambda: [text(), R.choice([0, 1, -1, 25, 26, -26, 27, R.randint(-10**9, 10**9), 10**9, -10**9])],
 "rle": lambda: [text("aAbBzZ", 14)],
 "parse_pairs": lambda: [text("ab =;  c==", 16)],
 "reverse_words": lambda: [text("ab  Cd ", 14)],
 "truncate": lambda: [text(), nat(15)],
 "common_prefix": lambda: [lst(lambda: R.choice(["", "a", "ab", "abc", "é", "é", "日本", "日", "abd"]), 4)],
 "wrap_index": lambda: [i64(), R.choice([1, 2, 3, 7, R.randint(1, 10**9), 10**9])],
 "midpoint": lambda: [i64(), i64()],
 "checked_sum": lambda: [lst(i64, 6)],
 "mod_pow": lambda: [R.choice([0, 1, 2, R.randint(0, 2**32 - 1), 2**32 - 1]), R.choice([0, 1, 2, R.randint(0, MAX), MAX]),
                     R.choice([1, 2, 3, R.randint(1, 2**32), 2**32, 2**32 - 1])],
 "isqrt": lambda: [R.choice([0, 1, 2, 3, 4, R.randint(0, MAX), MAX, (3037000499**2), (3037000499**2) - 1, 2**62])],
 "format_cents": lambda: [i64()],
 "floor_div_mod": lambda: (lambda a, b: [a, b] if b != 0 and not (a == MIN and b == -1) else [a, 7])(i64(), i64()),
 "hms": lambda: [R.choice([0, 59, 60, 3599, 3600, 86399, R.randint(0, MAX), MAX])],
}
print(json.dumps({k: [g() for _ in range(N)] for k, g in G.items()}, ensure_ascii=False))
