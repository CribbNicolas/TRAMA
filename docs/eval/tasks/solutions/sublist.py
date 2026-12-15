from __future__ import annotations


def sublist(list_one: list[int], list_two: list[int]) -> str:
    if list_one == list_two:
        return "equal"
    if _inside(list_one, list_two):
        return "sublist"
    if _inside(list_two, list_one):
        return "superlist"
    return "unequal"


def _inside(small: list[int], big: list[int]) -> bool:
    return any(big[i:i + len(small)] == small for i in range(len(big) - len(small) + 1))
