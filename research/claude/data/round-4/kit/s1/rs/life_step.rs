/// Computes the next generation of Conway's Game of Life; cells outside the grid are dead.
pub fn life_step(grid: &[Vec<bool>]) -> Vec<Vec<bool>> {
    let rows = grid.len();
    if rows == 0 {
        return Vec::new();
    }
    let cols = grid[0].len();
    let mut next = vec![vec![false; cols]; rows];
    for r in 0..rows {
        for c in 0..cols {
            let mut live = 0;
            for rr in r.saturating_sub(1)..=(r + 1).min(rows - 1) {
                for cc in c.saturating_sub(1)..=(c + 1).min(cols.saturating_sub(1)) {
                    if (rr, cc) != (r, c) && grid[rr][cc] {
                        live += 1;
                    }
                }
            }
            next[r][c] = live == 3 || (live == 2 && grid[r][c]);
        }
    }
    next
}
