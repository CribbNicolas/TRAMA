/// Returns the longest common prefix of all texts, compared code point by code point.
pub fn common_prefix<S: AsRef<str>>(texts: &[S]) -> String {
    let Some((first, rest)) = texts.split_first() else {
        return String::new();
    };
    let mut prefix = first.as_ref();
    for t in rest {
        let t = t.as_ref();
        let len = prefix
            .char_indices()
            .zip(t.chars())
            .find(|((_, a), b)| a != b)
            .map_or_else(|| prefix.len().min(t.len()), |((i, _), _)| i);
        prefix = &prefix[..len];
        if prefix.is_empty() {
            break;
        }
    }
    prefix.to_owned()
}
