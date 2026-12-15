// Token measurements behind docs/research/annexes/D-NERD-and-token-measurements.md.
//
// Usage:  (cd tools && npm ci)      the tokenizers, at the versions pinned in tools/package-lock.json
//         node tools/measure_tokens.mjs
//
// It counts the same programs written in several languages, the same data in several
// result formats, and single lexemes, with three tokenizers:
//   o200k_base and cl100k_base   (OpenAI, bundled in js-tiktoken)
//   claude-legacy                (@anthropic-ai/tokenizer; Anthropic documents it as
//                                 inaccurate for Claude 3 and later, so it is a third
//                                 opinion and not a count for current Claude models)
// Every number is an estimate for the tokenizer named. Quote counts with tokenizer and date.
import { getEncoding } from "js-tiktoken";
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const data = path.join(root, "docs/research/data/tokens");
const read = (file) => fs.readFileSync(path.join(data, file), "utf8");

const counters = [];
for (const name of ["o200k_base", "cl100k_base"]) {
  const encoding = getEncoding(name);
  counters.push([name, (text) => encoding.encode(text).length]);
}
try {
  const { countTokens } = await import("@anthropic-ai/tokenizer");
  counters.push(["claude-legacy", (text) => countTokens(text)]);
} catch {
  console.error("note: @anthropic-ai/tokenizer is not installed; the claude-legacy column is omitted");
}

const NERD = "third_party/nerd/";
const groups = [
  ["math4: four arithmetic functions", "samples/math4/", [
    ["NERD, as published", NERD + "math4.nerd"],
    ["TypeScript, as published by NERD (no types, one line each)", NERD + "math4.published.ts"],
    ["TRAMA, as written", "trama.trama"],
    ["TRAMA, canonical", "trama.canonical.trama"],
    ["Python", "python.py"],
    ["JavaScript", "javascript.js"],
    ["TypeScript, typed", "typescript.ts"],
    ["Rust", "rust.rs"],
    ["Java", "java.java"],
  ]],
  ["calc: dispatch on an operation code, with an error case", "samples/calc/", [
    ["NERD, as published", NERD + "calc.nerd"],
    ["TypeScript, as published by NERD", NERD + "calc.published.ts"],
    ["TRAMA, as written", "trama.trama"],
    ["TRAMA, canonical", "trama.canonical.trama"],
    ["Python", "python.py"],
    ["Rust", "rust.rs"],
  ]],
  ["fizzbuzz", "samples/fizzbuzz/", [
    ["NERD, as published", NERD + "fizzbuzz.nerd"],
    ["TRAMA, as written", "trama.trama"],
    ["TRAMA, canonical", "trama.canonical.trama"],
    ["Python", "python.py"],
    ["JavaScript", "javascript.js"],
    ["TypeScript, typed", "typescript.ts"],
    ["Rust", "rust.rs"],
  ]],
  ["factorial: a loop with two variables", "samples/factorial/", [
    ["NERD, as published", NERD + "factorial.nerd"],
    ["TRAMA, as written", "trama.trama"],
    ["TRAMA, canonical", "trama.canonical.trama"],
    ["Python", "python.py"],
    ["JavaScript", "javascript.js"],
    ["TypeScript, typed", "typescript.ts"],
    ["Rust", "rust.rs"],
  ]],
  ["top-customers: filter, group, sum, sort, take", "samples/top-customers/", [
    ["TRAMA, as written", "trama.trama"],
    ["TRAMA, canonical", "trama.canonical.trama"],
    ["Python", "python.py"],
    ["TypeScript, typed", "typescript.ts"],
    ["Rust", "rust.rs"],
  ]],
  ["parse-config: text parsing with two failure cases", "samples/parse-config/", [
    ["TRAMA, as written", "trama.trama"],
    ["TRAMA, canonical", "trama.canonical.trama"],
    ["Python", "python.py"],
    ["TypeScript, typed", "typescript.ts"],
    ["Rust", "rust.rs"],
  ]],
  ["tool-call: one call to an MCP tool with one argument", "samples/tool-call/", [
    ["NERD, as published", NERD + "tool-call.nerd"],
    ["TRAMA", "trama.trama"],
    ["TypeScript in a Code Mode", "typescript-code-mode.ts"],
    ["JSON tool call", "json-tool-call.json"],
  ]],
  ["records: the same eight records returned to the model", "samples/records/", [
    ["JSON, indented", "json-pretty.json"],
    ["JSON, compact", "json-compact.json"],
    ["TOON, tabular", "toon.toon"],
    ["TRAMA values, one constructor per row", "trama-values.txt"],
    ["TRAMA table: the type once, then rows", "trama-table.txt"],
  ]],
  ["put-answer: a saved change", "samples/put-answer/", [
    ["Compact text (TRAMA-03)", "saved.text.txt"],
    ["JSON, indented", "saved.json"],
    ["JSON, compact", "saved.compact.json"],
  ]],
  ["put-answer: a type error with a fix", "samples/put-answer/", [
    ["Compact text (TRAMA-03)", "error.text.txt"],
    ["JSON, indented", "error.json"],
    ["JSON, compact", "error.compact.json"],
  ]],
  ["put-answer: a failed law with its counterexample", "samples/put-answer/", [
    ["Compact text (TRAMA-03)", "law.text.txt"],
    ["JSON, indented", "law.json"],
    ["JSON, compact", "law.compact.json"],
  ]],
];

const header = `| Variant | Characters | ${counters.map(([name]) => name).join(" | ")} |`;
const rule = `|---|---:|${counters.map(() => "---:").join("|")}|`;
const row = (label, text) => `| ${label} | ${text.length} | ${counters.map(([, count]) => count(text)).join(" | ")} |`;

for (const [title, dir, variants] of groups) {
  console.log(`\n### ${title}\n\n${header}\n${rule}`);
  for (const [label, file] of variants) {
    const text = read(file.startsWith(NERD) ? file : dir + file).trimEnd();
    console.log(row(label, text));
  }
}

// Code travels to a tool inside a JSON string: every line break and every quote is escaped.
const asArgument = [
  ["top-customers", "samples/top-customers/", [["TRAMA, as written", "trama.trama"], ["Python", "python.py"], ["TypeScript, typed", "typescript.ts"], ["Rust", "rust.rs"]]],
  ["parse-config", "samples/parse-config/", [["TRAMA, as written", "trama.trama"], ["Python", "python.py"], ["TypeScript, typed", "typescript.ts"], ["Rust", "rust.rs"]]],
  ["fizzbuzz", "samples/fizzbuzz/", [["TRAMA, as written", "trama.trama"], ["Python", "python.py"], ["TypeScript, typed", "typescript.ts"], ["Rust", "rust.rs"]]],
];
console.log(`\n### as a tool argument: the same code as plain text and inside a JSON string (${counters.map(([name]) => name).join(" / ")})\n`);
console.log("| Task | Variant | Lines | Plain text | JSON string | Added, first tokenizer |\n|---|---|---:|---|---|---:|");
for (const [task, dir, variants] of asArgument) {
  for (const [label, file] of variants) {
    const text = read(dir + file).trimEnd();
    const plain = counters.map(([, count]) => count(text));
    const escaped = counters.map(([, count]) => count(JSON.stringify(text)));
    console.log(`| ${task} | ${label} | ${text.split("\n").length} | ${plain.join("/")} | ${escaped.join("/")} | ${Math.round((100 * (escaped[0] - plain[0])) / plain[0])}% |`);
  }
}

// Formatting: the canonical examples with and without indentation (indentation means nothing in TRAMA).
console.log(`\n### formatting: canonical examples with and without indentation\n\n${header}\n${rule}`);
let withIndent = "";
for (const file of fs.readdirSync(path.join(root, "spec/examples")).filter((name) => name.endsWith(".trama")).sort()) {
  withIndent += fs.readFileSync(path.join(root, "spec/examples", file), "utf8");
}
const code = withIndent.split("\n").filter((line) => !line.trimStart().startsWith("//")).join("\n");
console.log(row("spec/examples, comments removed", code.trimEnd()));
console.log(row("the same, leading indentation removed", code.split("\n").map((line) => line.trimStart()).join("\n").trimEnd()));
console.log(row("the same, blank lines removed too", code.split("\n").map((line) => line.trimStart()).filter(Boolean).join("\n").trimEnd()));

// Single lexemes, as they appear inside code (after a space).
const pieces = [
  ["+", "plus"], ["-", "minus"], ["*", "times"], ["/", "over"], ["%", "mod"],
  ["==", "eq"], ["===", "eq"], ["!=", "neq"], ["<", "lt"], [">", "gt"], ["<=", "lte"], [">=", "gte"],
  ["&&", "and"], ["||", "or"], ["!", "not"],
  ["0", "zero"], ["1", "one"], ["3", "three"], ["10", "ten"], ["15", "fifteen"],
  ["return", "ret"], ["function", "fn"], ["=>", null], ["->", null], ["|>", null],
  ["{", null], ["}", null], ["(", null], [")", null], ["()", null], ["{}", null], [");", null], ["})", null], ["});", null],
  [":", null], [";", null], [",", null], ["!==", null], ["?", null], ["??", null],
];
console.log(`\n### lexemes: a symbol and the word NERD uses for it, each after one space\n`);
console.log(`| Symbol | ${counters.map(([name]) => name).join(" | ")} | Word | ${counters.map(([name]) => name).join(" | ")} |`);
console.log(`|---|${counters.map(() => "---:").join("|")}|---|${counters.map(() => "---:").join("|")}|`);
for (const [symbol, word] of pieces) {
  const shown = symbol.replace(/\|/g, "\\|");
  const left = counters.map(([, count]) => count(" " + symbol)).join(" | ");
  const right = word ? counters.map(([, count]) => count(" " + word)).join(" | ") : counters.map(() => "").join(" | ");
  console.log(`| \`${shown}\` | ${left} | ${word ? "`" + word + "`" : ""} | ${right} |`);
}

// TRAMA's own vocabulary, each after one space: what a keyword, a type name or a library name costs.
const triple = (text) => counters.map(([, count]) => count(text)).join("/");
const vocabulary = [
  ["keywords", ["fn", "law", "plan", "tool", "let", "var", "if", "else", "match", "for", "in", "while", "break", "continue", "return", "fail", "try", "catch", "with", "implies", "distinct", "true", "false"]],
  ["built-in types", ["Bool", "Int", "Nat", "Float", "Str", "Duration", "Time", "Map", "Set", "Option", "Json", "Some", "None"]],
  ["sized types", ["I8", "I16", "I32", "I64", "U8", "U16", "U32", "U64", "F32", "F64"]],
  ["library names, one word", ["filter", "map", "take", "len", "enumerate", "sum", "sort", "range", "trim", "lines", "get", "has"]],
  ["library names, two words", ["group_by", "sum_by", "sort_by", "sort_desc", "to_str", "starts_with", "split_once", "parse_nat", "top_k", "uniq_by"]],
  ["plan directives", ["columns", "rows", "presized", "arena", "inline", "noinline", "specialize", "simd", "par", "per_chunk", "approx", "inplace"]],
  ["punctuation", ["=>", "->", "|>", "! {", "[:]", "?", "@7c1e"]],
];
console.log(`\n### TRAMA vocabulary: tokens per lexeme (${counters.map(([name]) => name).join(" / ")})\n`);
console.log("| Group | Lexemes |\n|---|---|");
for (const [group, items] of vocabulary) {
  console.log(`| ${group} | ${items.map((item) => "`" + item.replace(/\|/g, "\\|") + "` " + triple(" " + item)).join(", ")} |`);
}

// The same construct written in different ways.
const alternatives = [
  ["a small function", [
    "fn add(a: Float, b: Float) -> Float = a + b",
    "fn add(a, b: Float) -> Float = a + b",
    "fn add a b\nret a plus b",
    "def add(a, b):\n    return a + b",
    "function add(a: number, b: number): number {\n  return a + b;\n}",
  ]],
  ["a conditional value", [
    "if c { a } else { b }",
    "if c then a else b",
    "c ? a : b",
    "a if c else b",
  ]],
  ["a test on a number", ["i % 15 == 0", "i mod 15 eq zero", "x = 0", "x=0"]],
  ["a filter over records", [
    "|> filter(.status == Paid)",
    "|> filter(o => o.status == Paid)",
    ".filter(o => o.status === \"paid\")",
    "[o for o in orders if o.status == Status.PAID]",
  ]],
  ["an effect row", [
    "! {fail ConfigError}",
    "! {github.read, slack.write, clock, fail ToolError}",
    "! {github.read@7c1e, slack.write@e09a, clock, fail ToolError}",
  ]],
  ["two typed parameters", ["orders: [Order], n: Nat", "orders: Order[], n: number", "orders: &[Order], n: usize"]],
];
console.log(`\n### alternatives: the same construct in different notations (${counters.map(([name]) => name).join(" / ")})\n`);
console.log("| Construct | Notation | Tokens |\n|---|---|---|");
for (const [construct, notations] of alternatives) {
  for (const notation of notations) {
    const shown = notation.replace(/\n/g, "⏎").replace(/\|/g, "\\|");
    console.log(`| ${construct} | \`${shown}\` | ${triple(notation)} |`);
  }
}

// Forms that the second round of proposals (ADR-0009 to ADR-0016) would add.
const proposals = [
  ["an example law, value written by the author", ['law shop.top_example() = top(shop.sample(), 2) == [(CustomerId("ana"), 120.0), (CustomerId("luz"), 80.5)]']],
  ["an example law, value left to the tool", ["law shop.top_example() = top(shop.sample(), 2) == ?"]],
  ["one read per element, TRAMA", ["let cs = issues |> map(i => github.comments(repo, i.number))"]],
  ["one read per element, TypeScript", ["const cs = await Promise.all(issues.map((i) => github.comments({ repo, number: i.number })));"]],
  ["one read per element, Python", ["cs = await asyncio.gather(*(github.comments(repo, i.number) for i in issues))"]],
  ["a rewrite of every call", ['{"op":"rewrite","from":"shop.top(?o, ?n)","to":"shop.top(?o, ?n, Desc)"}']],
  ["a rename", ['{"op":"rename","name":"shop.top","to":"shop.top_customers"}']],
  ["a replace inside a definition", ['{"op":"replace","name":"shop.top","old":"take(n)","new":"take(n + 1)"}']],
  ["the flows of a script", ["flows\n  slack.post.channel  constant\n  slack.post.text     github.read"]],
  ["a behaviour line, same", ["behaviour same on 200 inputs"]],
  ["a behaviour line, different", ["behaviour differs: top([], 1) was [] now fail Empty"]],
  ["a cost line", ["cost was n, now n * m: `has(paid, i.id)` scans a list inside `filter`    fix fx52b1: build a Set first"]],
  ["kept bindings", ["kept issues : [Issue] (20), stale : [Issue] (3)"]],
  ["a strength line", ["strength 7 of 9; not noticed: `>` to `>=` at 3:14, `take(n)` removed at 5:3"]],
];
console.log(`\n### proposals: forms the second round would add (${counters.map(([name]) => name).join(" / ")})\n`);
console.log("| What | Text | Tokens |\n|---|---|---|");
for (const [what, texts] of proposals) {
  for (const text of texts) {
    console.log(`| ${what} | \`${text.replace(/\n/g, "⏎").replace(/\|/g, "\\|")}\` | ${triple(text)} |`);
  }
}

