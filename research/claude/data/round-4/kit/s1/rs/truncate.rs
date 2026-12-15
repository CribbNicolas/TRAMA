/// Returns `text` unchanged if it has at most `n` code points, otherwise its first `n`
/// code points followed by "...".
pub fn truncate(text: &str, n: usize) -> String {
    match text.char_indices().nth(n) {
        None => text.to_string(),
        Some((end, _)) => {
            let mut out = String::with_capacity(end + 3);
            out.push_str(&text[..end]);
            out.push_str("...");
            out
        }
    }
}
