//! Tests of the tree, the parser and the printer (T-003). The agreement with the reference parser is
//! checked by `tools/check_parser.py`; these check what it cannot.

use std::path::PathBuf;
use std::time::{Duration, Instant};
use trama_core::parser::{MAX_DIAGNOSTICS, parse};
use trama_core::print::{outline, print};
use trama_core::source::Source;
use trama_core::tree::ItemKind;

fn root() -> PathBuf {
    PathBuf::from(env!("CARGO_MANIFEST_DIR")).join("../..")
}

/// The five canonical programs against the trees a person has read. `TRAMA_WRITE_TREES=1` writes
/// them instead, for a change of the tree that is meant; the diff then shows what changed.
#[test]
fn the_canonical_programs_give_the_trees_that_were_read() {
    let programs = ["kernel", "settings", "shop", "triage", "stage3/plans"];
    for name in programs {
        let path = root().join(format!("spec/examples/{name}.trama"));
        let text = std::fs::read_to_string(&path).expect("the canonical program");
        let source = Source::new(name, text);
        let parsed = parse(source.text());
        assert!(parsed.diagnostics.is_empty(), "{name} does not parse");
        let tree = outline(&parsed.program, Some(&source));
        let file = PathBuf::from(env!("CARGO_MANIFEST_DIR"))
            .join("tests/trees")
            .join(format!("{}.tree", name.replace('/', "-")));
        if std::env::var("TRAMA_WRITE_TREES").is_ok() {
            std::fs::write(&file, &tree).expect("write the tree");
        }
        let expected = std::fs::read_to_string(&file).expect("the tree file");
        assert_eq!(tree, expected, "the tree of {name} changed");
    }
}

#[test]
fn it_goes_on_after_a_failed_definition() {
    let text = "fn f() -> Int = 1\nfn g( = 2\nfn h( = 3\nfn k() -> Int = 4";
    let source = Source::new("t", text);
    let parsed = parse(text);
    let at: Vec<(usize, usize)> = parsed
        .diagnostics
        .iter()
        .map(|d| source.line_col(d.span.start))
        .collect();
    assert_eq!(at, vec![(2, 7), (3, 7)]);
    let kinds: Vec<&str> = parsed
        .program
        .items
        .iter()
        .map(|i| match &i.kind {
            ItemKind::Function(f) => f.path[0].text.as_str(),
            ItemKind::Hole => "hole",
            _ => "other",
        })
        .collect();
    assert_eq!(kinds, vec!["f", "hole", "hole", "k"]);
}

#[test]
fn a_definition_not_at_column_1_is_not_a_place_to_resume() {
    let parsed = parse("fn g( = 2\n  fn h() -> Int = 3\nfn k() -> Int = 4");
    assert_eq!(parsed.diagnostics.len(), 1);
    assert_eq!(parsed.program.items.len(), 2);
}

#[test]
fn twenty_diagnostics_are_kept_and_the_rest_counted() {
    let text: String = (0..25).map(|n| format!("fn f{n}( = 1\n")).collect();
    let parsed = parse(&text);
    assert_eq!(parsed.diagnostics.len(), MAX_DIAGNOSTICS);
    assert_eq!(parsed.more, 5);
    assert_eq!(parsed.program.items.len(), 25);
}

/// On a thread with the stack the parser's note asks for: a test thread has 2 MB.
#[test]
fn deep_nesting_is_an_error_and_not_a_crash() {
    std::thread::Builder::new()
        .stack_size(4 << 20)
        .spawn(deep_nesting)
        .expect("a thread")
        .join()
        .expect("no crash");
}

fn deep_nesting() {
    let text = format!("x = {}", "(".repeat(2000));
    let started = Instant::now();
    let parsed = parse(&text);
    assert!(started.elapsed() < Duration::from_secs(1));
    assert_eq!(parsed.diagnostics.len(), 1);
    assert_eq!(parsed.diagnostics[0].code.to_string(), "T1002");
    // Two hundred and fifty levels parse; so do types and patterns that deep.
    let ok = format!("x = {}1{}", "(".repeat(250), ")".repeat(250));
    assert!(parse(&ok).diagnostics.is_empty());
    let deep_type = format!(
        "fn f(x: {}Int{}) -> Int = 1",
        "[".repeat(250),
        "]".repeat(250)
    );
    assert!(parse(&deep_type).diagnostics.is_empty());
    let blocks = format!("x = {}1{}", "{".repeat(300), "}".repeat(300));
    assert_eq!(parse(&blocks).diagnostics[0].code.to_string(), "T1002");
}

#[test]
fn the_coded_diagnostics_carry_their_codes() {
    for (text, code, at) in [
        ("x = a < b < c", "T1011", (1, 11)),
        ("n = xs |> len + 1", "T1012", (1, 15)),
        ("x = .f", "T1020", (1, 5)),
        ("fn f() = 1", "T1016", (1, 8)),
        ("x = 1 +", "T1001", (1, 8)),
    ] {
        let source = Source::new("t", text);
        let parsed = parse(text);
        let d = &parsed.diagnostics[0];
        assert_eq!(d.code.to_string(), code, "{text}");
        assert_eq!(source.line_col(d.span.start), at, "{text}");
        assert!(!d.found.is_empty() && !d.expected.is_empty(), "{text}");
    }
}

#[test]
fn documentation_belongs_to_the_definition_below_it() {
    let text = "// plain\n/// One.\n///  Two.\nfn f() -> Int = 1\n\n/// Lost.\n\nfn g() -> Int = 2\n//// rule\nfn h() -> Int = 3";
    let parsed = parse(text);
    let docs: Vec<Vec<String>> = parsed
        .program
        .items
        .iter()
        .map(|i| i.docs.clone())
        .collect();
    assert_eq!(
        docs,
        vec![
            vec![" One.".to_string(), "  Two.".to_string()],
            vec![],
            vec![]
        ]
    );
    let again = parse(&print(&parsed.program));
    assert_eq!(
        outline(&again.program, None),
        outline(&parsed.program, None)
    );
}

#[test]
fn a_string_is_its_decoded_text_and_its_expressions() {
    let parsed = parse("x = \"a\\u{42}\\{c\\} {n + 1}!\"");
    let tree = outline(&parsed.program, None);
    assert!(tree.contains("Part \"aB{c} \""), "{tree}");
    assert!(tree.contains("Interpolation\n"), "{tree}");
    assert!(tree.contains("Part \"!\""), "{tree}");
}

#[test]
fn it_never_panics() {
    // The 10,000 strings of random bytes of the lexer's test, then 10,000 of random tokens.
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
        let _ = parse(&text);
    }
    let words = [
        "fn", "type", "law", "tool", "plan", "let", "var", "if", "else", "match", "for", "in",
        "while", "return", "fail", "try", "catch", "with", "implies", "distinct", "true", "x", "T",
        "1", "2.5", "3s", "\"s{x}\"", "?", "?h", "(", ")", "[", "]", "{", "}", ",", ":", ".", "=",
        "+", "-", "*", "/", "%", "<", ">", "!", "|", "|>", "=>", "->", "==", "&&", "||", ";", "#",
        "@", "\n", " ",
    ];
    for _ in 0..10_000 {
        let len = (next() % 40) as usize;
        let text: Vec<&str> = (0..len)
            .map(|_| words[(next() % words.len() as u64) as usize])
            .collect();
        let text = text.join(" ");
        let parsed = parse(&text);
        if parsed.diagnostics.is_empty() {
            let again = parse(&print(&parsed.program));
            assert!(again.diagnostics.is_empty(), "{text:?}");
        }
    }
}

#[test]
fn the_tree_holds_no_spelling() {
    let tree =
        std::fs::read_to_string(PathBuf::from(env!("CARGO_MANIFEST_DIR")).join("src/tree.rs"))
            .expect("tree.rs");
    let code: String = tree
        .lines()
        .map(|line| line.split("//").next().unwrap_or(""))
        .collect::<Vec<_>>()
        .join("\n");
    assert!(!code.contains('"'), "a string literal in tree.rs");
    assert!(
        !code.contains("TokenKind") && !code.contains("lexer"),
        "tree.rs knows the lexer"
    );
}

/// Every node's id is unique within one text, through the saved position of `type_decl`, the parsers
/// of interpolations and recovery. The ids are read from the tree's `Debug` form.
#[test]
fn every_id_is_unique() {
    let mut texts: Vec<String> = ["kernel", "settings", "shop", "triage", "stage3/plans"]
        .iter()
        .map(|name| {
            std::fs::read_to_string(root().join(format!("spec/examples/{name}.trama"))).unwrap()
        })
        .collect();
    texts.push(
        "type T = A(x: Int) | B\ntype U = Map[Str, Int]\nfn f( = 1\nx = \"{a} {b + \"{c}\"}\""
            .into(),
    );
    for text in texts {
        let parsed = parse(&text);
        let debug = format!("{:?}", parsed.program);
        let ids: Vec<&str> = debug
            .split("NodeId(")
            .skip(1)
            .map(|s| s.split(')').next().unwrap())
            .collect();
        let unique: std::collections::BTreeSet<&str> = ids.iter().copied().collect();
        assert!(ids.len() > 10);
        assert_eq!(ids.len(), unique.len(), "a repeated id in {text:?}");
    }
}
