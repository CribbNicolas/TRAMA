// Token cost of one construct in the spelling of several languages.
// Usage: node tools/measure_spellings.mjs > docs/research/data/tokens/SPELLINGS.md
// Needs: (cd tools && npm ci), which installs the tokenizers pinned in tools/package-lock.json
// None of the three tokenizers is that of a current model; they are estimates.
import { getEncoding } from "js-tiktoken";
import { countTokens } from "@anthropic-ai/tokenizer";
const o = getEncoding("o200k_base"), c = getEncoding("cl100k_base");

const constructs = {
  "A function with typed parameters": {
    "Kotlin": "fun area(w: Int, h: Int): Int = w * h",
    "Haskell": "area :: Int -> Int -> Int\narea w h = w * h",
    "Rust": "fn area(w: i64, h: i64) -> i64 { w * h }",
    "Swift": "func area(w: Int, h: Int) -> Int { w * h }",
    "Go": "func area(w int, h int) int { return w * h }",
    "Python": "def area(w: int, h: int) -> int:\n    return w * h",
    "TypeScript": "function area(w: number, h: number): number { return w * h }",
    "TRAMA today": "fn area(w: Int, h: Int) -> Int { w * h }",
  },
  "Keep the positive numbers and double them": {
    "Python": "[x * 2 for x in xs if x > 0]",
    "Kotlin": "xs.filter { it > 0 }.map { it * 2 }",
    "Swift": "xs.filter { $0 > 0 }.map { $0 * 2 }",
    "JavaScript": "xs.filter(x => x > 0).map(x => x * 2)",
    "Haskell": "[x * 2 | x <- xs, x > 0]",
    "Elixir": "xs |> Enum.filter(&(&1 > 0)) |> Enum.map(&(&1 * 2))",
    "Rust": "xs.iter().filter(|x| **x > 0).map(|x| x * 2).collect::<Vec<_>>()",
    "TRAMA today": "xs |> filter(x => x > 0) |> map(x => x * 2)",
  },
  "A type with two cases and a function over it": {
    "Haskell": "data Shape = Circle Double | Rect Double Double\narea (Circle r) = 3.14 * r * r\narea (Rect w h) = w * h",
    "OCaml": "type shape = Circle of float | Rect of float * float\nlet area = function Circle r -> 3.14 *. r *. r | Rect (w, h) -> w *. h",
    "Rust": "enum Shape { Circle(f64), Rect(f64, f64) }\nfn area(s: Shape) -> f64 {\n    match s {\n        Shape::Circle(r) => 3.14 * r * r,\n        Shape::Rect(w, h) => w * h,\n    }\n}",
    "Swift": "enum Shape { case circle(Double), rect(Double, Double) }\nfunc area(_ s: Shape) -> Double {\n    switch s {\n    case .circle(let r): return 3.14 * r * r\n    case .rect(let w, let h): return w * h\n    }\n}",
    "Python": "@dataclass\nclass Circle:\n    r: float\n@dataclass\nclass Rect:\n    w: float\n    h: float\ndef area(s: Circle | Rect) -> float:\n    match s:\n        case Circle(r): return 3.14 * r * r\n        case Rect(w, h): return w * h",
    "TypeScript": "type Shape = { kind: \"circle\"; r: number } | { kind: \"rect\"; w: number; h: number }\nfunction area(s: Shape): number {\n  switch (s.kind) {\n    case \"circle\": return 3.14 * s.r * s.r\n    case \"rect\": return s.w * s.h\n  }\n}",
    "TRAMA today": "type Shape = Circle(Float) | Rect(Float, Float)\nfn area(s: Shape) -> Float {\n  match s {\n    Circle(r) => 3.14 * r * r\n    Rect(w, h) => w * h\n  }\n}",
  },
  "Call something that can fail and pass the failure on": {
    "Python (exception, unmarked)": "n = parse(s)",
    "Rust": "let n = parse(s)?;",
    "Swift": "let n = try parse(s)",
    "Zig": "const n = try parse(s);",
    "Go": "n, err := parse(s)\nif err != nil {\n\treturn 0, err\n}",
    "TRAMA today (the mark is derived)": "n = parse(s)",
  },
  "A record with two fields": {
    "Kotlin": "data class Point(val x: Int, val y: Int)",
    "Haskell": "data Point = Point { x :: Int, y :: Int }",
    "TypeScript": "type Point = { x: number; y: number }",
    "Rust": "struct Point { x: i64, y: i64 }",
    "Go": "type Point struct {\n\tx int\n\ty int\n}",
    "Python": "@dataclass\nclass Point:\n    x: int\n    y: int",
    "TRAMA today": "type Point = (x: Int, y: Int)",
  },
  "Bindings in a small function: words, single letters, or nothing": {
    "`let` and `var`": "fn total(xs: [Int]) -> Int {\n  var sum = 0\n  let limit = 100\n  for x in xs {\n    let y = x * 2\n    sum += y\n  }\n  sum\n}\n",
    "`L` and `V`": "fn total(xs: [Int]) -> Int {\n  V sum = 0\n  L limit = 100\n  for x in xs {\n    L y = x * 2\n    sum += y\n  }\n  sum\n}\n",
    "bare name, `var` to reassign": "fn total(xs: [Int]) -> Int {\n  var sum = 0\n  limit = 100\n  for x in xs {\n    y = x * 2\n    sum += y\n  }\n  sum\n}\n",
  },
  "The same small function with braces, indentation and `end`": {
    "Braces": "fn sign(n: Int) -> Int {\n  if n > 0 {\n    1\n  } else if n < 0 {\n    -1\n  } else {\n    0\n  }\n}",
    "Indentation": "fn sign(n: Int) -> Int:\n  if n > 0:\n    1\n  elif n < 0:\n    -1\n  else:\n    0",
    "`end`": "fn sign(n: Int) -> Int\n  if n > 0\n    1\n  elsif n < 0\n    -1\n  else\n    0\n  end\nend",
  },
};

console.log("| Construct | Spelling | characters | o200k_base | cl100k_base | claude (legacy) |");
console.log("|---|---|---|---|---|---|");
for (const [name, forms] of Object.entries(constructs)) {
  const rows = Object.entries(forms).map(([lang, src]) => [lang, src.length, o.encode(src).length, c.encode(src).length, countTokens(src)]);
  rows.sort((a, b) => a[2] - b[2]);
  for (const [lang, chars, a, b, d] of rows) console.log(`| ${name} | ${lang} | ${chars} | ${a} | ${b} | ${d} |`);
}
