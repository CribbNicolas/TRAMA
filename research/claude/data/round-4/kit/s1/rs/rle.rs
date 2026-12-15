use std::fmt::Write;

/// Run-length encodes `text`: each maximal run becomes the letter followed by its length.
pub fn rle(text: &str) -> String {
    let mut out = String::new();
    let mut chars = text.chars().peekable();
    while let Some(c) = chars.next() {
        let mut len = 1usize;
        while chars.peek() == Some(&c) {
            chars.next();
            len += 1;
        }
        out.push(c);
        write!(out, "{len}").expect("writing to a String cannot fail");
    }
    out
}
