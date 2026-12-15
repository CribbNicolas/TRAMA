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

use crate::diagnostic::{Code, Diagnostic};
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
            b' ' | b'\t' | b'\r' => {
                let mut end = pos + 1;
                while matches!(self.at(end), Some(b' ' | b'\t' | b'\r')) {
                    end += 1;
                }
                Ok(end)
            }
            b'\n' => {
                self.newline = true;
                Ok(pos + 1)
            }
            b'/' if next == Some(b'/') => Ok(self.comment(pos)),
            b'-' if next == Some(b'-') => fail(double_minus(pos)),
            b'0'..=b'9' => self.number(pos),
            b'"' => match self.string_end(pos) {
                Some(end) => {
                    self.check_escapes(pos, end)?;
                    Ok(self.push(TokenKind::String, pos, end))
                }
                None => fail(unclosed_string(pos)),
            },
            b'@' => match self.hash_end(pos) {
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

    fn comment(&mut self, pos: usize) -> usize {
        let end = self.text[pos..]
            .find('\n')
            .map_or(self.bytes.len(), |i| pos + i);
        // Exactly three slashes: four or more are a plain comment, as in Rust, often a separator.
        let body = &self.text[pos..end];
        let doc = body.starts_with("///") && !body.starts_with("////");
        self.out.comments.push(Comment {
            span: Span::new(pos, end),
            doc,
        });
        end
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

    fn number(&mut self, pos: usize) -> Result<usize, Box<Diagnostic>> {
        let digits = self.digits_end(pos);
        let (mut kind, mut end) = (TokenKind::Int, digits);
        if let Some(unit) = DURATION_UNITS.iter().find(|u| {
            self.text[digits..].starts_with(*u) && !is_word(self.bytes.get(digits + u.len()))
        }) {
            (kind, end) = (TokenKind::Duration, digits + unit.len());
        } else if self.at(digits) == Some(b'.') && matches!(self.at(digits + 1), Some(b'0'..=b'9'))
        {
            (kind, end) = (TokenKind::Float, self.digits_end(digits + 1));
            if matches!(self.at(end), Some(b'e' | b'E')) {
                let mut k = end + 1;
                if matches!(self.at(k), Some(b'+' | b'-')) {
                    k += 1;
                }
                if matches!(self.at(k), Some(b'0'..=b'9')) {
                    while matches!(self.at(k), Some(b'0'..=b'9')) {
                        k += 1;
                    }
                    end = k;
                }
            }
        }
        let after_dot = matches!(self.out.tokens.last(), Some(t) if t.kind == TokenKind::Op && t.text(self.text) == ".");
        if after_dot {
            // After a dot only an integer is read, so `pair.0.1` is two tuple indexes; and a tuple
            // index is not refused for a leading zero.
            if kind == TokenKind::Float {
                (kind, end) = (TokenKind::Int, digits);
            }
        } else {
            self.check_leading_zero(pos, digits, end)?;
        }
        Ok(self.push(kind, pos, end))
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

    /// T1015: every escape in a string is on the list of TRAMA-01 §2.
    fn check_escapes(&self, start: usize, end: usize) -> Result<(), Box<Diagnostic>> {
        let chars: Vec<(usize, char)> = self.text[start..end]
            .char_indices()
            .map(|(i, c)| (start + i, c))
            .collect();
        let mut i = 1;
        while i + 1 < chars.len() {
            if chars[i].1 != '\\' {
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

    /// The end of a hash `@` and four or more lowercase hexadecimal digits, not followed by a
    /// letter, a digit or `_`; `None` otherwise, and the `@` is an operator.
    fn hash_end(&self, pos: usize) -> Option<usize> {
        let mut end = pos + 1;
        while matches!(self.at(end), Some(b'0'..=b'9' | b'a'..=b'f')) {
            end += 1;
        }
        (end - pos > 4 && !is_word(self.bytes.get(end))).then_some(end)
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
    fn durations_and_hashes_fall_through_without_an_error() {
        assert_eq!(kinds("5min"), ["duration:5min"]);
        assert_eq!(kinds("5minx"), ["int:5", "name:minx"]);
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
        assert_eq!(kinds("@abcx"), ["op:@", "name:abcx"]);
        assert_eq!(kinds("@abc"), ["op:@", "name:abc"]);
    }

    #[test]
    fn an_exponent_needs_a_fraction() {
        assert_eq!(kinds("1e5"), ["int:1", "name:e5"]);
        assert_eq!(kinds("1."), ["int:1", "op:."]);
        assert_eq!(
            kinds("1.0e-5 2.5E3 1.5e"),
            ["float:1.0e-5", "float:2.5E3", "float:1.5", "name:e"]
        );
    }

    #[test]
    fn a_lone_carriage_return_is_whitespace() {
        assert_eq!(kinds("a\rb"), ["name:a", "name:b"]);
        let lexed = lex("a\r\nb");
        assert!(lexed.tokens[1].newline_before);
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
