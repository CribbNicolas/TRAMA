def life_step(grid: list[list[bool]]) -> list[list[bool]]:
    """Compute the next Game of Life generation; cells outside the grid are dead."""
    rows = len(grid)
    if rows == 0:
        return []
    cols = len(grid[0])
    result = []
    for r in range(rows):
        new_row = []
        for c in range(cols):
            live = 0
            for dr in (-1, 0, 1):
                rr = r + dr
                if rr < 0 or rr >= rows:
                    continue
                row = grid[rr]
                for dc in (-1, 0, 1):
                    if dr == 0 and dc == 0:
                        continue
                    cc = c + dc
                    if 0 <= cc < cols and row[cc]:
                        live += 1
            new_row.append(live == 3 or (live == 2 and grid[r][c]))
        result.append(new_row)
    return result
