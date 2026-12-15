I64_MIN = -(1 << 63)
I64_MAX = (1 << 63) - 1


def checked_sum(xs: list[int]) -> int:
    """Sum xs exactly; raise OverflowError if the total does not fit in an i64.

    Intermediate partial sums may leave the i64 range; only the total matters.
    """
    total = sum(xs)
    if not I64_MIN <= total <= I64_MAX:
        raise OverflowError("sum does not fit in a 64-bit signed integer")
    return total
