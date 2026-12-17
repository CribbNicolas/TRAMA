//! The lexer: text in; tokens, comments and diagnostics out.
//!
//! It follows the reference in `tools/check_examples.py`, which `tools/check_lexer.py` compares it
//! with token by token. At each position the reference tries its alternatives in order: whitespace,
//! a line break, a comment, `--`, a duration, a float, an integer, a string, a hash, a hole, a name,
//! a type name, an operator. Only alternatives that can start with the same character compete, so
//! each kind of token has its own function here and the order matters only within one character:
//! duration before float before integer, comment before `/`, `--` before `-`, hash before `@`.
//!
//! Like the reference, it stops at the first error. Comments are not tokens, but are kept in order,
//! with whether each is documentation (`///`), for the formatter and the tool surface.

use crate::diagnostic::{Applicability, Code, Diagnostic, Fix};
use crate::source::Span;

/// The words the parser reads as keywords (TRAMA-01 §2).
pub const KEYWORDS: &[&str] = &[
    "fn", "type", "law", "plan", "tool", "let", "var", "if", "else", "match", "for", "in", "while",
    "break", "continue", "return", "fail", "try", "catch", "with", "implies", "distinct", "true",
    "false",
];

/// Operators of two characters, tried before the single ones, in the reference's order.
const OPERATORS_2: &[&str] = &[
    "|>", "=>", "->", "==", "!=", "<=", ">=", "&&", "||", "+=", "-=", "*=", "/=",
];
const OPERATORS_1: &[u8] = b"()[]{},:.=+-*/%<>!|;#@";
const DURATION_UNITS: &[&str] = &["ms", "min", "s", "h", "d"];
const ESCAPES: &[char] = &['"', '\\', 'n', 't', 'r', '{', '}'];
/// What may come where a character starts no token: what starts a token, or what separates two.
const EXPECTED_TOKEN: &str =
    "an ASCII letter or digit, `_`, `\"`, `?`, `@`, an operator, a space or a line end";
const ESCAPE_LIST: &str = "`\\\"` `\\\\` `\\n` `\\t` `\\r` `\\{` `\\}` `\\u{XXXX}`";
const UNIT_LIST: &str = "`ms`, `s`, `min`, `h` and `d`";

/// Unicode's category Cf, as of Unicode 16.0, as ranges. The reference holds the same table
/// (`FORMAT` in `tools/check_examples.py`), and `tools/check_lexer.py` compares the two on every one.
const FORMAT: &[(u32, u32)] = &[
    (0x00AD, 0x00AD),
    (0x0600, 0x0605),
    (0x061C, 0x061C),
    (0x06DD, 0x06DD),
    (0x070F, 0x070F),
    (0x0890, 0x0891),
    (0x08E2, 0x08E2),
    (0x180E, 0x180E),
    (0x200B, 0x200F),
    (0x202A, 0x202E),
    (0x2060, 0x2064),
    (0x2066, 0x206F),
    (0xFEFF, 0xFEFF),
    (0xFFF9, 0xFFFB),
    (0x110BD, 0x110BD),
    (0x110CD, 0x110CD),
    (0x13430, 0x1343F),
    (0x1BCA0, 0x1BCA3),
    (0x1D173, 0x1D17A),
    (0xE0001, 0xE0001),
    (0xE0020, 0xE007F),
];

/// Unicode's category Cf.
pub fn is_format(c: char) -> bool {
    FORMAT
        .iter()
        .any(|&(low, high)| (low..=high).contains(&(c as u32)))
}

/// The characters that reorder text on screen (TRAMA-01 §2, "Text that reorders").
pub fn reorders(c: char) -> bool {
    matches!(c as u32, 0x202A..=0x202E | 0x2066..=0x2069)
}

/// A character a string holds only as an escape: Cc, Cf, Zl and Zp (TRAMA-01 §2).
pub fn hidden_in_string(c: char) -> bool {
    c.is_control() || is_format(c) || matches!(c, '\u{2028}' | '\u{2029}')
}

/// What a comment may not hold: Cc but the tab, Zl, Zp, and the characters that reorder text.
fn refused_in_comment(c: char) -> bool {
    (c.is_control() && c != '\t') || matches!(c, '\u{2028}' | '\u{2029}') || reorders(c)
}

fn why_refused(c: char) -> &'static str {
    if reorders(c) {
        "it reorders the text a reviewer sees"
    } else if matches!(c, '\u{2028}' | '\u{2029}') {
        "an editor shows it as a line break"
    } else {
        "a reviewer cannot see it"
    }
}

/// How a string writes a character it may not hold raw.
pub fn escape_of(c: char) -> String {
    match c {
        '\t' => "\\t".to_string(),
        '\r' => "\\r".to_string(),
        '\n' => "\\n".to_string(),
        c => format!("\\u{{{:X}}}", c as u32),
    }
}

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum TokenKind {
    Duration,
    Float,
    Int,
    String,
    Hash,
    Hole,
    Name,
    TypeName,
    Op,
    Kw,
    Eof,
}

impl TokenKind {
    /// The name the reference gives the kind.
    pub fn as_str(self) -> &'static str {
        match self {
            TokenKind::Duration => "duration",
            TokenKind::Float => "float",
            TokenKind::Int => "int",
            TokenKind::String => "string",
            TokenKind::Hash => "hash",
            TokenKind::Hole => "hole",
            TokenKind::Name => "name",
            TokenKind::TypeName => "typename",
            TokenKind::Op => "op",
            TokenKind::Kw => "kw",
            TokenKind::Eof => "eof",
        }
    }
}

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub struct Token {
    pub kind: TokenKind,
    pub span: Span,
    /// Whether a line break came between the previous token and this one; always set on `Eof`.
    pub newline_before: bool,
}

impl Token {
    pub fn text<'a>(&self, source: &'a str) -> &'a str {
        &source[self.span.start..self.span.end]
    }
}

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub struct Comment {
    pub span: Span,
    /// A comment that starts with exactly three slashes: `///`, but not `////`.
    pub doc: bool,
}

#[derive(Debug, Default)]
pub struct Lexed {
    /// Every token, ending with `Eof` when the text has no error.
    pub tokens: Vec<Token>,
    pub comments: Vec<Comment>,
    /// At most one: the lexer stops at the first error, as the reference does.
    pub diagnostics: Vec<Diagnostic>,
}

/// Splits a text into tokens.
pub fn lex(text: &str) -> Lexed {
    Lexer {
        text,
        bytes: text.as_bytes(),
        out: Lexed::default(),
        newline: false,
    }
    .run()
}

struct Lexer<'a> {
    text: &'a str,
    bytes: &'a [u8],
    out: Lexed,
    newline: bool,
}

fn is_word(byte: Option<&u8>) -> bool {
    matches!(byte, Some(b) if b.is_ascii_alphanumeric() || *b == b'_')
}

impl<'a> Lexer<'a> {
    fn at(&self, pos: usize) -> Option<u8> {
        self.bytes.get(pos).copied()
    }

    fn run(mut self) -> Lexed {
        let mut pos = 0;
        if self.text.starts_with('\u{FEFF}') {
            self.out.diagnostics.push(Diagnostic::error(
                Code(1001),
                Span::new(0, 3),
                "`\u{FEFF}` (U+FEFF)",
                "a text without a byte order mark",
                "the text starts with a byte order mark (U+FEFF): remove it; TRAMA text is UTF-8 without one",
            ));
            return self.out;
        }
        while pos < self.bytes.len() {
            match self.step(pos) {
                Ok(next) => pos = next,
                Err(diagnostic) => {
                    self.out.diagnostics.push(*diagnostic);
                    return self.out;
                }
            }
        }
        self.out.tokens.push(Token {
            kind: TokenKind::Eof,
            span: Span::new(pos, pos),
            newline_before: true,
        });
        self.out
    }

    /// Reads what starts at `pos` and returns where the next thing starts.
    fn step(&mut self, pos: usize) -> Result<usize, Box<Diagnostic>> {
        let byte = self.bytes[pos];
        let next = self.at(pos + 1);
        match byte {
            b' ' | b'\t' => {
                let mut end = pos + 1;
                while matches!(self.at(end), Some(b' ' | b'\t')) {
                    end += 1;
                }
                Ok(end)
            }
            b'\n' => {
                self.newline = true;
                Ok(pos + 1)
            }
            b'\r' if next == Some(b'\n') => {
                self.newline = true;
                Ok(pos + 2)
            }
            b'\r' => fail(Diagnostic::error(
                Code(1001),
                Span::new(pos, pos + 1),
                "`\\r` (U+000D)",
                "`\\n` or `\\r\\n`",
                "a carriage return (U+000D) not followed by a line feed: a line ends with `\\n` or `\\r\\n`",
            )),
            b'/' if next == Some(b'/') => self.comment(pos),
            b'-' if next == Some(b'-') => fail(double_minus(pos)),
            b'0'..=b'9' => self.number(pos),
            b'"' => match self.string_end(pos) {
                Some(end) => {
                    self.check_string(pos, end)?;
                    Ok(self.push(TokenKind::String, pos, end))
                }
                None => fail(unclosed_string(pos)),
            },
            b'@' => match self.hash_end(pos)? {
                Some(end) => Ok(self.push(TokenKind::Hash, pos, end)),
                None => Ok(self.push(TokenKind::Op, pos, pos + 1)),
            },
            b'?' => {
                let end = if matches!(next, Some(b'a'..=b'z' | b'_')) {
                    self.name_end(pos + 1)
                } else {
                    pos + 1
                };
                Ok(self.push(TokenKind::Hole, pos, end))
            }
            b'a'..=b'z' | b'_' => {
                let end = self.name_end(pos);
                let kind = if KEYWORDS.contains(&&self.text[pos..end]) {
                    TokenKind::Kw
                } else {
                    TokenKind::Name
                };
                Ok(self.push(kind, pos, end))
            }
            b'A'..=b'Z' => {
                let mut end = pos + 1;
                while matches!(self.at(end), Some(b) if b.is_ascii_alphanumeric()) {
                    end += 1;
                }
                Ok(self.push(TokenKind::TypeName, pos, end))
            }
            _ => {
                if let Some(op) = OPERATORS_2
                    .iter()
                    .find(|op| self.text[pos..].starts_with(*op))
                {
                    return Ok(self.push(TokenKind::Op, pos, pos + op.len()));
                }
                if OPERATORS_1.contains(&byte) {
                    return Ok(self.push(TokenKind::Op, pos, pos + 1));
                }
                fail(self.unexpected(pos))
            }
        }
    }

    fn push(&mut self, kind: TokenKind, start: usize, end: usize) -> usize {
        self.out.tokens.push(Token {
            kind,
            span: Span::new(start, end),
            newline_before: self.newline,
        });
        self.newline = false;
        end
    }

    fn comment(&mut self, pos: usize) -> Result<usize, Box<Diagnostic>> {
        let mut end = self.text[pos..]
            .find('\n')
            .map_or(self.bytes.len(), |i| pos + i);
        if end > pos && self.bytes[end - 1] == b'\r' && self.at(end) == Some(b'\n') {
            end -= 1; // the `\r` of a `\r\n`
        }
        if let Some((i, c)) = self.text[pos..end]
            .char_indices()
            .find(|&(_, c)| refused_in_comment(c))
        {
            let at = pos + i;
            return fail(Diagnostic::error(
                Code(1019),
                Span::new(at, at + c.len_utf8()),
                format!("U+{:04X}", c as u32),
                "a character a reviewer can see",
                format!(
                    "U+{:04X} cannot be in a comment: {}; remove it",
                    c as u32,
                    why_refused(c)
                ),
            ));
        }
        // Exactly three slashes: four or more are a plain comment, as in Rust, often a separator.
        let body = &self.text[pos..end];
        let doc = body.starts_with("///") && !body.starts_with("////");
        self.out.comments.push(Comment {
            span: Span::new(pos, end),
            doc,
        });
        Ok(end)
    }

    fn name_end(&self, pos: usize) -> usize {
        let mut end = pos + 1;
        while matches!(self.at(end), Some(b'a'..=b'z' | b'0'..=b'9' | b'_')) {
            end += 1;
        }
        end
    }

    /// The end of `[0-9][0-9_]*` from `pos`, where a digit is.
    fn digits_end(&self, pos: usize) -> usize {
        let mut end = pos + 1;
        while matches!(self.at(end), Some(b'0'..=b'9' | b'_')) {
            end += 1;
        }
        end
    }

    /// A number, a float or a duration (TRAMA-01 §2), or T1014 or T1017.
    fn number(&mut self, pos: usize) -> Result<usize, Box<Diagnostic>> {
        let after_dot = matches!(self.out.tokens.last(), Some(t) if t.kind == TokenKind::Op && t.text(self.text) == ".");
        if after_dot {
            // A tuple index: digits only, and not refused for a leading zero.
            let mut end = pos;
            while matches!(self.at(end), Some(b'0'..=b'9')) {
                end += 1;
            }
            if is_word(self.bytes.get(end)) {
                return fail(self.number_error(
                    end,
                    format!(
                        "after `.` only a field name or a plain integer is read, and `{}` is followed by `{}`: a tuple index is digits only",
                        &self.text[pos..end],
                        self.bytes[end] as char
                    ),
                ));
            }
            return Ok(self.push(TokenKind::Int, pos, end));
        }
        let (mut kind, mut end) = (TokenKind::Int, self.digits_end(pos));
        if let Some(unit) = DURATION_UNITS
            .iter()
            .find(|u| self.text[end..].starts_with(*u))
        {
            (kind, end) = (TokenKind::Duration, end + unit.len());
        } else {
            if self.at(end) == Some(b'.') && matches!(self.at(end + 1), Some(b'0'..=b'9')) {
                (kind, end) = (TokenKind::Float, self.digits_end(end + 1));
            }
            if matches!(self.at(end), Some(b'e' | b'E')) {
                let mut k = end + 1;
                if matches!(self.at(k), Some(b'+' | b'-')) {
                    k += 1;
                }
                if matches!(self.at(k), Some(b'0'..=b'9')) {
                    while matches!(self.at(k), Some(b'0'..=b'9')) {
                        k += 1;
                    }
                    (kind, end) = (TokenKind::Float, k);
                }
            }
        }
        let digits = self.text[pos..end]
            .find(|c: char| !c.is_ascii_digit() && c != '_')
            .map_or(end, |i| pos + i);
        self.check_leading_zero(pos, digits, end)?;
        if let Some(k) = (pos..end)
            .find(|&k| self.bytes[k] == b'_' && !matches!(self.at(k + 1), Some(b'0'..=b'9')))
        {
            return fail(self.number_error(
                k,
                "`_` stands only between two digits in a number: `1_000`".into(),
            ));
        }
        if is_word(self.bytes.get(end)) {
            let c = self.bytes[end] as char;
            let why = if kind == TokenKind::Float
                && DURATION_UNITS
                    .iter()
                    .any(|u| self.text[end..].starts_with(*u))
            {
                "a duration is an integer with a unit: `1500ms`, not `1.5s`".to_string()
            } else if matches!(c, 'e' | 'E') {
                "an exponent is `e` and digits: `1.5e3`".to_string()
            } else {
                format!(
                    "put a space or an operator between them; the units of a duration are {UNIT_LIST}"
                )
            };
            return fail(
                self.number_error(end, format!("a number cannot be followed by `{c}`: {why}")),
            );
        }
        if kind == TokenKind::Int
            && self.at(end) == Some(b'.')
            && matches!(self.at(end + 1), Some(b'e' | b'E'))
            && matches!(self.at(end + 2), Some(b'0'..=b'9' | b'+' | b'-'))
        {
            let text = &self.text[pos..end];
            let e = self.bytes[end + 1] as char;
            return fail(self.number_error(
                end,
                format!(
                    "an exponent needs digits before it, not `.`: write `{text}.0{e}` or `{text}{e}`"
                ),
            ));
        }
        Ok(self.push(kind, pos, end))
    }

    /// T1017 at the character `at`, which is ASCII.
    fn number_error(&self, at: usize, message: String) -> Diagnostic {
        Diagnostic::error(
            Code(1017),
            Span::new(at, at + 1),
            format!("`{}`", self.bytes[at] as char),
            "the end of the number",
            message,
        )
    }

    /// T1014: a number may not start with `0` followed by a digit or `_`.
    fn check_leading_zero(
        &self,
        pos: usize,
        digits: usize,
        end: usize,
    ) -> Result<(), Box<Diagnostic>> {
        if self.bytes[pos] != b'0' || !matches!(self.at(pos + 1), Some(b'0'..=b'9' | b'_')) {
            return Ok(());
        }
        let written = &self.text[pos..digits];
        let plain: String = written.chars().filter(|c| *c != '_').collect();
        let trimmed = plain.trim_start_matches('0');
        let decimal = if trimmed.is_empty() { "0" } else { trimmed };
        let octal = if trimmed.len() > 1 && trimmed.len() <= 42 && trimmed.bytes().all(|b| b < b'8')
        {
            u128::from_str_radix(trimmed, 8)
                .ok()
                .map(|v| format!(", or {v} as the octal number some languages read"))
        } else {
            None
        };
        let meaning = match octal {
            Some(octal) => format!("could mean {decimal}{octal}"),
            None => format!("reads as {decimal}"),
        };
        let rest = &self.text[digits..end];
        fail(Diagnostic::error(
            Code(1014),
            Span::new(pos, end),
            format!("`{}`", &self.text[pos..end]),
            "a number without a leading zero",
            format!(
                "a number cannot start with `0` followed by a digit or `_`: `{written}` {meaning}; write `{decimal}{rest}`"
            ),
        ))
    }

    /// The end of a string that starts at `pos`, or `None` if it is not closed on its line.
    fn string_end(&self, pos: usize) -> Option<usize> {
        let mut i = pos + 1;
        loop {
            match self.at(i)? {
                b'"' => return Some(i + 1),
                b'\n' => return None,
                b'\\' => {
                    let escaped = self.text[i + 1..].chars().next()?;
                    if escaped == '\n' {
                        return None;
                    }
                    i += 1 + escaped.len_utf8();
                }
                _ => i += self.text[i..].chars().next()?.len_utf8(),
            }
        }
    }

    /// T1015: every escape in a string is on the list of TRAMA-01 §2; T1019: no character is raw
    /// that must be an escape.
    fn check_string(&self, start: usize, end: usize) -> Result<(), Box<Diagnostic>> {
        let chars: Vec<(usize, char)> = self.text[start..end]
            .char_indices()
            .map(|(i, c)| (start + i, c))
            .collect();
        let mut i = 1;
        while i + 1 < chars.len() {
            if chars[i].1 != '\\' {
                let (at, c) = chars[i];
                if hidden_in_string(c) {
                    let mut diagnostic = Diagnostic::error(
                        Code(1019),
                        Span::new(at, at + c.len_utf8()),
                        format!("U+{:04X}", c as u32),
                        "an escape",
                        format!(
                            "U+{:04X} cannot be written raw in a string: {}; write `{}`",
                            c as u32,
                            why_refused(c),
                            escape_of(c)
                        ),
                    );
                    diagnostic.fix = Some(Fix::one(
                        Span::new(at, at + c.len_utf8()),
                        escape_of(c),
                        format!("write `{}`", escape_of(c)),
                        Applicability::Safe,
                    ));
                    return fail(diagnostic);
                }
                i += 1;
                continue;
            }
            let at = chars[i].0;
            let next = chars[i + 1].1;
            if next == 'u' {
                let rest = &self.text[chars[i + 1].0..end];
                let Some(len) = unicode_escape_len(rest) else {
                    return fail(Diagnostic::error(
                        Code(1015),
                        Span::new(at, at + 2),
                        "`\\u`",
                        "one to six hexadecimal digits in braces",
                        "`\\u` takes one to six hexadecimal digits in braces: `\\u{41}`",
                    ));
                };
                let escape = &rest[..len];
                let value = u32::from_str_radix(&escape[2..len - 1], 16).unwrap_or(u32::MAX);
                if value > 0x10FFFF || (0xD800..=0xDFFF).contains(&value) {
                    return fail(Diagnostic::error(
                        Code(1015),
                        Span::new(at, at + 1 + len),
                        format!("`\\{escape}`"),
                        "a Unicode scalar value",
                        format!(
                            "`\\{escape}` is not a Unicode scalar value: text holds U+0000 to U+D7FF and U+E000 to U+10FFFF"
                        ),
                    ));
                }
                i += 1 + len; // every character of `u{…}` is ASCII
                continue;
            }
            if !ESCAPES.contains(&next) {
                let rest = &self.text[chars[i + 1].0..end];
                let fix = match rest.get(1..3) {
                    Some(hex)
                        if rest.starts_with('x') && hex.bytes().all(|b| b.is_ascii_hexdigit()) =>
                    {
                        format!(
                            "; for this character write `\\u{{{}}}`",
                            hex.to_ascii_uppercase()
                        )
                    }
                    _ => String::new(),
                };
                return fail(Diagnostic::error(
                    Code(1015),
                    Span::new(at, chars[i + 1].0 + next.len_utf8()),
                    format!("`\\{next}`"),
                    "an escape on the list",
                    format!(
                        "unknown escape `\\{next}` in a string: the escapes are {ESCAPE_LIST}{fix}"
                    ),
                ));
            }
            i += 2;
        }
        Ok(())
    }

    /// The end of a hash `@` and four or more lowercase hexadecimal digits; `None` with fewer, and
    /// the `@` is an operator; T1018 when a letter, a digit or `_` follows them.
    fn hash_end(&self, pos: usize) -> Result<Option<usize>, Box<Diagnostic>> {
        let mut end = pos + 1;
        while matches!(self.at(end), Some(b'0'..=b'9' | b'a'..=b'f')) {
            end += 1;
        }
        if end - pos <= 4 {
            return Ok(None);
        }
        if is_word(self.bytes.get(end)) {
            let c = self.bytes[end] as char;
            return fail(Diagnostic::error(
                Code(1018),
                Span::new(end, end + 1),
                format!("`{c}`"),
                "the end of the hash",
                format!(
                    "a hash is `@` and four or more lowercase hexadecimal digits, and `{c}` follows them"
                ),
            ));
        }
        Ok(Some(end))
    }

    fn unexpected(&self, pos: usize) -> Diagnostic {
        let c = self.text[pos..].chars().next().unwrap_or('\u{FFFD}');
        Diagnostic::error(
            Code(1001),
            Span::new(pos, pos + c.len_utf8()),
            format!("`{c}`"),
            EXPECTED_TOKEN,
            if c.is_ascii() && !c.is_ascii_control() {
                format!("unexpected character `{c}`; expected {EXPECTED_TOKEN}")
            } else {
                // A character that may not show, or may look like another, is named by its code too.
                format!(
                    "unexpected character `{c}` (U+{:04X}); expected {EXPECTED_TOKEN}",
                    c as u32
                )
            },
        )
    }
}

/// An error of the lexer. Boxed inside it, so that a `Result` that carries one stays small.
fn fail<T>(diagnostic: Diagnostic) -> Result<T, Box<Diagnostic>> {
    Err(Box::new(diagnostic))
}

/// The length of `u{` one to six hexadecimal digits `}` at the start of `rest`.
fn unicode_escape_len(rest: &str) -> Option<usize> {
    let body = rest.strip_prefix("u{")?;
    let digits = body.bytes().take_while(u8::is_ascii_hexdigit).count();
    ((1..=6).contains(&digits) && body.as_bytes().get(digits) == Some(&b'}')).then_some(digits + 3)
}

fn double_minus(pos: usize) -> Diagnostic {
    Diagnostic::error(
        Code(1013),
        Span::new(pos, pos + 2),
        "`--`",
        "an operator",
        "`--` is not an operator: TRAMA has no decrement, prefix or postfix, and `--` is not a comment as in SQL; \
         write `x -= 1` or `x - 1`, or `-(-x)` for a double negation",
    )
}

fn unclosed_string(pos: usize) -> Diagnostic {
    Diagnostic::error(
        Code(1001),
        Span::new(pos, pos + 1),
        "`\"`",
        "a string closed on the same line",
        "string not closed on its line: expected `\"` before the line ends",
    )
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::source::Source;

    /// `kind:text` for each token, without `Eof`.
    fn kinds(text: &str) -> Vec<String> {
        let lexed = lex(text);
        assert!(
            lexed.diagnostics.is_empty(),
            "{text:?}: {:?}",
            lexed.diagnostics
        );
        lexed
            .tokens
            .iter()
            .filter(|t| t.kind != TokenKind::Eof)
            .map(|t| format!("{}:{}", t.kind.as_str(), t.text(text)))
            .collect()
    }

    /// The code and position of the one error.
    fn error(text: &str) -> (String, usize, usize) {
        let lexed = lex(text);
        let d = lexed
            .diagnostics
            .first()
            .unwrap_or_else(|| panic!("{text:?} has no error"));
        let (line, col) = Source::new("t", text).line_col(d.span.start);
        (d.code.to_string(), line, col)
    }

    #[test]
    fn a_float_is_not_read_after_a_dot() {
        assert_eq!(kinds("a.0.1"), ["name:a", "op:.", "int:0", "op:.", "int:1"]);
        assert_eq!(kinds("x.05"), ["name:x", "op:.", "int:05"]);
    }

    #[test]
    fn a_number_or_a_hash_ends_where_it_should() {
        assert_eq!(kinds("5min"), ["duration:5min"]);
        assert_eq!(
            kinds("250ms 30d 2h 1s"),
            [
                "duration:250ms",
                "duration:30d",
                "duration:2h",
                "duration:1s"
            ]
        );
        assert_eq!(kinds("@7c1e"), ["hash:@7c1e"]);
        assert_eq!(kinds("@abc"), ["op:@", "name:abc"]);
        // TRAMA-01 §2, "End of a number" and "Hash" (T-013, rows 1, 2, 4 and 5).
        for (text, column) in [
            ("5minx", 5),
            ("5ms_", 4),
            ("3hd", 3),
            ("0x10", 2),
            ("1.5s", 4),
            ("1_", 2),
            ("1__0", 2),
            ("1_s", 2),
            ("x.5s", 4),
            ("x.1e5", 4),
            ("1.e5", 2),
            ("1.5e", 4),
        ] {
            assert_eq!(error(text), ("T1017".into(), 1, column), "{text:?}");
        }
        assert_eq!(error("@abcdx"), ("T1018".into(), 1, 6));
        assert!(
            lex("5minx").diagnostics[0]
                .message
                .contains("`ms`, `s`, `min`, `h` and `d`")
        );
    }

    #[test]
    fn an_exponent_without_a_fraction_is_a_float() {
        assert_eq!(kinds("1e5"), ["float:1e5"]);
        assert_eq!(kinds("1."), ["int:1", "op:."]);
        assert_eq!(
            kinds("1.0e-5 2.5E3 2E+3"),
            ["float:1.0e-5", "float:2.5E3", "float:2E+3"]
        );
    }

    #[test]
    fn a_carriage_return_only_before_a_line_feed() {
        assert_eq!(error("a\rb"), ("T1001".into(), 1, 2));
        let lexed = lex("a\r\nb");
        assert!(lexed.tokens[1].newline_before);
        assert_eq!(error("x = 1\r\ny = 017"), ("T1014".into(), 2, 5));
        assert_eq!(error("\u{FEFF}x"), ("T1001".into(), 1, 1));
        assert!(
            lex("\u{FEFF}x").diagnostics[0]
                .message
                .contains("byte order mark")
        );
    }

    #[test]
    fn what_a_reviewer_cannot_see() {
        // TRAMA-01 §2 (T-013, rows 10, 11 and 21).
        let message = |text: &str| lex(text).diagnostics[0].message.clone();
        assert_eq!(error("x = \"a\u{202E}b\""), ("T1019".into(), 1, 7));
        assert!(message("x = \"a\u{202E}b\"").contains("U+202E"));
        assert_eq!(error("// a\u{202E}b"), ("T1019".into(), 1, 5));
        assert!(message("// a\u{202E}b").contains("U+202E"));
        assert_eq!(error("x = \"a\u{200D}b\""), ("T1019".into(), 1, 7));
        let fix = lex("x = \"a\u{200D}b\"").diagnostics[0].fix.clone();
        assert_eq!(
            fix.map(|f| f.edits[0].replacement.clone()),
            Some("\\u{200D}".to_string())
        );
        assert_eq!(error("x = \"a\tb\""), ("T1019".into(), 1, 7));
        assert_eq!(error("// a\u{2028}b"), ("T1019".into(), 1, 5));
        assert!(lex("// a\u{200D}b \u{00AD}\tc\r\nx").diagnostics.is_empty());
        assert!(lex("x = \"a\u{00A0}b\"").diagnostics.is_empty());
    }

    #[test]
    fn comments_are_kept_apart() {
        let text = "/// doc\nx // note\n";
        assert_eq!(kinds(text), ["name:x"]);
        let comments = lex(text).comments;
        assert_eq!(comments.len(), 2);
        assert!(comments[0].doc && !comments[1].doc);
        assert_eq!(
            &text[comments[1].span.start..comments[1].span.end],
            "// note"
        );
    }

    #[test]
    fn four_slashes_or_more_are_a_plain_comment() {
        // As in Rust, where the habit comes from: `////` is a separator, not documentation.
        let doc = |text: &str| lex(text).comments.iter().map(|c| c.doc).collect::<Vec<_>>();
        assert_eq!(doc("///\n/// x\n///x"), [true, true, true]);
        assert_eq!(
            doc("////\n//// section ////\n//////////"),
            [false, false, false]
        );
    }

    #[test]
    fn every_kind() {
        let text = r#"let fn_1 = Some ?x ? "a\{b\}" |> -> => == != <= >= && || += -= *= /= ( ) [ ] { } , : . = + - * / % < > ! | ; # @"#;
        let expected = r#"kw:let name:fn_1 op:= typename:Some hole:?x hole:? string:"a\{b\}" op:|> op:-> op:=> op:== op:!=
            op:<= op:>= op:&& op:|| op:+= op:-= op:*= op:/= op:( op:) op:[ op:] op:{ op:} op:, op:: op:. op:= op:+ op:-
            op:* op:/ op:% op:< op:> op:! op:| op:; op:# op:@"#;
        assert_eq!(
            kinds(text).join(" "),
            expected.split_whitespace().collect::<Vec<_>>().join(" ")
        );
    }

    #[test]
    fn newline_before_and_eof() {
        let lexed = lex("a\n\n  b c");
        let flags: Vec<bool> = lexed.tokens.iter().map(|t| t.newline_before).collect();
        assert_eq!(flags, [false, true, false, true]);
        assert_eq!(lexed.tokens.last().map(|t| t.kind), Some(TokenKind::Eof));
    }

    #[test]
    fn the_errors() {
        assert_eq!(error("x = ٣"), ("T1001".into(), 1, 5));
        assert_eq!(
            lex("x = ٣").diagnostics[0].message,
            "unexpected character `٣` (U+0663); expected an ASCII letter or digit, `_`, `\"`, `?`, `@`, an operator, a space or a line end"
        );
        assert_eq!(
            lex("a & b").diagnostics[0].message,
            "unexpected character `&`; expected an ASCII letter or digit, `_`, `\"`, `?`, `@`, an operator, a space or a line end"
        );
        assert_eq!(
            lex("x = \"abc").diagnostics[0].message,
            "string not closed on its line: expected `\"` before the line ends"
        );
        assert_eq!(error("x = \"abc"), ("T1001".into(), 1, 5));
        assert_eq!(error("é"), ("T1001".into(), 1, 1));
        assert_eq!(error("a\nb -- c"), ("T1013".into(), 2, 3));
        assert_eq!(error("a = 017"), ("T1014".into(), 1, 5));
        assert_eq!(error("a = 0_1"), ("T1014".into(), 1, 5));
        assert_eq!(error("a = 05.5s"), ("T1014".into(), 1, 5));
        assert_eq!(error("x = \"é\\x41\""), ("T1015".into(), 1, 7));
        assert_eq!(error("\"\\u{}\""), ("T1015".into(), 1, 2));
        assert_eq!(error("\"\\u{D800}\""), ("T1015".into(), 1, 2));
        assert_eq!(error("\"\\u{1234567}\""), ("T1015".into(), 1, 2));
        assert_eq!(kinds(r#""\u{41}\r\t\n\\\"""#).len(), 1);
    }

    #[test]
    fn the_messages_of_the_reference() {
        let message = |text: &str| lex(text).diagnostics[0].message.clone();
        assert_eq!(
            message("a = 017"),
            "a number cannot start with `0` followed by a digit or `_`: `017` could mean 17, or 15 as the octal number some languages read; write `17`"
        );
        assert_eq!(
            message("a = 05.5"),
            "a number cannot start with `0` followed by a digit or `_`: `05` reads as 5; write `5.5`"
        );
        assert_eq!(message("a = 010s").split("; write ").nth(1), Some("`10s`"));
        assert!(message("\"\\x41\"").ends_with("; for this character write `\\u{41}`"));
    }

    #[test]
    fn it_never_panics() {
        // 10,000 strings of random bytes, decoded leniently, from a fixed seed.
        let mut state: u64 = 0x2545_F491_4F6C_DD1D;
        let mut next = move || {
            state ^= state << 13;
            state ^= state >> 7;
            state ^= state << 17;
            state
        };
        for _ in 0..10_000 {
            let len = (next() % 64) as usize;
            let bytes: Vec<u8> = (0..len).map(|_| next() as u8).collect();
            let text = String::from_utf8_lossy(&bytes);
            let _ = lex(&text);
        }
    }
}
