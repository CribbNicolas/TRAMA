/// Checks whether the ASCII letters and digits of `text` form a case-insensitive palindrome.
pub fn is_palindrome(text: &str) -> bool {
    let mut chars = text
        .bytes()
        .filter(u8::is_ascii_alphanumeric)
        .map(|b| b.to_ascii_lowercase());
    while let (Some(front), Some(back)) = (chars.next(), chars.next_back()) {
        if front != back {
            return false;
        }
    }
    true
}
