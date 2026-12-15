pub fn score(dice: Vec<i64>, category: String) -> i64 {
    let count = |f: i64| dice.iter().filter(|d| **d == f).count() as i64;
    let mut counts: Vec<i64> = (1..=6).map(count).filter(|c| *c > 0).collect();
    counts.sort_unstable_by(|a, b| b.cmp(a));
    let total: i64 = dice.iter().sum();
    let mut sorted = dice.clone();
    sorted.sort_unstable();
    match category.as_str() {
        "ones" => count(1),
        "twos" => 2 * count(2),
        "threes" => 3 * count(3),
        "fours" => 4 * count(4),
        "fives" => 5 * count(5),
        "sixes" => 6 * count(6),
        "full house" => if counts == vec![3, 2] { total } else { 0 },
        "four of a kind" => (1..=6).find(|f| count(*f) >= 4).map_or(0, |f| 4 * f),
        "little straight" => if sorted == vec![1, 2, 3, 4, 5] { 30 } else { 0 },
        "big straight" => if sorted == vec![2, 3, 4, 5, 6] { 30 } else { 0 },
        "choice" => total,
        "yacht" => if counts == vec![5] { 50 } else { 0 },
        _ => 0,
    }
}
