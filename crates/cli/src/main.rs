//! `trama`: the shell around `trama_core`. It reads files and standard input, prints, and sets the
//! exit code; everything else is the core's.
//!
//! ```text
//! trama lex PATH...      one line per token, `kind text line:col newline_before`, then the diagnostics
//! trama lex --batch      one JSON object per line in, `{"id": ..., "text": ...}`; one per line out
//! ```
//!
//! Exit code: 0 when every input lexed cleanly, 1 when any had an error, 2 when the command could not
//! run (a bad argument, a file that cannot be read, a line of the batch that is not such an object).

mod json;

use std::io::{self, BufRead, Read, Write};
use std::process::ExitCode;
use trama_core::lexer::{Lexed, lex};
use trama_core::source::Source;

const USAGE: &str = "usage: trama lex PATH... (`-` reads standard input)\n       trama lex --batch";

fn main() -> ExitCode {
    let args: Vec<String> = std::env::args().skip(1).collect();
    let result = match args.split_first() {
        Some((command, rest)) if command == "lex" => match rest {
            [flag] if flag == "--batch" => lex_batch(),
            [] => Err(USAGE.to_string()),
            paths => lex_paths(paths),
        },
        _ => Err(USAGE.to_string()),
    };
    match result {
        Ok(true) => ExitCode::SUCCESS,
        Ok(false) => ExitCode::from(1),
        Err(message) => {
            eprintln!("{message}");
            ExitCode::from(2)
        }
    }
}

/// Lexes each path and prints its tokens and diagnostics. Returns whether all were clean.
fn lex_paths(paths: &[String]) -> Result<bool, String> {
    let stdout = io::stdout();
    let mut out = io::BufWriter::new(stdout.lock());
    let mut clean = true;
    for path in paths {
        let text = if path == "-" {
            let mut text = String::new();
            io::stdin()
                .read_to_string(&mut text)
                .map_err(|e| format!("standard input: {e}"))?;
            text
        } else {
            std::fs::read_to_string(path).map_err(|e| format!("{path}: {e}"))?
        };
        let source = Source::new(path.as_str(), text);
        let lexed = lex(source.text());
        if paths.len() > 1 {
            writeln!(out, "# {path}").map_err(|e| e.to_string())?;
        }
        let mut cursor = source.cursor();
        for token in &lexed.tokens {
            let (line, column) = cursor.line_col(token.span.start);
            let text = token.text(source.text());
            writeln!(
                out,
                "{} {} {}:{} {}",
                token.kind.as_str(),
                text,
                line,
                column,
                token.newline_before
            )
            .map_err(|e| e.to_string())?;
        }
        for (i, diagnostic) in lexed.diagnostics.iter().enumerate() {
            writeln!(out, "{}", diagnostic.render(&source, i + 1)).map_err(|e| e.to_string())?;
        }
        clean &= lexed.diagnostics.is_empty();
    }
    out.flush().map_err(|e| e.to_string())?;
    Ok(clean)
}

/// Reads `{"id": ..., "text": ...}` per line and writes, per line, either
/// `{"id": ..., "tokens": [[kind, text, line, column, newline_before], ...]}` or
/// `{"id": ..., "error": {"code": ..., "line": ..., "column": ..., "message": ...}}`.
fn lex_batch() -> Result<bool, String> {
    let stdout = io::stdout();
    let mut out = io::BufWriter::new(stdout.lock());
    let mut clean = true;
    for (n, line) in io::stdin().lock().lines().enumerate() {
        let line = line.map_err(|e| format!("standard input: {e}"))?;
        if line.trim().is_empty() {
            continue;
        }
        let (id, text) = json::batch_input(&line).map_err(|e| format!("line {}: {e}", n + 1))?;
        let source = Source::new(id.as_str(), text);
        let lexed = lex(source.text());
        clean &= lexed.diagnostics.is_empty();
        let mut record = String::from("{\"id\":");
        record.push_str(&id);
        record.push_str(&batch_result(&source, &lexed));
        record.push('}');
        writeln!(out, "{record}").map_err(|e| e.to_string())?;
    }
    out.flush().map_err(|e| e.to_string())?;
    Ok(clean)
}

fn batch_result(source: &Source, lexed: &Lexed) -> String {
    if let Some(d) = lexed.diagnostics.first() {
        let (line, column) = source.line_col(d.span.start);
        return format!(
            ",\"error\":{{\"code\":\"{}\",\"line\":{},\"column\":{},\"message\":{}}}",
            d.code,
            line,
            column,
            json::string(&d.message)
        );
    }
    let mut cursor = source.cursor();
    let tokens: Vec<String> = lexed
        .tokens
        .iter()
        .map(|t| {
            let (line, column) = cursor.line_col(t.span.start);
            let text = json::string(t.text(source.text()));
            format!(
                "[\"{}\",{},{},{},{}]",
                t.kind.as_str(),
                text,
                line,
                column,
                t.newline_before
            )
        })
        .collect();
    format!(",\"tokens\":[{}]", tokens.join(","))
}
