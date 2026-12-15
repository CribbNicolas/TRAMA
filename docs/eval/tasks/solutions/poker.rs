fn rank(card: &str) -> i64 {
    match &card[..card.len() - 1] {
        "J" => 11,
        "Q" => 12,
        "K" => 13,
        "A" => 14,
        n => n.parse().unwrap(),
    }
}

fn score(hand: &str) -> (i64, Vec<i64>) {
    let cards: Vec<&str> = hand.split_whitespace().collect();
    let mut ranks: Vec<i64> = cards.iter().map(|c| rank(c)).collect();
    ranks.sort_unstable_by(|a, b| b.cmp(a));
    if ranks == vec![14, 5, 4, 3, 2] {
        ranks = vec![5, 4, 3, 2, 1];
    }
    let flush = cards.iter().all(|c| c.chars().last() == cards[0].chars().last());
    let mut distinct = ranks.clone();
    distinct.dedup();
    let straight = distinct.len() == 5 && ranks[0] - ranks[4] == 4;
    let mut groups: Vec<(i64, i64)> = distinct.iter().map(|r| (ranks.iter().filter(|x| *x == r).count() as i64, *r)).collect();
    groups.sort_unstable_by(|a, b| b.cmp(a));
    let counts: Vec<i64> = groups.iter().map(|g| g.0).collect();
    let order: Vec<i64> = groups.iter().map(|g| g.1).collect();
    let kind = if straight && flush {
        8
    } else if counts == [4, 1] {
        7
    } else if counts == [3, 2] {
        6
    } else if flush {
        5
    } else if straight {
        4
    } else if counts == [3, 1, 1] {
        3
    } else if counts == [2, 2, 1] {
        2
    } else if counts == [2, 1, 1, 1] {
        1
    } else {
        0
    };
    (kind, order)
}

pub fn best_hands(hands: Vec<String>) -> Vec<String> {
    let scores: Vec<(i64, Vec<i64>)> = hands.iter().map(|h| score(h)).collect();
    let best = scores.iter().max().unwrap().clone();
    hands.into_iter().zip(scores).filter(|(_, s)| *s == best).map(|(h, _)| h).collect()
}
