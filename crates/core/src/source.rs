//! A source text, and positions in it.
//!
//! A position is a byte offset. Line and column are computed from it only when something is
//! printed: lines and columns start at 1, a line ends at `\n` and nowhere else, and a column counts
//! characters (Unicode scalar values), not bytes, as the language indexes text.

/// A range of a text, as two byte offsets: `start` included, `end` excluded.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub struct Span {
    pub start: usize,
    pub end: usize,
}

impl Span {
    pub fn new(start: usize, end: usize) -> Span {
        Span { start, end }
    }
}

/// A text with a name: a path, or `-` for standard input.
#[derive(Debug)]
pub struct Source {
    name: String,
    text: String,
    line_starts: Vec<usize>,
}

impl Source {
    pub fn new(name: impl Into<String>, text: impl Into<String>) -> Source {
        let text = text.into();
        let mut line_starts = vec![0];
        line_starts.extend(text.match_indices('\n').map(|(i, _)| i + 1));
        Source {
            name: name.into(),
            text,
            line_starts,
        }
    }

    pub fn name(&self) -> &str {
        &self.name
    }

    pub fn text(&self) -> &str {
        &self.text
    }

    /// The line and column of a byte offset, both from 1; the column counts characters.
    /// An offset past the end is taken as the end.
    pub fn line_col(&self, offset: usize) -> (usize, usize) {
        let offset = offset.min(self.text.len());
        let line = self.line_starts.partition_point(|&start| start <= offset);
        let start = self.line_starts[line - 1];
        let column = self.text[start..offset].chars().count() + 1;
        (line, column)
    }

    /// A cursor that gives line and column for offsets taken in increasing order, in time linear in
    /// the text over all of them.
    pub fn cursor(&self) -> Cursor<'_> {
        Cursor {
            text: &self.text,
            offset: 0,
            line: 1,
            column: 1,
        }
    }
}

/// See [`Source::cursor`]. An offset before the previous one starts it again from the beginning.
pub struct Cursor<'a> {
    text: &'a str,
    offset: usize,
    line: usize,
    column: usize,
}

impl Cursor<'_> {
    pub fn line_col(&mut self, offset: usize) -> (usize, usize) {
        let offset = offset.min(self.text.len());
        if offset < self.offset {
            (self.offset, self.line, self.column) = (0, 1, 1);
        }
        for c in self.text[self.offset..offset].chars() {
            if c == '\n' {
                (self.line, self.column) = (self.line + 1, 1);
            } else {
                self.column += 1;
            }
        }
        self.offset = offset;
        (self.line, self.column)
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn line_and_column_count_characters() {
        let source = Source::new("t", "añb = 1\né\nx");
        assert_eq!(source.line_col(0), (1, 1));
        assert_eq!(source.line_col(3), (1, 3)); // `b`, after the two bytes of `ñ`
        assert_eq!(source.line_col(8), (1, 8)); // the line break itself
        assert_eq!(source.line_col(9), (2, 1));
        assert_eq!(source.line_col(11), (2, 2)); // the line break after `é`
        assert_eq!(source.line_col(12), (3, 1));
        assert_eq!(source.line_col(13), (3, 2)); // the end
        assert_eq!(source.line_col(99), (3, 2));
    }

    #[test]
    fn the_cursor_agrees_with_line_col() {
        let source = Source::new("t", "añb = 1\né\nx");
        let mut cursor = source.cursor();
        for offset in [0, 3, 8, 9, 11, 12, 13, 99, 3] {
            assert_eq!(
                cursor.line_col(offset),
                source.line_col(offset),
                "offset {offset}"
            );
        }
    }

    #[test]
    fn an_empty_text_has_one_line() {
        assert_eq!(Source::new("t", "").line_col(0), (1, 1));
    }
}
