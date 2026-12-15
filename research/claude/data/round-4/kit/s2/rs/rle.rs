use std::fmt::Write;

/// Run-length encodes `text`: each run becomes the character followed by its length.
pub fn rle(text: &str) -> String {
    let mut out = String::new();
    let mut chars = text.chars().peekable();
    while let Some(c) = chars.next() {
        let mut run = 1usize;
        while chars.next_if_eq(&c).is_some() {
            run += 1;
        }
        out.push(c);
        write!(out, "{run}").expect("writing to a String cannot fail");
    }
    out
}
