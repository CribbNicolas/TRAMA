I64_MIN = -(1 << 63)
I64_MAX = (1 << 63) - 1


def checked_sum(values: list[int]) -> int:
    """Sum values exactly; raise OverflowError if the total does not fit in an i64."""
    total = sum(values)
    if not I64_MIN <= total <= I64_MAX:
        raise OverflowError("sum does not fit in a 64-bit signed integer")
    return total
