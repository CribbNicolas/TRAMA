from bisect import bisect_left


def lis(xs: list[int]) -> list[int]:
    tails: list[int] = []  # index in xs of the smallest tail of a run of length k + 1
    tail_values: list[int] = []
    prev = [-1] * len(xs)
    for i, x in enumerate(xs):
        k = bisect_left(tail_values, x)
        if k > 0:
            prev[i] = tails[k - 1]
        if k == len(tails):
            tails.append(i)
            tail_values.append(x)
        else:
            tails[k] = i
            tail_values[k] = x
    out = []
    i = tails[-1] if tails else -1
    while i >= 0:
        out.append(xs[i])
        i = prev[i]
    return out[::-1]
