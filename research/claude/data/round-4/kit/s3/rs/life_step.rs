/// Computes the next Game of Life generation; cells outside the grid are dead.
pub fn life_step(grid: &[Vec<bool>]) -> Vec<Vec<bool>> {
    let rows = grid.len();
    let cols = grid.first().map_or(0, Vec::len);
    (0..rows)
        .map(|r| {
            (0..cols)
                .map(|c| {
                    let mut live = 0;
                    for rr in r.saturating_sub(1)..=(r + 1).min(rows - 1) {
                        for cc in c.saturating_sub(1)..=(c + 1).min(cols - 1) {
                            if (rr, cc) != (r, c) && grid[rr][cc] {
                                live += 1;
                            }
                        }
                    }
                    live == 3 || (live == 2 && grid[r][c])
                })
                .collect()
        })
        .collect()
}
