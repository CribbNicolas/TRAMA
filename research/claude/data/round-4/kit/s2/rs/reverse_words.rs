/// Returns the space-separated words of `text` in reverse order, joined by single spaces.
pub fn reverse_words(text: &str) -> String {
    text.split(' ')
        .filter(|w| !w.is_empty())
        .rev()
        .collect::<Vec<_>>()
        .join(" ")
}
