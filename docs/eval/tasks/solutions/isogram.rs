pub fn is_isogram(phrase: String) -> bool {
    let mut seen = std::collections::HashSet::new();
    phrase.chars().filter(|c| c.is_alphabetic()).all(|c| seen.insert(c.to_lowercase().to_string()))
}
