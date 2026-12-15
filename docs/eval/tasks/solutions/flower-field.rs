pub fn annotate(garden: Vec<String>) -> Vec<String> {
    let cells: Vec<Vec<char>> = garden.iter().map(|r| r.chars().collect()).collect();
    let rows = cells.len() as i64;
    (0..rows)
        .map(|r| {
            (0..cells[r as usize].len() as i64)
                .map(|c| {
                    if cells[r as usize][c as usize] == '*' {
                        return '*';
                    }
                    let mut count = 0;
                    for dr in -1..=1i64 {
                        for dc in -1..=1i64 {
                            let (nr, nc) = (r + dr, c + dc);
                            if (dr != 0 || dc != 0) && nr >= 0 && nr < rows && nc >= 0 && (nc as usize) < cells[nr as usize].len()
                                && cells[nr as usize][nc as usize] == '*'
                            {
                                count += 1;
                            }
                        }
                    }
                    if count == 0 { ' ' } else { char::from_digit(count, 10).unwrap() }
                })
                .collect()
        })
        .collect()
}
