pub fn components(grid: &[Vec<bool>]) -> usize {
    let rows = grid.len();
    if rows == 0 {
        return 0;
    }
    let cols = grid[0].len();
    let mut seen = vec![false; rows * cols];
    let mut count = 0;
    let mut stack: Vec<(usize, usize)> = Vec::new();
    for r in 0..rows {
        for c in 0..cols {
            if !grid[r][c] || seen[r * cols + c] {
                continue;
            }
            count += 1;
            seen[r * cols + c] = true;
            stack.push((r, c));
            while let Some((y, x)) = stack.pop() {
                let mut visit = |ny: usize, nx: usize| {
                    if grid[ny][nx] && !seen[ny * cols + nx] {
                        seen[ny * cols + nx] = true;
                        stack.push((ny, nx));
                    }
                };
                if y > 0 {
                    visit(y - 1, x);
                }
                if y + 1 < rows {
                    visit(y + 1, x);
                }
                if x > 0 {
                    visit(y, x - 1);
                }
                if x + 1 < cols {
                    visit(y, x + 1);
                }
            }
        }
    }
    count
}
