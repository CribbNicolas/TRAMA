from __future__ import annotations

class Failure(Exception):
    """The declared failure: raise it, with any message."""


def find_fewest_coins(coins: list[int], target: int) -> list[int]:
    if target < 0:
        raise Failure("target can't be negative")
    best: list[list[int] | None] = [[]] + [None] * target
    for amount in range(1, target + 1):
        for coin in coins:
            before = best[amount - coin] if coin <= amount else None
            here = best[amount]
            if before is not None and (here is None or len(before) + 1 < len(here)):
                best[amount] = before + [coin]
    found = best[target]
    if found is None:
        raise Failure("can't make target with given coins")
    return found
