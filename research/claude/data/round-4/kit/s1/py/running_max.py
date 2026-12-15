from itertools import accumulate


def running_max(xs: list[int]) -> list[int]:
    """Return the prefix maxima of xs."""
    return list(accumulate(xs, max))
