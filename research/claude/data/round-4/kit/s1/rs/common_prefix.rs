/// Returns the longest common prefix of all `texts`, compared code point by code point.
pub fn common_prefix<S: AsRef<str>>(texts: &[S]) -> String {
    let Some((first, rest)) = texts.split_first() else {
        return String::new();
    };
    let first = first.as_ref();
    let mut end = first.len();
    for t in rest {
        let t = t.as_ref();
        end = first[..end]
            .char_indices()
            .zip(t.chars())
            .find(|((_, a), b)| a != b)
            .map_or_else(|| end.min(t.len()), |((i, _), _)| i);
        if end == 0 {
            break;
        }
    }
    first[..end].to_string()
}
