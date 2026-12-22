from __future__ import annotations

class Failure(Exception):
    """The declared failure: raise it, with any message."""


def classify(number: int) -> str:
    if number < 1:
        raise Failure("Classification is only possible for positive integers.")
    total, i = 0, 1
    while i * i <= number:
        if number % i == 0:
            total += i + (number // i if i * i != number else 0)
        i += 1
    total -= number
    return "perfect" if total == number else "abundant" if total > number else "deficient"
