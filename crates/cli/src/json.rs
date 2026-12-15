//! The little JSON `trama lex --batch` needs, written here so that the binary depends on nothing
//! but `trama_core`: read one object `{"id": ..., "text": "..."}`, and write a string.

/// The `id` of one line of a batch, as the JSON text it was written as, and its `text`.
pub fn batch_input(line: &str) -> Result<(String, String), String> {
    let mut p = Parser {
        s: line.as_bytes(),
        text: line,
        i: 0,
        depth: 0,
    };
    p.space();
    p.expect(b'{')?;
    let (mut id, mut text) = (None, None);
    p.space();
    if p.peek() == Some(b'}') {
        p.i += 1;
    } else {
        loop {
            p.space();
            let key = p.string()?;
            p.space();
            p.expect(b':')?;
            p.space();
            let start = p.i;
            match key.as_str() {
                "text" => text = Some(p.string()?),
                _ => {
                    p.value()?;
                    if key == "id" {
                        id = Some(line[start..p.i].to_string());
                    }
                }
            }
            p.space();
            match p.next() {
                Some(b',') => continue,
                Some(b'}') => break,
                _ => return Err(p.error("`,` or `}`")),
            }
        }
    }
    p.space();
    if p.i != p.s.len() {
        return Err(p.error("the end of the line"));
    }
    match (id, text) {
        (Some(id), Some(text)) => Ok((id, text)),
        _ => Err("expected an object with `id` and `text`".to_string()),
    }
}

/// A string as JSON, with `"`, `\` and control characters escaped and the rest written as it is.
pub fn string(s: &str) -> String {
    let mut out = String::with_capacity(s.len() + 2);
    out.push('"');
    for c in s.chars() {
        match c {
            '"' => out.push_str("\\\""),
            '\\' => out.push_str("\\\\"),
            '\n' => out.push_str("\\n"),
            '\r' => out.push_str("\\r"),
            '\t' => out.push_str("\\t"),
            c if (c as u32) < 0x20 => out.push_str(&format!("\\u{:04x}", c as u32)),
            c => out.push(c),
        }
    }
    out.push('"');
    out
}

/// How deep arrays and objects may nest in a value that is skipped; deeper is refused, not a crash.
const MAX_DEPTH: usize = 64;

struct Parser<'a> {
    s: &'a [u8],
    text: &'a str,
    i: usize,
    depth: usize,
}

impl Parser<'_> {
    fn peek(&self) -> Option<u8> {
        self.s.get(self.i).copied()
    }

    fn next(&mut self) -> Option<u8> {
        let b = self.peek();
        self.i += 1;
        b
    }

    fn error(&self, expected: &str) -> String {
        format!("expected {expected} at byte {}", self.i)
    }

    fn space(&mut self) {
        while matches!(self.peek(), Some(b' ' | b'\t' | b'\r' | b'\n')) {
            self.i += 1;
        }
    }

    fn expect(&mut self, b: u8) -> Result<(), String> {
        if self.peek() == Some(b) {
            self.i += 1;
            Ok(())
        } else {
            Err(self.error(&format!("`{}`", b as char)))
        }
    }

    /// Skips any value. Arrays and objects nest at most `MAX_DEPTH` deep.
    fn value(&mut self) -> Result<(), String> {
        match self.peek() {
            Some(b'"') => self.string().map(|_| ()),
            Some(b'{' | b'[') => {
                if self.depth == MAX_DEPTH {
                    return Err(self.error(&format!("at most {MAX_DEPTH} levels of nesting")));
                }
                self.depth += 1;
                let result = self.container();
                self.depth -= 1;
                result
            }
            _ => self.scalar(),
        }
    }

    fn container(&mut self) -> Result<(), String> {
        let close = if self.next() == Some(b'{') {
            b'}'
        } else {
            b']'
        };
        self.space();
        if self.peek() == Some(close) {
            self.i += 1;
            return Ok(());
        }
        loop {
            self.space();
            if close == b'}' {
                self.string()?;
                self.space();
                self.expect(b':')?;
                self.space();
            }
            self.value()?;
            self.space();
            match self.next() {
                Some(b',') => continue,
                Some(c) if c == close => return Ok(()),
                _ => return Err(self.error("`,` or a closing bracket")),
            }
        }
    }

    /// `true`, `false`, `null` or a number as JSON writes it.
    fn scalar(&mut self) -> Result<(), String> {
        let start = self.i;
        while matches!(
            self.peek(),
            Some(b'-' | b'+' | b'.' | b'0'..=b'9' | b'a'..=b'z' | b'A'..=b'Z')
        ) {
            self.i += 1;
        }
        match &self.text[start..self.i] {
            "true" | "false" | "null" => Ok(()),
            n if is_number(n) => Ok(()),
            _ => Err(self.error("a value")),
        }
    }

    fn hex4(&mut self) -> Result<u32, String> {
        let digits = self
            .text
            .get(self.i..self.i + 4)
            .ok_or_else(|| self.error("four hexadecimal digits"))?;
        if !digits.bytes().all(|b| b.is_ascii_hexdigit()) {
            return Err(self.error("four hexadecimal digits"));
        }
        let value =
            u32::from_str_radix(digits, 16).map_err(|_| self.error("four hexadecimal digits"))?;
        self.i += 4;
        Ok(value)
    }

    fn string(&mut self) -> Result<String, String> {
        self.expect(b'"')?;
        let mut out = String::new();
        loop {
            let start = self.i;
            while matches!(self.peek(), Some(b) if b != b'"' && b != b'\\' && b >= 0x20) {
                self.i += 1;
            }
            out.push_str(&self.text[start..self.i]);
            match self.next() {
                Some(b'"') => return Ok(out),
                Some(b'\\') => {
                    let c = match self.next() {
                        Some(b'"') => '"',
                        Some(b'\\') => '\\',
                        Some(b'/') => '/',
                        Some(b'b') => '\u{8}',
                        Some(b'f') => '\u{c}',
                        Some(b'n') => '\n',
                        Some(b'r') => '\r',
                        Some(b't') => '\t',
                        Some(b'u') => {
                            let high = self.hex4()?;
                            let code = if (0xD800..0xDC00).contains(&high)
                                && self.text[self.i..].starts_with("\\u")
                            {
                                self.i += 2;
                                let low = self.hex4()?;
                                if (0xDC00..0xE000).contains(&low) {
                                    0x10000 + ((high - 0xD800) << 10) + (low - 0xDC00)
                                } else {
                                    return Err(self.error("a low surrogate"));
                                }
                            } else {
                                high
                            };
                            char::from_u32(code)
                                .ok_or_else(|| self.error("a Unicode scalar value"))?
                        }
                        _ => return Err(self.error("an escape")),
                    };
                    out.push(c);
                }
                _ => return Err(self.error("the end of the string")),
            }
        }
    }
}

/// `-? (0 | [1-9][0-9]*) (. [0-9]+)? ([eE] [+-]? [0-9]+)?`, the number of JSON.
fn is_number(n: &str) -> bool {
    let b = n.strip_prefix('-').unwrap_or(n).as_bytes();
    let digits = |from: usize| {
        b.get(from..).map_or(0, |rest| {
            rest.iter().take_while(|c| c.is_ascii_digit()).count()
        })
    };
    let int = digits(0);
    if int == 0 || (int > 1 && b[0] == b'0') {
        return false;
    }
    let mut i = int;
    if b.get(i) == Some(&b'.') {
        let frac = digits(i + 1);
        if frac == 0 {
            return false;
        }
        i += 1 + frac;
    }
    if matches!(b.get(i), Some(b'e' | b'E')) {
        i += 1;
        if matches!(b.get(i), Some(b'+' | b'-')) {
            i += 1;
        }
        let exp = digits(i);
        if exp == 0 {
            return false;
        }
        i += exp;
    }
    i == b.len()
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn reads_one_line_of_a_batch() {
        let (id, text) = batch_input(r#"{"id": "s-1", "text": "x = \"é\" 😀\n"}"#).unwrap();
        assert_eq!(id, "\"s-1\"");
        assert_eq!(text, "x = \"é\" 😀\n");
        let (id, _) = batch_input(r#"{"text": "", "extra": [1, {"a": null}], "id": 42}"#).unwrap();
        assert_eq!(id, "42");
    }

    #[test]
    fn refuses_what_it_cannot_read() {
        assert!(batch_input(r#"{"id": 1}"#).is_err());
        assert!(batch_input(r#"{"id": 1, "text": "\ud800"}"#).is_err());
        assert!(batch_input(r#"{"id": 1, "text": "a"} x"#).is_err());
        assert!(batch_input("not json").is_err());
    }

    #[test]
    fn refuses_what_is_not_json() {
        assert!(batch_input(r#"{"id": 1, "text": "\u+041"}"#).is_err());
        assert!(batch_input(r#"{"id": nan, "text": ""}"#).is_err());
        assert!(batch_input(r#"{"id": inf, "text": ""}"#).is_err());
        assert!(batch_input(r#"{"id": 01, "text": ""}"#).is_err());
        assert!(batch_input(r#"{"id": -1.5e3, "text": ""}"#).is_ok());
    }

    #[test]
    fn deep_nesting_is_refused_not_a_crash() {
        let line = format!(
            r#"{{"x": {}1{}, "id": 1, "text": ""}}"#,
            "[".repeat(100_000),
            "]".repeat(100_000)
        );
        assert!(batch_input(&line).is_err());
        let line = format!(
            r#"{{"x": {}1{}, "id": 1, "text": ""}}"#,
            "[".repeat(50),
            "]".repeat(50)
        );
        assert!(batch_input(&line).is_ok());
    }

    #[test]
    fn writes_a_string() {
        assert_eq!(string("a\"b\\c\nd\u{1}é"), "\"a\\\"b\\\\c\\nd\\u0001é\"");
    }
}
