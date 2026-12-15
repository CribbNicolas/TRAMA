from __future__ import annotations

from dataclasses import dataclass


@dataclass
class Location:
    start: Point
    end: Point


@dataclass
class Point:
    column: int
    row: int


DIRECTIONS = [(0, 1), (0, -1), (1, 0), (-1, 0), (1, 1), (1, -1), (-1, 1), (-1, -1)]


def search(grid: list[str], words_to_search_for: list[str]) -> dict[str, Location | None]:
    return {word: _find(grid, word) for word in words_to_search_for}


def _find(grid: list[str], word: str) -> Location | None:
    for row in range(len(grid)):
        for column in range(len(grid[row])):
            for dr, dc in DIRECTIONS:
                end_row, end_column = row + dr * (len(word) - 1), column + dc * (len(word) - 1)
                if not (0 <= end_row < len(grid) and 0 <= end_column < len(grid[end_row])):
                    continue
                if all(grid[row + dr * k][column + dc * k] == word[k] for k in range(len(word))):
                    return Location(start=Point(column=column + 1, row=row + 1),
                                    end=Point(column=end_column + 1, row=end_row + 1))
    return None
