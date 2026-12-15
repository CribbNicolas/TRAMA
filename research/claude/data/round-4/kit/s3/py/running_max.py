from itertools import accumulate


def running_max(values: list[int]) -> list[int]:
    """Return the prefix maxima of values."""
    return list(accumulate(values, max))
