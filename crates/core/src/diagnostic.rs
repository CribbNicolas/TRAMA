//! One type for everything the tools report, rendered in the shape of TRAMA-03 §4.1:
//!
//! ```text
//! <level> <code> <definition> <line>:<column> <message>
//!   <note>
//!   fix <handle> (<applicability>): <title>
//! ```
//!
//! Every later pass reports through this type, so that what a model reads is the same everywhere:
//! a stable code, a position, what was found, what was expected, and a fix when one exists.

use crate::source::{Source, Span};
use std::fmt::Write;

/// How serious a diagnostic is.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Level {
    Error,
    Warning,
    Hole,
}

impl Level {
    pub fn as_str(self) -> &'static str {
        match self {
            Level::Error => "error",
            Level::Warning => "warning",
            Level::Hole => "hole",
        }
    }
}

/// How sure a fix is, in the words of TRAMA-03 §4.1.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Applicability {
    Safe,
    MaybeIncorrect,
    HasPlaceholders,
}

impl Applicability {
    pub fn as_str(self) -> &'static str {
        match self {
            Applicability::Safe => "safe",
            Applicability::MaybeIncorrect => "maybe_incorrect",
            Applicability::HasPlaceholders => "has_placeholders",
        }
    }
}

/// One replacement: the text at `span` becomes `replacement`; an empty span inserts it.
#[derive(Clone, Debug, PartialEq, Eq)]
pub struct Edit {
    pub span: Span,
    pub replacement: String,
}

/// A change that would remove the diagnostic: one or more edits of the text, made together. The
/// edits do not overlap and are in the order of the text.
#[derive(Clone, Debug, PartialEq, Eq)]
pub struct Fix {
    pub edits: Vec<Edit>,
    pub title: String,
    pub applicability: Applicability,
}

impl Fix {
    /// A fix of one edit.
    pub fn one(
        span: Span,
        replacement: impl Into<String>,
        title: impl Into<String>,
        applicability: Applicability,
    ) -> Fix {
        Fix {
            edits: vec![Edit {
                span,
                replacement: replacement.into(),
            }],
            title: title.into(),
            applicability,
        }
    }

    /// The text with the fix applied.
    pub fn apply(&self, text: &str) -> String {
        let mut out = String::with_capacity(text.len());
        let mut at = 0;
        for edit in &self.edits {
            out.push_str(&text[at..edit.span.start]);
            out.push_str(&edit.replacement);
            at = edit.span.end;
        }
        out.push_str(&text[at..]);
        out
    }
}

/// A stable code: `T` and four digits, the first digit the stage (TRAMA-03 §4.2).
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub struct Code(pub u16);

impl std::fmt::Display for Code {
    fn fmt(&self, f: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
        write!(f, "T{:04}", self.0)
    }
}

/// One thing the tools report.
#[derive(Clone, Debug, PartialEq, Eq)]
pub struct Diagnostic {
    pub level: Level,
    pub code: Code,
    /// The definition it belongs to, when one is known; before parsing, none is.
    pub definition: Option<String>,
    pub span: Span,
    /// What was found, as it would be quoted: `` `٣` ``.
    pub found: String,
    /// What was expected at that place.
    pub expected: String,
    /// The message a reader sees, in lowercase with no final period. It names what was found and
    /// what was expected; `found` and `expected` hold the same two things for a machine.
    pub message: String,
    /// What is valid at that place; at most ten are rendered.
    pub notes: Vec<String>,
    pub fix: Option<Fix>,
}

/// The most notes rendered for one diagnostic (TRAMA-03 §4.1).
pub const MAX_NOTES: usize = 10;

impl Diagnostic {
    pub fn error(
        code: Code,
        span: Span,
        found: impl Into<String>,
        expected: impl Into<String>,
        message: impl Into<String>,
    ) -> Diagnostic {
        Diagnostic {
            level: Level::Error,
            code,
            definition: None,
            span,
            found: found.into(),
            expected: expected.into(),
            message: message.into(),
            notes: Vec::new(),
            fix: None,
        }
    }

    /// The diagnostic in the shape of TRAMA-03 §4.1. `handle` numbers its fix, if it has one.
    /// When no definition is known, its place holds `-`.
    pub fn render(&self, source: &Source, handle: usize) -> String {
        let (line, column) = source.line_col(self.span.start);
        let definition = self.definition.as_deref().unwrap_or("-");
        let mut out = format!(
            "{} {} {} {}:{} {}",
            self.level.as_str(),
            self.code,
            definition,
            line,
            column,
            self.message
        );
        for note in self.notes.iter().take(MAX_NOTES) {
            let _ = write!(out, "\n  {note}");
        }
        if self.notes.len() > MAX_NOTES {
            let _ = write!(out, "\n  and {} more", self.notes.len() - MAX_NOTES);
        }
        if let Some(fix) = &self.fix {
            let _ = write!(
                out,
                "\n  fix {} ({}): {}",
                handle,
                fix.applicability.as_str(),
                fix.title
            );
        }
        out
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn renders_in_the_shape_of_trama_03() {
        let source = Source::new("t", "x = ٣");
        let mut d = Diagnostic::error(
            Code(1001),
            Span::new(4, 6),
            "`٣`",
            "a token",
            "unexpected character `٣`",
        );
        assert_eq!(
            d.render(&source, 1),
            "error T1001 - 1:5 unexpected character `٣`"
        );

        d.definition = Some("dedupe".into());
        d.notes = vec!["a digit is one of `0` to `9`".into()];
        d.fix = Some(Fix::one(
            Span::new(4, 6),
            "3",
            "write `3`",
            Applicability::MaybeIncorrect,
        ));
        assert_eq!(
            d.render(&source, 2),
            "error T1001 dedupe 1:5 unexpected character `٣`\n  a digit is one of `0` to `9`\n  fix 2 (maybe_incorrect): write `3`"
        );
    }

    #[test]
    fn notes_are_cut_at_ten() {
        let source = Source::new("t", "x");
        let mut d = Diagnostic::error(Code(3020), Span::new(0, 1), "`x`", "a type", "m");
        d.level = Level::Hole;
        d.notes = (1..=12).map(|i| format!("n{i}")).collect();
        let text = d.render(&source, 1);
        assert!(text.starts_with("hole T3020 - 1:1 m\n  n1\n"));
        assert!(text.ends_with("\n  n10\n  and 2 more"));
    }

    #[test]
    fn codes_have_four_digits() {
        assert_eq!(Code(1001).to_string(), "T1001");
        assert_eq!(Code(42).to_string(), "T0042");
    }
}
