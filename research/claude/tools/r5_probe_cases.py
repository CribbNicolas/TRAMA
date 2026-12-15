#!/usr/bin/env python3
"""Hand-picked edge inputs, within each signature, for the forms a statement may leave open. Prints cases JSON."""
import json
MIN, MAX = -2**63, 2**63 - 1
C = {}
C["rpn"] = [[[t]] for t in ["+5", "007", "-0", " 1", "1 ", "1.5", "--1", "-", "+", "٣", "１", "1_000", "0x10", "", "−1"]] + \
           [[["9223372036854775807", "1", "-", "1", "+"]], [["-9223372036854775808"]], [["3", "-4", "-"]], [["2", "3", "4", "*", "+"]]]
C["word_count"] = [[t] for t in ["a\rb", "a b", "a b", "a\fb", "a\vb", " ", "\t\n", "日本 語", "a​b", "a　b"]]
C["is_palindrome"] = [[t] for t in ["A man, a plan, a canal: Panama", "", "!!", "ab_ba", "0P", "a\x00a", "Aa", "1a1"]]
C["caesar"] = [["abcXYZ", k] for k in [0, 1, -1, 26, -27, 52, 10**9, -10**9, 999999999]] + [["éÉ日", 3], ["`{@[", 1]]
C["parse_pairs"] = [[t] for t in ["a=1;a=2", " a = 1 ; b=2=3 ;;", "=;=", "a;b", "a=1; a =2", "k=\tv\t", "a=1\n;b=2", "  ;  ", "x= y z ", "a=1;A=2"]]
C["reverse_words"] = [[t] for t in ["", "   ", "a", "  a  b  ", "ab cd ef"]]
C["truncate"] = [["héllo", 2], ["éé", 1], ["🙂🙂", 1], ["abc", 3], ["abcd", 3], ["", 0], ["日本語", 2]]
C["common_prefix"] = [[["é", "é"]], [["🙂a", "🙂b"]], [[""]], [["abc"]], [["ab", "a", "abc"]], [["日本", "日本語"]]]
C["format_cents"] = [[n] for n in [0, -1, -99, -100, 100, MIN, MAX, -10, 5, 123456]]
C["hms"] = [[n] for n in [0, 1, 59, 60, 3600, 359999, 360000, MAX]]
C["wrap_index"] = [[i, n] for i, n in [(-1, 1), (MIN, 10**9), (MAX, 10**9), (-10**9, 10**9), (MIN, 3), (0, 1)]]
C["floor_div_mod"] = [[a, b] for a, b in [(7, -2), (-7, 2), (-7, -2), (MIN, 1), (MIN, 2), (MAX, -1), (MIN, MAX), (MAX, MIN), (0, -5), (-1, MIN)]]
C["midpoint"] = [[a, b] for a, b in [(MIN, MAX), (MIN, MIN), (MAX, MAX), (-1, 0), (-3, 0), (MIN, MIN + 1), (MAX - 1, MAX)]]
C["isqrt"] = [[n] for n in [MAX, 3037000499**2, 3037000499**2 - 1, 2**62, 2**62 - 1, 0, 1, 15, 16]]
C["mod_pow"] = [[b, e, m] for b, e, m in [(0, 0, 1), (0, 0, 2), (0, 1, 7), (2**32 - 1, MAX, 2**32), (2**32 - 1, MAX, 2**32 - 1), (5, 3, 1), (1, MAX, 2)]]
C["checked_sum"] = [[[MAX, 1, -1]], [[MIN, -1, 1]], [[MAX, MAX, MIN, MIN]], [[MIN, MIN]], [[MAX] * 3 + [MIN] * 3], [[MAX, MIN]]]
C["rotate_left"] = [[[1, 2, 3], MAX], [[1, 2, 3], MAX - 1], [[], MAX], [[MIN, MAX], 1]]
C["apply_swaps"] = [[[1, 2], [[MAX, 0]]], [[1, 2], [[0, MAX]]], [[1, 2, 3], [[2, 2], [0, 2]]]]
C["histogram"] = [[[MIN, MAX, 9, 10, 0, -0]]]
C["ledger"] = [[[["a", 2**62 - 1], ["b", 0]], [["a", "b", 2**62 - 1], ["b", "a", 2**62 - 1]]], [[["a", 5]], [["a", "a", 0]]], [[["", 5], ["b", 1]], [["", "b", 5]]], [[], [["a", "b", 0]]]]
C["life_step"] = [[[]], [[[]]], [[[True]]], [[[True, True], [True, True]]], [[[False, True, False]] * 3]]
C["running_max"] = [[[MIN]], [[MAX, MIN]], [[]]]
C["sieve_count"] = [[n] for n in [0, 1, 2, 3, 1000000, 999983, 999984]]
C["rle"] = [[t] for t in ["", "a", "aaaaaaaaaaaa", "aAaA", "abba"]]
print(json.dumps(C, ensure_ascii=False))
