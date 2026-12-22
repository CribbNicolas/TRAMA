from __future__ import annotations


def can_chain(dominoes: list[tuple[int, int]]) -> bool:
    def close(end: int, start: int, left: list[tuple[int, int]]) -> bool:
        if not left:
            return end == start
        for i, (a, b) in enumerate(left):
            rest = left[:i] + left[i + 1:]
            if a == end and close(b, start, rest) or b == end and close(a, start, rest):
                return True
        return False
    return not dominoes or close(dominoes[0][1], dominoes[0][0], list(dominoes[1:]))
