from typing import Optional

_I64_MIN = -(1 << 63)
_I64_MAX = (1 << 63) - 1


def checked_sum(xs: list[int]) -> Optional[int]:
    """Return the exact sum if it fits in a signed 64-bit integer, else None (overflow)."""
    total = sum(xs)
    if _I64_MIN <= total <= _I64_MAX:
        return total
    return None
