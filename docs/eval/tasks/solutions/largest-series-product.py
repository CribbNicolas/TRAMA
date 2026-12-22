from __future__ import annotations

import math


class Failure(Exception):
    """The declared failure: raise it, with any message."""


def largest_product(digits: str, span: int) -> int:
    if span < 0 or span > len(digits) or not all(c in "0123456789" for c in digits):
        raise Failure("the span or the digits are not valid")
    return max(math.prod(int(c) for c in digits[i:i + span]) for i in range(len(digits) - span + 1))
