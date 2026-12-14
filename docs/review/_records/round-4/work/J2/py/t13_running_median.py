from bisect import bisect_left, insort


def running_median(xs: list[float], window: int) -> list[float]:
    if window <= 0:
        return []
    s: list[float] = []
    out: list[float] = []
    for i, x in enumerate(xs):
        insort(s, x)
        if i >= window:
            del s[bisect_left(s, xs[i - window])]
        if len(s) == window:
            mid = window // 2
            out.append(s[mid] if window % 2 else (s[mid - 1] + s[mid]) / 2)
    return out
