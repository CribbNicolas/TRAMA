pub fn tick(matrix: Vec<Vec<i64>>) -> Vec<Vec<i64>> {
    let rows = matrix.len() as i64;
    (0..rows)
        .map(|r| {
            (0..matrix[r as usize].len() as i64)
                .map(|c| {
                    let mut alive = 0;
                    for dr in -1..=1i64 {
                        for dc in -1..=1i64 {
                            let (nr, nc) = (r + dr, c + dc);
                            if (dr != 0 || dc != 0) && nr >= 0 && nr < rows && nc >= 0 && (nc as usize) < matrix[nr as usize].len() {
                                alive += matrix[nr as usize][nc as usize];
                            }
                        }
                    }
                    if alive == 3 || (alive == 2 && matrix[r as usize][c as usize] == 1) { 1 } else { 0 }
                })
                .collect()
        })
        .collect()
}
