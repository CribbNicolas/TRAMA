/// Whether the ASCII letters and digits of `text` read the same both ways, ignoring case.
pub fn is_palindrome(text: &str) -> bool {
    let mut it = text
        .bytes()
        .filter(u8::is_ascii_alphanumeric)
        .map(|b| b.to_ascii_lowercase());
    loop {
        match (it.next(), it.next_back()) {
            (Some(a), Some(b)) if a != b => return false,
            (Some(_), Some(_)) => {}
            _ => return true,
        }
    }
}
