pub fn edit_distance(a: &str, b: &str) -> usize {
    let t: Vec<char> = b.chars().collect();
    let mut prev: Vec<usize> = (0..=t.len()).collect();
    let mut row = vec![0; t.len() + 1];
    for (i, x) in a.chars().enumerate() {
        row[0] = i + 1;
        for (j, &y) in t.iter().enumerate() {
            let cost = if x == y { 0 } else { 1 };
            row[j + 1] = (prev[j + 1] + 1).min(row[j] + 1).min(prev[j] + cost);
        }
        std::mem::swap(&mut prev, &mut row);
    }
    prev[t.len()]
}
