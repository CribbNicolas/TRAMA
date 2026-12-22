from __future__ import annotations

from dataclasses import dataclass


class Failure(Exception):
    """The declared failure: raise it, with any message."""


@dataclass
class Palindrome:
    value: int | None
    factors: list[tuple[int, int]]


def is_palindrome(n: int) -> bool:
    return str(n) == str(n)[::-1]


def factors_of(product: int, low: int, high: int) -> list[tuple[int, int]]:
    pairs = []
    for a in range(max(low, 1), high + 1):
        if a * a > product:
            break
        if product % a == 0 and product // a <= high:
            pairs.append((a, product // a))
    return pairs


def search(min_factor: int, max_factor: int, products) -> Palindrome:
    if min_factor > max_factor:
        raise Failure("min must be <= max")
    for product in products:
        if is_palindrome(product):
            pairs = factors_of(product, min_factor, max_factor)
            if pairs:
                return Palindrome(product, pairs)
    return Palindrome(None, [])


def smallest(min_factor: int, max_factor: int) -> Palindrome:
    return search(min_factor, max_factor, range(min_factor**2, max_factor**2 + 1))


def largest(min_factor: int, max_factor: int) -> Palindrome:
    return search(min_factor, max_factor, range(max_factor**2, min_factor**2 - 1, -1))
