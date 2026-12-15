from __future__ import annotations


def tick(matrix: list[list[int]]) -> list[list[int]]:
    rows = len(matrix)
    out = []
    for r in range(rows):
        line = []
        for c in range(len(matrix[r])):
            alive = 0
            for dr in (-1, 0, 1):
                for dc in (-1, 0, 1):
                    if (dr or dc) and 0 <= r + dr < rows and 0 <= c + dc < len(matrix[r + dr]):
                        alive += matrix[r + dr][c + dc]
            line.append(1 if alive == 3 or (alive == 2 and matrix[r][c] == 1) else 0)
        out.append(line)
    return out
