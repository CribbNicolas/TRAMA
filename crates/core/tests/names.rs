//! The table of cases of the pass over names: `tests/names/*.trama`, one file per sentence of the
//! rules (TRAMA-02 §2; in §3, "Scope" and "Rules a first attempt meets"), each quoting it.
//!
//! A file holds one or more texts, separated by a line `// --- text`; they are resolved together, as
//! one program. In each text:
//!
//! - `// expect T2004 3:9` names a diagnostic expected in that text, by code and position. The
//!   diagnostics of the text must be exactly those listed; a text with none listed must have none.
//! - `// use 5:20 prelude len` says what the use that starts at that position refers to, as
//!   `trama names --table` prints it.
//!
//! Every fix is then applied, alone, and the pass run again: the diagnostic it fixes must be gone.

use std::collections::BTreeSet;
use std::path::Path;
use trama_core::names::{Names, resolve};
use trama_core::parser::{Parsed, parse};
use trama_core::source::Source;

const SEPARATOR: &str = "// --- text";

struct Case {
    file: String,
    texts: Vec<String>,
}

fn cases() -> Vec<Case> {
    let dir = Path::new(env!("CARGO_MANIFEST_DIR")).join("tests/names");
    let mut paths: Vec<_> = std::fs::read_dir(&dir)
        .expect("tests/names exists")
        .map(|e| e.expect("an entry").path())
        .filter(|p| p.extension().is_some_and(|e| e == "trama"))
        .collect();
    paths.sort();
    paths
        .into_iter()
        .map(|p| {
            let text = std::fs::read_to_string(&p).expect("a readable case");
            let mut texts = vec![String::new()];
            for line in text.lines() {
                if line.trim() == SEPARATOR {
                    texts.push(String::new());
                } else {
                    let last = texts.last_mut().expect("one text");
                    last.push_str(line);
                    last.push('\n');
                }
            }
            Case {
                file: p.file_name().unwrap().to_string_lossy().into_owned(),
                texts,
            }
        })
        .collect()
}

fn run(texts: &[String]) -> (Vec<Source>, Names) {
    let sources: Vec<Source> = texts
        .iter()
        .enumerate()
        .map(|(i, t)| Source::new(format!("text {}", i + 1), t.clone()))
        .collect();
    let parsed: Vec<Parsed> = sources.iter().map(|s| parse(s.text())).collect();
    for (s, p) in sources.iter().zip(&parsed) {
        let first = p.diagnostics.first().map(|d| d.render(s, 1));
        assert!(first.is_none(), "{}: does not parse: {first:?}", s.name());
    }
    let inputs: Vec<_> = sources
        .iter()
        .zip(&parsed)
        .map(|(s, p)| (s.text(), &p.program))
        .collect();
    let names = resolve(&inputs);
    (sources, names)
}

fn position(source: &Source, offset: usize) -> String {
    let (l, c) = source.line_col(offset);
    format!("{l}:{c}")
}

fn found(source: &Source, names: &Names, text: usize) -> BTreeSet<String> {
    names.diagnostics[text]
        .iter()
        .map(|d| format!("{} {}", d.code, position(source, d.span.start)))
        .collect()
}

#[test]
fn every_case_holds() {
    let cases = cases();
    assert!(cases.len() >= 15, "the table of cases is missing");
    let mut failures = Vec::new();
    for case in &cases {
        let (sources, names) = run(&case.texts);
        for (k, text) in case.texts.iter().enumerate() {
            let label = format!("{} (text {})", case.file, k + 1);
            let expected: BTreeSet<String> = text
                .lines()
                .filter_map(|l| l.trim().strip_prefix("// expect "))
                .map(|s| s.trim().to_string())
                .collect();
            let got = found(&sources[k], &names, k);
            if got != expected {
                let rendered: Vec<String> = names.diagnostics[k]
                    .iter()
                    .map(|d| d.render(&sources[k], 1))
                    .collect();
                failures.push(format!(
                    "{label}: expected {expected:?}, found {got:?}\n{}",
                    rendered.join("\n")
                ));
            }
            let at = |o: usize| position(&sources[k], o);
            for line in text.lines() {
                let Some(rest) = line.trim().strip_prefix("// use ") else {
                    continue;
                };
                let (pos, what) = rest.split_once(' ').expect("`// use L:C what`");
                let row = names
                    .in_order(k)
                    .into_iter()
                    .find(|u| at(u.span.start) == pos)
                    .map(|u| names.describe(k, u, &at));
                if row.as_deref() != Some(what) {
                    failures.push(format!(
                        "{label}: the use at {pos} is {row:?}, expected {what:?}"
                    ));
                }
            }
        }
    }
    assert!(failures.is_empty(), "{}", failures.join("\n\n"));
}

#[test]
fn every_fix_removes_its_diagnostic() {
    let mut fixes = 0;
    let mut failures = Vec::new();
    for case in cases() {
        let (sources, names) = run(&case.texts);
        for (k, diagnostics) in names.diagnostics.iter().enumerate() {
            for d in diagnostics {
                let Some(fix) = &d.fix else { continue };
                fixes += 1;
                let mut texts = case.texts.clone();
                texts[k] = fix.apply(&texts[k]);
                let (_, again) = run(&texts);
                let before = diagnostics.iter().filter(|x| x.code == d.code).count();
                let after = again.diagnostics[k]
                    .iter()
                    .filter(|x| x.code == d.code)
                    .count();
                if after >= before {
                    failures.push(format!(
                        "{} (text {}): the fix of {} at {} leaves it:\n{}",
                        case.file,
                        k + 1,
                        d.code,
                        position(&sources[k], d.span.start),
                        texts[k]
                    ));
                }
            }
        }
    }
    assert!(fixes >= 5, "too few fixes in the cases: {fixes}");
    assert!(failures.is_empty(), "{}", failures.join("\n\n"));
}

#[test]
fn an_unknown_call_suggests_the_closest_name() {
    let (source, names) = {
        let (mut s, n) = run(&["fn f(xs: [Int]) -> Nat = lenght(xs)\n".to_string()]);
        (s.remove(0), n)
    };
    assert_eq!(names.unknown_calls(), vec![("lenght".to_string(), 1)]);
    let d = &names.diagnostics[0][0];
    assert_eq!(d.code.to_string(), "T2002");
    let text = d.render(&source, 1);
    assert!(text.contains("\n  len(xs: [a]) -> Nat"), "{text}");
    assert!(
        text.ends_with("fix 1 (maybe_incorrect): write `len`"),
        "{text}"
    );
}

#[test]
fn a_deduced_signature_is_marked() {
    let (sources, names) = run(&["fn f(xs: [Int]) -> Bool = is_empt(xs)\n".to_string()]);
    let text = names.diagnostics[0][0].render(&sources[0], 1);
    assert!(
        text.contains("is_empty(xs: [a]) -> Bool (deduced from the name only)"),
        "{text}"
    );
}
