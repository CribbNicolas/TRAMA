/// Returns the longest common prefix of `texts`, compared code point by code point.
pub fn common_prefix<S: AsRef<str>>(texts: &[S]) -> String {
    let Some((first, rest)) = texts.split_first() else {
        return String::new();
    };
    let first = first.as_ref();
    let mut end = first.len();
    for text in rest {
        end = first[..end]
            .chars()
            .zip(text.as_ref().chars())
            .take_while(|(a, b)| a == b)
            .map(|(a, _)| a.len_utf8())
            .sum();
        if end == 0 {
            break;
        }
    }
    first[..end].to_string()
}
