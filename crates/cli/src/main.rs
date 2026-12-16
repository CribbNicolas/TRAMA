//! `trama`: the shell around `trama_core`. It reads files and standard input, prints, and sets the
//! exit code; everything else is the core's.
//!
//! ```text
//! trama lex PATH...      one line per token, `kind text line:col newline_before`, then the diagnostics
//! trama lex --batch      one JSON object per line in, `{"id": ..., "text": ...}`; one per line out
//! trama parse PATH...    the diagnostics; with --tree the tree as indented text, with --print the
//!                        text the plain printer makes of it
//! trama parse --batch    as `lex --batch`; per line out the diagnostics, the printed text, and
//!                        whether parsing the printed text gives the same tree
//! ```
//!
//! Exit code: 0 when every input lexed cleanly, 1 when any had an error, 2 when the command could not
//! run (a bad argument, a file that cannot be read, a line of the batch that is not such an object).

mod json;
mod shape;

use std::io::{self, BufRead, Read, Write};
use std::process::ExitCode;
use trama_core::lexer::{Lexed, lex};
use trama_core::parser::{Parsed, parse};
use trama_core::print::{outline, print};
use trama_core::source::Source;

const USAGE: &str = "usage: trama lex PATH... (`-` reads standard input)\n       trama lex --batch\n       \
                     trama parse [--tree | --print] PATH...\n       trama parse --batch";

/// The stack of the thread that does the work: the parser's bound on nesting needs a few MB
/// (`trama_core::parser`), and a main thread has 1 MB on some systems.
const STACK: usize = 64 << 20;

fn main() -> ExitCode {
    std::thread::Builder::new()
        .stack_size(STACK)
        .spawn(run)
        .map_err(|e| e.to_string())
        .and_then(|worker| {
            worker
                .join()
                .map_err(|_| "the worker thread failed".to_string())
        })
        .unwrap_or_else(|message| {
            eprintln!("{message}");
            ExitCode::from(2)
        })
}

fn run() -> ExitCode {
    let args: Vec<String> = std::env::args().skip(1).collect();
    let result = match args.split_first() {
        Some((command, rest)) if command == "lex" => match rest {
            [flag] if flag == "--batch" => lex_batch(),
            [] => Err(USAGE.to_string()),
            paths => lex_paths(paths),
        },
        Some((command, rest)) if command == "parse" => match rest {
            [flag] if flag == "--batch" => parse_batch(),
            [flag, paths @ ..] if flag == "--tree" && !paths.is_empty() => {
                parse_paths(paths, Show::Tree)
            }
            [flag, paths @ ..] if flag == "--print" && !paths.is_empty() => {
                parse_paths(paths, Show::Print)
            }
            paths if !paths.is_empty() && !paths.iter().any(|p| p.starts_with("--")) => {
                parse_paths(paths, Show::Diagnostics)
            }
            _ => Err(USAGE.to_string()),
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

fn read(path: &str) -> Result<String, String> {
    if path == "-" {
        let mut text = String::new();
        io::stdin()
            .read_to_string(&mut text)
            .map_err(|e| format!("standard input: {e}"))?;
        Ok(text)
    } else {
        std::fs::read_to_string(path).map_err(|e| format!("{path}: {e}"))
    }
}

/// Lexes each path and prints its tokens and diagnostics. Returns whether all were clean.
fn lex_paths(paths: &[String]) -> Result<bool, String> {
    let stdout = io::stdout();
    let mut out = io::BufWriter::new(stdout.lock());
    let mut clean = true;
    for path in paths {
        let text = read(path)?;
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

#[derive(Clone, Copy, PartialEq)]
enum Show {
    Diagnostics,
    Tree,
    Print,
}

/// The diagnostics of a parse, in the shape of TRAMA-03 §4.1, with the count of those not kept.
fn rendered(source: &Source, parsed: &Parsed) -> String {
    let mut out = String::new();
    for (i, d) in parsed.diagnostics.iter().enumerate() {
        out.push_str(&d.render(source, i + 1));
        out.push('\n');
    }
    if parsed.more > 0 {
        out.push_str(&format!("and {} more\n", parsed.more));
    }
    out
}

/// Parses each path and prints its diagnostics, and the tree or the printed text if asked.
/// Returns whether all were clean.
fn parse_paths(paths: &[String], show: Show) -> Result<bool, String> {
    let stdout = io::stdout();
    let mut out = io::BufWriter::new(stdout.lock());
    let mut clean = true;
    for path in paths {
        let source = Source::new(path.as_str(), read(path)?);
        let parsed = parse(source.text());
        if paths.len() > 1 {
            writeln!(out, "# {path}").map_err(|e| e.to_string())?;
        }
        match show {
            Show::Tree => write!(out, "{}", outline(&parsed.program, Some(&source))),
            Show::Print if parsed.diagnostics.is_empty() => {
                writeln!(out, "{}", print(&parsed.program))
            }
            _ => Ok(()),
        }
        .map_err(|e| e.to_string())?;
        write!(out, "{}", rendered(&source, &parsed)).map_err(|e| e.to_string())?;
        clean &= parsed.diagnostics.is_empty();
    }
    out.flush().map_err(|e| e.to_string())?;
    Ok(clean)
}

/// Reads `{"id": ..., "text": ...}` per line and writes, per line,
/// `{"id": ..., "diagnostics": [{"code", "line", "column", "message"}, ...], "more": N}`, and when
/// there are none, `"printed": TEXT, "reparsed": "same" | "different" | "fails"` and `"shapes"`, the
/// shapes of its expressions as the reference keeps them (`shape.rs`), as well.
fn parse_batch() -> Result<bool, String> {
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
        let parsed = parse(source.text());
        clean &= parsed.diagnostics.is_empty();
        let diagnostics: Vec<String> = parsed
            .diagnostics
            .iter()
            .map(|d| {
                let (line, column) = source.line_col(d.span.start);
                format!(
                    "{{\"code\":\"{}\",\"line\":{},\"column\":{},\"message\":{}}}",
                    d.code,
                    line,
                    column,
                    json::string(&d.message)
                )
            })
            .collect();
        let mut record = format!(
            "{{\"id\":{id},\"diagnostics\":[{}],\"more\":{}",
            diagnostics.join(","),
            parsed.more
        );
        if parsed.diagnostics.is_empty() {
            let printed = print(&parsed.program);
            let again = parse(&printed);
            let reparsed = if !again.diagnostics.is_empty() {
                "fails"
            } else if outline(&again.program, None) == outline(&parsed.program, None) {
                "same"
            } else {
                "different"
            };
            let shapes: Vec<String> = shape::shapes(&parsed.program)
                .iter()
                .map(|s| json::string(s))
                .collect();
            record.push_str(&format!(
                ",\"printed\":{},\"reparsed\":\"{reparsed}\",\"shapes\":[{}]",
                json::string(&printed),
                shapes.join(",")
            ));
        }
        record.push('}');
        writeln!(out, "{record}").map_err(|e| e.to_string())?;
    }
    out.flush().map_err(|e| e.to_string())?;
    Ok(clean)
}
