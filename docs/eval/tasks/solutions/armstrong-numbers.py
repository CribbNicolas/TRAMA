from __future__ import annotations


def is_armstrong_number(number: int) -> bool:
    digits = str(number)
    return number == sum(int(d) ** len(digits) for d in digits)
