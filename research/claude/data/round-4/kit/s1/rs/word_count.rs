/// Counts maximal runs of characters other than space, tab and newline.
pub fn word_count(text: &str) -> usize {
    text.split([' ', '\t', '\n'])
        .filter(|w| !w.is_empty())
        .count()
}
