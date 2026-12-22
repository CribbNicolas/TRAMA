from __future__ import annotations

from dataclasses import dataclass


@dataclass
class Point:
    row: int
    column: int


def saddle_points(matrix: list[list[int]]) -> list[Point]:
    return [Point(r + 1, c + 1) for r, row in enumerate(matrix) for c, tree in enumerate(row)
            if tree == max(row) and tree == min(other[c] for other in matrix)]
