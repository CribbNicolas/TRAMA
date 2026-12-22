from __future__ import annotations

class Failure(Exception):
    """The declared failure: raise it, with any message."""


def find(array: list[int], value: int) -> int:
    low, high = 0, len(array)
    while low < high:
        middle = (low + high) // 2
        if array[middle] == value:
            return middle
        if array[middle] < value:
            low = middle + 1
        else:
            high = middle
    raise Failure("value not in array")
