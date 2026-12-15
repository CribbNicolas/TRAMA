from __future__ import annotations


def sum(factors: list[int], limit: int) -> int:
    found = set()
    for factor in factors:
        if factor > 0:
            found.update(range(factor, limit, factor))
    total = 0
    for value in found:
        total += value
    return total
