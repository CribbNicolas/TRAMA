#[derive(Debug, Clone, PartialEq)]
pub struct GameResult {
    pub status: String,
    pub cards: i64,
    pub tricks: i64,
}

pub fn simulate_game(player_a: Vec<String>, player_b: Vec<String>) -> GameResult {
    use std::collections::{HashSet, VecDeque};
    fn payment(card: &str) -> i64 {
        match card {
            "J" => 1,
            "Q" => 2,
            "K" => 3,
            "A" => 4,
            _ => 0,
        }
    }
    let mut decks: [VecDeque<String>; 2] = [player_a.into_iter().collect(), player_b.into_iter().collect()];
    let (mut starter, mut cards, mut tricks) = (0usize, 0i64, 0i64);
    let mut seen: HashSet<Vec<String>> = HashSet::new();
    loop {
        let mut key: Vec<String> = Vec::new();
        for deck in &decks {
            key.push(deck.iter().map(|c| if payment(c) > 0 { c.as_str() } else { "N" }).collect::<Vec<_>>().join(" "));
        }
        if !seen.insert(key) {
            return GameResult { status: "loop".to_string(), cards, tricks };
        }
        let mut pile: Vec<String> = Vec::new();
        let (mut turn, mut owed, mut last) = (starter, 0i64, starter);
        let winner = loop {
            let Some(card) = decks[turn].pop_front() else { break 1 - turn };
            cards += 1;
            let value = payment(&card);
            pile.push(card);
            if value > 0 {
                owed = value;
                last = turn;
                turn = 1 - turn;
            } else if owed > 0 {
                owed -= 1;
                if owed == 0 {
                    break last;
                }
            } else {
                turn = 1 - turn;
            }
        };
        decks[winner].extend(pile);
        tricks += 1;
        starter = winner;
        if decks[1 - winner].is_empty() {
            return GameResult { status: "finished".to_string(), cards, tricks };
        }
    }
}
