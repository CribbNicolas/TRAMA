use std::collections::HashMap;

pub fn solve(puzzle: String) -> Option<HashMap<String, i64>> {
    let (left, right) = puzzle.split_once("==")?;
    let words: Vec<&str> = left.split('+').map(|w| w.trim()).collect();
    let result = right.trim();
    let mut weight: HashMap<char, i64> = HashMap::new();
    let mut leading: Vec<char> = Vec::new();
    for (word, sign) in words.iter().map(|w| (*w, 1i64)).chain(std::iter::once((result, -1i64))) {
        let mut power = 1i64;
        for letter in word.chars().rev() {
            *weight.entry(letter).or_insert(0) += sign * power;
            power *= 10;
        }
        if word.len() > 1 {
            leading.push(word.chars().next().unwrap());
        }
    }
    let mut letters: Vec<char> = weight.keys().copied().collect();
    letters.sort_by_key(|l| (-weight[l].abs(), *l));
    if letters.len() > 10 {
        return None;
    }
    let coefficients: Vec<i64> = letters.iter().map(|l| weight[l]).collect();
    let mut reach = vec![0i64; letters.len() + 1];
    for i in (0..letters.len()).rev() {
        reach[i] = reach[i + 1] + coefficients[i].abs() * 9;
    }
    let lead: Vec<bool> = letters.iter().map(|l| leading.contains(l)).collect();
    let mut chosen = vec![0i64; letters.len()];
    let mut used = [false; 10];
    fn place(i: usize, total: i64, c: &[i64], reach: &[i64], lead: &[bool], chosen: &mut Vec<i64>, used: &mut [bool; 10]) -> bool {
        if i == c.len() {
            return total == 0;
        }
        if total.abs() > reach[i] {
            return false;
        }
        for digit in 0..10 {
            if used[digit] || (digit == 0 && lead[i]) {
                continue;
            }
            used[digit] = true;
            chosen[i] = digit as i64;
            if place(i + 1, total + c[i] * digit as i64, c, reach, lead, chosen, used) {
                return true;
            }
            used[digit] = false;
        }
        false
    }
    if place(0, 0, &coefficients, &reach, &lead, &mut chosen, &mut used) {
        Some(letters.iter().zip(chosen.iter()).map(|(l, d)| (l.to_string(), *d)).collect())
    } else {
        None
    }
}
