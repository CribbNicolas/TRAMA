#[derive(Debug, Clone, PartialEq)]
pub struct GameState {
    pub state: String,
    pub masked_word: String,
    pub remaining_failures: i64,
}

pub fn guess(word: String, guesses: Vec<String>) -> Result<GameState, String> {
    let mut found: Vec<char> = Vec::new();
    let mut remaining = 9i64;
    let mut state = "Ongoing";
    for letter in guesses {
        match state {
            "Win" => return Err("cannot guess after the game is won".to_string()),
            "Lose" => return Err("cannot guess after the game is lost".to_string()),
            _ => {}
        }
        let c = letter.chars().next().unwrap_or(' ');
        if word.contains(c) && !found.contains(&c) {
            found.push(c);
            if word.chars().all(|w| found.contains(&w)) {
                state = "Win";
            }
        } else if remaining == 0 {
            state = "Lose";
        } else {
            remaining -= 1;
        }
    }
    let masked: String = word.chars().map(|c| if found.contains(&c) { c } else { '_' }).collect();
    Ok(GameState { state: state.to_string(), masked_word: masked, remaining_failures: remaining })
}
