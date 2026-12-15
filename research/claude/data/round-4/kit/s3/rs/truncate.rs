/// Shortens `text` to `n` code points followed by `...` when it is longer than `n`.
pub fn truncate(text: &str, n: usize) -> String {
    match text.char_indices().nth(n) {
        Some((end, _)) => format!("{}...", &text[..end]),
        None => text.to_string(),
    }
}
