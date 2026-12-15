pub fn gamestate(board: Vec<String>) -> Result<String, String> {
    let grid: Vec<Vec<char>> = board.iter().map(|r| r.chars().collect()).collect();
    let cells: String = board.concat();
    let x = cells.matches('X').count();
    let o = cells.matches('O').count();
    if o > x {
        return Err("Wrong turn order: O started".to_string());
    }
    if x > o + 1 {
        return Err("Wrong turn order: X went twice".to_string());
    }
    let mut lines: Vec<[char; 3]> = Vec::new();
    for i in 0..3 {
        lines.push([grid[i][0], grid[i][1], grid[i][2]]);
        lines.push([grid[0][i], grid[1][i], grid[2][i]]);
    }
    lines.push([grid[0][0], grid[1][1], grid[2][2]]);
    lines.push([grid[0][2], grid[1][1], grid[2][0]]);
    let x_won = lines.iter().any(|l| l.iter().all(|c| *c == 'X'));
    let o_won = lines.iter().any(|l| l.iter().all(|c| *c == 'O'));
    if (x_won && o_won) || (x_won && x != o + 1) || (o_won && x != o) {
        return Err("Impossible board: game should have ended after the game was won".to_string());
    }
    Ok(if x_won || o_won { "win" } else if !cells.contains(' ') { "draw" } else { "ongoing" }.to_string())
}
