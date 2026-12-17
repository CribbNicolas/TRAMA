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
//! trama names PATH...    the pass over names on the texts together, as one program: the
//!                        diagnostics; with --table every use and what it refers to, one per line;
//!                        with --unknown the names called that resolve to nothing, with a count
//! trama names --batch    as `lex --batch`, each text alone; per line out the diagnostics with
//!                        their notes and fixes, and every use
//! ```
//!
//! Exit code: 0 when every input lexed cleanly, 1 when any had an error, 2 when the command could not
//! run (a bad argument, a file that cannot be read, a line of the batch that is not such an object).

mod json;
mod shape;

use std::io::{self, BufRead, Read, Write};
use std::process::ExitCode;
use trama_core::diagnostic::{Diagnostic, Level};
use trama_core::lexer::{Lexed, lex};
use trama_core::names::{Names, resolve};
use trama_core::parser::{Parsed, parse};
use trama_core::print::{outline, print};
use trama_core::source::Source;
use trama_core::tree::ItemKind;

const USAGE: &str = "usage: trama lex PATH... (`-` reads standard input)\n       trama lex --batch\n       \
                     trama parse [--tree | --print] PATH...\n       trama parse --batch\n       \
                     trama names [--table | --unknown] PATH...\n       trama names --batch";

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
        Some((command, rest)) if command == "names" => match rest {
            [flag] if flag == "--batch" => names_batch(),
            [flag, paths @ ..] if flag == "--table" && !paths.is_empty() => {
                names_paths(paths, NamesShow::Table)
            }
            [flag, paths @ ..] if flag == "--unknown" && !paths.is_empty() => {
                names_paths(paths, NamesShow::Unknown)
            }
            paths if !paths.is_empty() && !paths.iter().any(|p| p.starts_with("--")) => {
                names_paths(paths, NamesShow::Diagnostics)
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

#[derive(Clone, Copy, PartialEq)]
enum NamesShow {
    Diagnostics,
    Table,
    Unknown,
}

/// The most diagnostics printed for one text (TRAMA-03 §4.1); the rest are counted.
const MAX_SHOWN: usize = 20;

/// Parses the paths and, when all parse, resolves them together. A text that does not parse
/// prints its diagnostics, and the pass does not run. Returns whether there was no error.
fn names_paths(paths: &[String], show: NamesShow) -> Result<bool, String> {
    let stdout = io::stdout();
    let mut out = io::BufWriter::new(stdout.lock());
    let mut sources = Vec::new();
    for path in paths {
        sources.push(Source::new(path.as_str(), read(path)?));
    }
    let parsed: Vec<Parsed> = sources.iter().map(|s| parse(s.text())).collect();
    if parsed.iter().any(|p| !p.diagnostics.is_empty()) {
        for (source, p) in sources.iter().zip(&parsed) {
            if !p.diagnostics.is_empty() {
                writeln!(out, "# {}", source.name()).map_err(|e| e.to_string())?;
                write!(out, "{}", rendered(source, p)).map_err(|e| e.to_string())?;
            }
        }
        out.flush().map_err(|e| e.to_string())?;
        return Ok(false);
    }
    let inputs: Vec<(&str, &trama_core::tree::Program)> = sources
        .iter()
        .zip(&parsed)
        .map(|(s, p)| (s.text(), &p.program))
        .collect();
    let names = resolve(&inputs);
    let clean = !names
        .diagnostics
        .iter()
        .flatten()
        .any(|d| d.level == Level::Error);
    match show {
        NamesShow::Unknown => {
            for (name, count) in names.unknown_calls() {
                writeln!(out, "{name} {count}").map_err(|e| e.to_string())?;
            }
        }
        NamesShow::Table => {
            for (text, source) in sources.iter().enumerate() {
                if sources.len() > 1 {
                    writeln!(out, "# {}", source.name()).map_err(|e| e.to_string())?;
                }
                let position = |offset: usize| {
                    let (l, c) = source.line_col(offset);
                    format!("{l}:{c}")
                };
                for u in names.in_order(text) {
                    let what = names.describe(text, u, &position);
                    writeln!(out, "{} {} {what}", position(u.span.start), u.name)
                        .map_err(|e| e.to_string())?;
                }
            }
        }
        NamesShow::Diagnostics => {
            for (text, source) in sources.iter().enumerate() {
                let diagnostics = &names.diagnostics[text];
                if sources.len() > 1 && !diagnostics.is_empty() {
                    writeln!(out, "# {}", source.name()).map_err(|e| e.to_string())?;
                }
                for (i, d) in diagnostics.iter().take(MAX_SHOWN).enumerate() {
                    writeln!(out, "{}", d.render(source, i + 1)).map_err(|e| e.to_string())?;
                }
                if diagnostics.len() > MAX_SHOWN {
                    writeln!(out, "and {} more", diagnostics.len() - MAX_SHOWN)
                        .map_err(|e| e.to_string())?;
                }
            }
        }
    }
    out.flush().map_err(|e| e.to_string())?;
    Ok(clean)
}

/// A span as `[line, column, end line, end column]`, columns counted as `Source` counts them.
fn json_span(source: &Source, span: trama_core::source::Span) -> String {
    let (l, c) = source.line_col(span.start);
    let (el, ec) = source.line_col(span.end);
    format!("[{l},{c},{el},{ec}]")
}

fn json_diagnostic(source: &Source, d: &Diagnostic) -> String {
    let notes: Vec<String> = d.notes.iter().map(|n| json::string(n)).collect();
    let fix = match &d.fix {
        None => "null".to_string(),
        Some(f) => {
            let edits: Vec<String> = f
                .edits
                .iter()
                .map(|e| {
                    format!(
                        "[{},{}]",
                        json_span(source, e.span),
                        json::string(&e.replacement)
                    )
                })
                .collect();
            format!(
                "{{\"title\":{},\"applicability\":\"{}\",\"edits\":[{}]}}",
                json::string(&f.title),
                f.applicability.as_str(),
                edits.join(",")
            )
        }
    };
    format!(
        "{{\"code\":\"{}\",\"level\":\"{}\",\"span\":{},\"message\":{},\"notes\":[{}],\"fix\":{fix}}}",
        d.code,
        d.level.as_str(),
        json_span(source, d.span),
        json::string(&d.message),
        notes.join(",")
    )
}

/// Reads `{"id": ..., "text": ...}` per line and writes, per line, either
/// `{"id": ..., "parse": [diagnostics]}` when the text does not parse, or
/// `{"id": ..., "diagnostics": [...], "uses": [[span, name, called, what], ...], "definitions":
/// [[span, qualified name], ...]}`, where a
/// diagnostic is `{"code", "level", "span", "message", "notes", "fix"}` and a span is
/// `[line, column, end line, end column]`.
fn names_batch() -> Result<bool, String> {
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
        let record = if !parsed.diagnostics.is_empty() {
            clean = false;
            let ds: Vec<String> = parsed
                .diagnostics
                .iter()
                .map(|d| json_diagnostic(&source, d))
                .collect();
            format!("{{\"id\":{id},\"parse\":[{}]}}", ds.join(","))
        } else {
            let names: Names = resolve(&[(source.text(), &parsed.program)]);
            clean &= !names.diagnostics[0].iter().any(|d| d.level == Level::Error);
            let ds: Vec<String> = names.diagnostics[0]
                .iter()
                .map(|d| json_diagnostic(&source, d))
                .collect();
            let position = |offset: usize| {
                let (l, c) = source.line_col(offset);
                format!("{l}:{c}")
            };
            let uses: Vec<String> = names
                .in_order(0)
                .iter()
                .map(|u| {
                    format!(
                        "[{},{},{},{}]",
                        json_span(&source, u.span),
                        json::string(&u.name),
                        u.called,
                        json::string(&names.describe(0, u, &position))
                    )
                })
                .collect();
            let definitions: Vec<String> = parsed
                .program
                .items
                .iter()
                .filter_map(|item| {
                    let parts: Vec<&str> = match &item.kind {
                        ItemKind::Function(c) | ItemKind::Law(c) | ItemKind::Tool(c) => {
                            c.path.iter().map(|n| n.text.as_str()).collect()
                        }
                        ItemKind::Type(t) => t
                            .namespaces
                            .iter()
                            .chain(std::iter::once(&t.name))
                            .map(|n| n.text.as_str())
                            .collect(),
                        _ => return None,
                    };
                    Some(format!(
                        "[{},{}]",
                        json_span(&source, item.span),
                        json::string(&parts.join("."))
                    ))
                })
                .collect();
            format!(
                "{{\"id\":{id},\"diagnostics\":[{}],\"uses\":[{}],\"definitions\":[{}]}}",
                ds.join(","),
                uses.join(","),
                definitions.join(",")
            )
        };
        writeln!(out, "{record}").map_err(|e| e.to_string())?;
    }
    out.flush().map_err(|e| e.to_string())?;
    Ok(clean)
}
