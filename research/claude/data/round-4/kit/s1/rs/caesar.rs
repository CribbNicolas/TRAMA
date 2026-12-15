/// Shifts every ASCII letter `k` places forward (backward when negative), keeping case.
pub fn caesar(text: &str, k: i64) -> String {
    let shift = k.rem_euclid(26) as u8;
    text.chars()
        .map(|c| {
            let base = match c {
                'a'..='z' => b'a',
                'A'..='Z' => b'A',
                _ => return c,
            };
            ((c as u8 - base + shift) % 26 + base) as char
        })
        .collect()
}
