use std::collections::HashMap;

#[derive(Debug, Clone, PartialEq)]
pub struct Location {
    pub start: Point,
    pub end: Point,
}

#[derive(Debug, Clone, PartialEq)]
pub struct Point {
    pub column: i64,
    pub row: i64,
}

pub fn search(grid: Vec<String>, words_to_search_for: Vec<String>) -> HashMap<String, Option<Location>> {
    let cells: Vec<Vec<char>> = grid.iter().map(|r| r.chars().collect()).collect();
    words_to_search_for.into_iter().map(|w| { let found = find(&cells, &w); (w, found) }).collect()
}

fn find(cells: &[Vec<char>], word: &str) -> Option<Location> {
    let letters: Vec<char> = word.chars().collect();
    let n = letters.len() as i64;
    let directions = [(0, 1), (0, -1), (1, 0), (-1, 0), (1, 1), (1, -1), (-1, 1), (-1, -1)];
    for row in 0..cells.len() as i64 {
        for column in 0..cells[row as usize].len() as i64 {
            for (dr, dc) in directions {
                let fits = (0..n).all(|k| {
                    let (r, c) = (row + dr * k, column + dc * k);
                    r >= 0 && (r as usize) < cells.len() && c >= 0 && (c as usize) < cells[r as usize].len()
                        && cells[r as usize][c as usize] == letters[k as usize]
                });
                if fits {
                    return Some(Location {
                        start: Point { column: column + 1, row: row + 1 },
                        end: Point { column: column + dc * (n - 1) + 1, row: row + dr * (n - 1) + 1 },
                    });
                }
            }
        }
    }
    None
}
