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

/// The node kinds that no canonical program has, in one text. Not a `.trama` file, which would be a
/// sample of `check_examples.py`.
const CONSTRUCTS: &str = r#"/// Sends one message.
tool mail.send(to: Str, body: Str) -> () ! {mail.write, fail MailError}

type Pair[a, b](first: a, second: b)
type Shape = Circle(Float) | Square(side: Float) | Empty
type Handler = (Str) -> Bool ! {io}

fn walk(xs: [Int], limit: Int) -> Int ! {fail Stop} {
  var total = 0
  while total < limit {
    for (i, x) in enumerate(xs) {
      if x == 0 { break } else if x < 0 { continue } else { total += x }
    }
    return total
  }
  let ok = true
  let n = try parse(total) catch { Bad(m) => fail Stop(m) }
  let s = xs |> ? |> map(((a, b)) => a)
  let p = point with (x: 1)
  let q = ((a)) => a
  match total {
    0 => ?todo
    -1 => false
    k if k > 9 => k
    _ => ?
  }
}
"#;

/// The tree of `CONSTRUCTS`, read against it like the five others (the fresh review of T-003).
#[test]
fn every_kind_of_node_has_a_tree_that_was_read() {
    let source = Source::new("constructs", CONSTRUCTS.to_string());
    let parsed = parse(source.text());
    assert!(parsed.diagnostics.is_empty());
    let tree = outline(&parsed.program, Some(&source));
    let file = PathBuf::from(env!("CARGO_MANIFEST_DIR")).join("tests/trees/constructs.tree");
    if std::env::var("TRAMA_WRITE_TREES").is_ok() {
        std::fs::write(&file, &tree).expect("write the tree");
    }
    assert_eq!(tree, std::fs::read_to_string(&file).expect("the tree file"));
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

/// Each chain the parser builds in a loop, and `else if`, counts one level per link, so that no tree
/// is deeper than the limit: a long chain is T1002 and not a crash, on the stack the parser's note
/// asks for. The tree is dropped, printed and outlined as deep as it is (the fresh review of T-003).
#[test]
fn long_chains_are_bounded() {
    std::thread::Builder::new()
        .stack_size(4 << 20)
        .spawn(long_chains)
        .expect("a thread")
        .join()
        .expect("no crash");
}

fn long_chains() {
    for (name, head, link, tail) in [
        ("member", "x = a", ".b", ""),
        ("position", "x = a", ".0", ""),
        ("operator", "x = a", " + a", ""),
        ("logic", "x = a", " && a", ""),
        ("call", "x = a", "(b)", ""),
        ("index", "x = a", "[0]", ""),
        ("pipeline", "x = a", " |> f", ""),
        ("catch", "x = a", " catch { e => b }", ""),
        ("with", "x = a", " with (c: d)", ""),
        ("else if", "x = if a {1}", " else if a {1}", " else {2}"),
    ] {
        let short = format!("{head}{}{tail}", link.repeat(200));
        let parsed = parse(&short);
        assert!(parsed.diagnostics.is_empty(), "{name}: 200 links parse");
        let again = parse(&print(&parsed.program));
        assert_eq!(
            outline(&again.program, None),
            outline(&parsed.program, None),
            "{name}"
        );
        for n in [300, 100_000] {
            let long = format!("{head}{}{tail}", link.repeat(n));
            let parsed = parse(&long);
            let codes: Vec<String> = parsed
                .diagnostics
                .iter()
                .map(|d| d.code.to_string())
                .collect();
            assert_eq!(codes, vec!["T1002"], "{name}: {n} links");
        }
    }
}

/// An integer before a `.` is printed with a space, or `1 .0` would come back as the float `1.0`.
#[test]
fn a_member_of_a_number_keeps_its_tokens() {
    for text in [
        "x = 1 .0",
        "x = 0 .0 .1",
        "x = a / -1 .0",
        "x = 2.5 .0",
        "x = 1 .a",
    ] {
        let parsed = parse(text);
        assert!(parsed.diagnostics.is_empty(), "{text}");
        let printed = print(&parsed.program);
        let again = parse(&printed);
        assert_eq!(
            outline(&again.program, None),
            outline(&parsed.program, None),
            "{text} printed {printed:?}"
        );
    }
}

/// The attempt to read an alias does not turn T1002 into another error.
#[test]
fn a_deep_alias_is_too_deep_and_not_a_sum() {
    let text = format!("type T = {}Int{}", "[".repeat(300), "]".repeat(300));
    let parsed = std::thread::Builder::new()
        .stack_size(4 << 20)
        .spawn(move || parse(&text).diagnostics[0].code.to_string())
        .expect("a thread")
        .join()
        .expect("no crash");
    assert_eq!(parsed, "T1002");
}

/// An error inside a string is reported at its character, and the start of the string is a note
/// (TRAMA-01 §2; T-013, row 17).
#[test]
fn an_error_in_a_string_is_at_its_character() {
    for (text, code, at) in [
        ("\nx = \"{a $}\"", "T1001", (2, 9)),
        ("ab\nx = \"{a b c d $}\"", "T1001", (2, 15)),
        ("a = 1\nb = 2\nx = \"abc {010}\"", "T1014", (3, 11)),
        ("x = \"{010}\"", "T1014", (1, 7)),
        ("x = \"{a +}\"", "T1001", (1, 10)),
        ("x = \"{a < b < c}\"", "T1011", (1, 13)),
        ("x = \"a}\"", "T1001", (1, 7)),
        ("x = \"a{b\"", "T1001", (1, 7)),
    ] {
        let source = Source::new("t", text);
        let parsed = parse(text);
        let d = &parsed.diagnostics[0];
        assert_eq!(d.code.to_string(), code, "{text:?}");
        assert_eq!(source.line_col(d.span.start), at, "{text:?}");
        assert!(
            d.notes
                .iter()
                .any(|n| n.starts_with("in the string that starts at ")),
            "{text:?}"
        );
    }
}

/// The parser's rows of T-013: each form refused with its own code, at the place to correct.
#[test]
fn the_decided_forms_are_refused() {
    for (text, code, at) in [
        ("x = a |> f[0]", "T1021", (1, 11)),
        ("x = a |> f(b).len()", "T1021", (1, 14)),
        ("x = a |> f(b)(c)", "T1021", (1, 14)),
        ("x = a |> f with (c: d)", "T1021", (1, 12)),
        ("x = a |> f\n  .g", "T1021", (2, 3)),
        ("x = (a,)", "T1022", (1, 7)),
        ("match s { \"{x}\" => 1 }", "T1023", (1, 12)),
        ("match s { \"}\" => 1 }", "T1001", (1, 12)),
        ("type T = Map[Str, Int] | B", "T1001", (1, 24)),
    ] {
        let source = Source::new("t", text);
        let parsed = parse(text);
        let d = &parsed.diagnostics[0];
        assert_eq!(d.code.to_string(), code, "{text:?}");
        assert_eq!(source.line_col(d.span.start), at, "{text:?}");
    }
    let fix = parse("x = a |> f(b).len()").diagnostics[0].fix.clone();
    assert_eq!(
        fix.map(|f| f.edits[0].replacement.clone()),
        Some("(a |> f(b))".to_string())
    );
    for text in [
        "x = a |> f.g",
        "x = orders |> shop.top(3)",
        "x = (a |> f(b)).len()",
        "x = (a, b,)",
        "x = (a,) => a",
        "x = a catch { e => b } |> f",
        "match s { \"\\{x\\}\" => 1 }",
        "match s { \"\\u{7B}\" => 1 }",
        "type T = A(x: Int) | B",
        "type T = A\n  | B",
        "type T = Map[Str, Int]",
    ] {
        assert!(parse(text).diagnostics.is_empty(), "{text:?}");
    }
    let chain = format!("x = a{}", " + a".repeat(300));
    assert!(
        parse(&chain).diagnostics[0]
            .message
            .contains("bind part of the chain with `let`")
    );
}

/// The deepest text the limit allows, of every kind of level, parses, prints and is read again on a
/// thread of 4 MB in a debug build: the stack an embedder must give the core (crates/core/README.md).
#[test]
fn the_deepest_text_fits_in_four_megabytes() {
    std::thread::Builder::new()
        .stack_size(4 << 20)
        .spawn(deepest)
        .expect("a thread")
        .join()
        .expect("no crash");
}

fn deepest() {
    let n = 255;
    let kinds: Vec<(&str, String)> = vec![
        (
            "parentheses",
            format!("x = {}a{}", "(".repeat(n), ")".repeat(n)),
        ),
        ("lists", format!("x = {}a{}", "[".repeat(n), "]".repeat(n))),
        (
            "blocks",
            format!("x = {}a{}", "{ ".repeat(n), " }".repeat(n)),
        ),
        (
            "ifs",
            format!("x = {}1{}", "if a { ".repeat(n), " } else { 2 }".repeat(n)),
        ),
        ("negations", format!("x = {}a", "!".repeat(n))),
        ("operators", format!("x = a{}", " + a".repeat(n))),
        ("fields", format!("x = a{}", ".b".repeat(n))),
        ("calls", format!("x = a{}", "(b)".repeat(n))),
        ("stages", format!("x = a{}", " |> f".repeat(n))),
        (
            "else ifs",
            format!(
                "x = if a {{ 1 }}{} else {{ 2 }}",
                " else if a { 1 }".repeat(n - 1)
            ),
        ),
        (
            "types",
            format!("fn f(x: {}Int{}) -> () = ()", "[".repeat(n), "]".repeat(n)),
        ),
        (
            "patterns",
            format!("let {}a{} = x", "(".repeat(n), ", b)".repeat(n)),
        ),
    ];
    for (name, text) in kinds {
        let parsed = parse(&text);
        assert!(
            parsed.diagnostics.is_empty(),
            "{name}: {:?}",
            parsed.diagnostics.first()
        );
        let again = parse(&print(&parsed.program));
        assert_eq!(
            outline(&again.program, None),
            outline(&parsed.program, None),
            "{name}"
        );
        // The pass over names walks every level too; what it finds here does not matter.
        let _ = trama_core::names::resolve(&[(text.as_str(), &parsed.program)]);
    }
}
