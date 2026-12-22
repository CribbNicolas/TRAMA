from __future__ import annotations


def empty(elements: list[int]) -> bool:
    return not elements


def contains(elements: list[int], element: int) -> bool:
    return element in elements


def subset(set1: list[int], set2: list[int]) -> bool:
    return all(contains(set2, element) for element in set1)


def disjoint(set1: list[int], set2: list[int]) -> bool:
    return empty(intersection(set1, set2))


def equal(set1: list[int], set2: list[int]) -> bool:
    return subset(set1, set2) and subset(set2, set1)


def add(elements: list[int], element: int) -> list[int]:
    return elements if contains(elements, element) else elements + [element]


def intersection(set1: list[int], set2: list[int]) -> list[int]:
    return [element for element in set1 if contains(set2, element)]


def difference(set1: list[int], set2: list[int]) -> list[int]:
    return [element for element in set1 if not contains(set2, element)]


def union_of(set1: list[int], set2: list[int]) -> list[int]:
    return set1 + difference(set2, set1)
