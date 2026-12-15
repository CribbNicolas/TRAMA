from __future__ import annotations


def annotate(garden: list[str]) -> list[str]:
    out = []
    for r, row in enumerate(garden):
        line = []
        for c, cell in enumerate(row):
            if cell == "*":
                line.append("*")
                continue
            count = sum(
                1
                for dr in (-1, 0, 1)
                for dc in (-1, 0, 1)
                if (dr or dc) and 0 <= r + dr < len(garden) and 0 <= c + dc < len(garden[r + dr]) and garden[r + dr][c + dc] == "*"
            )
            line.append(str(count) if count else " ")
        out.append("".join(line))
    return out
