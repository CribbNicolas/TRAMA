# Token measurements

Generated on 2026-12-17 by `node tools/measure_tokens.mjs` with js-tiktoken 1.0.21 (`o200k_base`, `cl100k_base`) and @anthropic-ai/tokenizer 0.0.4 (`claude-legacy`).

Every count is for the tokenizer named in its column. `claude-legacy` is the tokenizer Anthropic published for earlier models and is not accurate for Claude 3 or later; it is here as a third opinion. No count in this file is a count for a current Claude model.

The samples are in `samples/` and `third_party/nerd/`. Each file is read with its trailing whitespace removed. Regenerate this file after changing any sample.

### math4: four arithmetic functions

| Variant | Characters | o200k_base | cl100k_base | claude-legacy |
|---|---:|---:|---:|---:|
| NERD, as published | 100 | 39 | 39 | 42 |
| TypeScript, as published by NERD (no types, one line each) | 147 | 52 | 52 | 59 |
| TRAMA, as written | 178 | 67 | 67 | 71 |
| TRAMA, canonical | 181 | 67 | 67 | 74 |
| Python | 136 | 47 | 47 | 54 |
| JavaScript | 161 | 56 | 56 | 70 |
| TypeScript, typed | 257 | 76 | 76 | 90 |
| Rust | 181 | 88 | 88 | 98 |
| Java | 346 | 86 | 86 | 91 |

### calc: dispatch on an operation code, with an error case

| Variant | Characters | o200k_base | cl100k_base | claude-legacy |
|---|---:|---:|---:|---:|
| NERD, as published | 259 | 62 | 62 | 63 |
| TypeScript, as published by NERD | 392 | 124 | 124 | 137 |
| TRAMA, as written | 178 | 70 | 70 | 63 |
| TRAMA, canonical | 197 | 76 | 76 | 69 |
| Python | 199 | 67 | 66 | 59 |
| Rust | 217 | 78 | 78 | 83 |

### fizzbuzz

| Variant | Characters | o200k_base | cl100k_base | claude-legacy |
|---|---:|---:|---:|---:|
| NERD, as published | 189 | 60 | 60 | 64 |
| TRAMA, as written | 204 | 85 | 85 | 91 |
| TRAMA, canonical | 238 | 94 | 94 | 101 |
| Python | 252 | 77 | 77 | 79 |
| JavaScript | 242 | 88 | 88 | 95 |
| TypeScript, typed | 256 | 91 | 91 | 98 |
| Rust | 320 | 94 | 94 | 107 |

### factorial: a loop with two variables

| Variant | Characters | o200k_base | cl100k_base | claude-legacy |
|---|---:|---:|---:|---:|
| NERD, as published | 104 | 32 | 32 | 30 |
| TRAMA, as written | 116 | 46 | 46 | 40 |
| TRAMA, canonical | 116 | 46 | 46 | 40 |
| Python | 120 | 38 | 38 | 32 |
| JavaScript | 129 | 44 | 44 | 45 |
| TypeScript, typed | 145 | 47 | 47 | 48 |
| Rust | 146 | 50 | 50 | 48 |

### top-customers: filter, group, sum, sort, take

| Variant | Characters | o200k_base | cl100k_base | claude-legacy |
|---|---:|---:|---:|---:|
| TRAMA, as written | 198 | 69 | 68 | 79 |
| TRAMA, canonical | 198 | 69 | 68 | 79 |
| Python | 280 | 66 | 65 | 71 |
| TypeScript, typed | 353 | 104 | 101 | 115 |
| Rust | 428 | 122 | 120 | 138 |

### parse-config: text parsing with two failure cases

| Variant | Characters | o200k_base | cl100k_base | claude-legacy |
|---|---:|---:|---:|---:|
| TRAMA, as written | 477 | 142 | 142 | 157 |
| TRAMA, canonical | 498 | 148 | 148 | 163 |
| Python | 572 | 134 | 134 | 147 |
| TypeScript, typed | 677 | 198 | 196 | 212 |
| Rust | 695 | 175 | 174 | 198 |

### tool-call: one call to an MCP tool with one argument

| Variant | Characters | o200k_base | cl100k_base | claude-legacy |
|---|---:|---:|---:|---:|
| NERD, as published | 105 | 27 | 27 | 38 |
| TRAMA | 53 | 10 | 10 | 15 |
| TypeScript in a Code Mode | 69 | 15 | 15 | 19 |
| JSON tool call | 78 | 19 | 19 | 22 |

### records: the same eight records returned to the model

| Variant | Characters | o200k_base | cl100k_base | claude-legacy |
|---|---:|---:|---:|---:|
| JSON, indented | 1315 | 448 | 449 | 426 |
| JSON, compact | 978 | 272 | 273 | 273 |
| TOON, tabular | 527 | 202 | 203 | 191 |
| TRAMA values, one constructor per row | 1020 | 328 | 329 | 324 |
| TRAMA table: the type once, then rows | 609 | 224 | 225 | 219 |

### put-answer: a saved change

| Variant | Characters | o200k_base | cl100k_base | claude-legacy |
|---|---:|---:|---:|---:|
| Compact text (TRAMA-03) | 117 | 43 | 42 | 43 |
| JSON, indented | 326 | 113 | 112 | 111 |
| JSON, compact | 208 | 65 | 64 | 67 |

### put-answer: a type error with a fix

| Variant | Characters | o200k_base | cl100k_base | claude-legacy |
|---|---:|---:|---:|---:|
| Compact text (TRAMA-03) | 206 | 69 | 69 | 71 |
| JSON, indented | 542 | 171 | 171 | 174 |
| JSON, compact | 354 | 116 | 112 | 119 |

### put-answer: a failed law with its counterexample

| Variant | Characters | o200k_base | cl100k_base | claude-legacy |
|---|---:|---:|---:|---:|
| Compact text (TRAMA-03) | 229 | 80 | 78 | 78 |
| JSON, indented | 524 | 175 | 173 | 175 |
| JSON, compact | 357 | 114 | 110 | 115 |

### as a tool argument: the same code as plain text and inside a JSON string (o200k_base / cl100k_base / claude-legacy)

| Task | Variant | Lines | Plain text | JSON string | Added, first tokenizer |
|---|---|---:|---|---|---:|
| top-customers | TRAMA, as written | 7 | 69/68/79 | 77/76/88 | 12% |
| top-customers | Python | 9 | 66/65/71 | 74/72/81 | 12% |
| top-customers | TypeScript, typed | 9 | 104/101/115 | 114/111/124 | 10% |
| top-customers | Rust | 12 | 122/120/138 | 136/134/151 | 11% |
| parse-config | TRAMA, as written | 17 | 142/142/157 | 161/161/178 | 13% |
| parse-config | Python | 23 | 134/134/147 | 168/163/184 | 25% |
| parse-config | TypeScript, typed | 18 | 198/196/212 | 232/230/243 | 17% |
| parse-config | Rust | 22 | 175/174/198 | 205/204/223 | 17% |
| fizzbuzz | TRAMA, as written | 7 | 85/85/91 | 93/93/96 | 9% |
| fizzbuzz | Python | 13 | 77/77/79 | 95/93/97 | 23% |
| fizzbuzz | TypeScript, typed | 10 | 91/91/98 | 107/107/111 | 18% |
| fizzbuzz | Rust | 17 | 94/94/107 | 124/124/129 | 32% |

### formatting: canonical examples with and without indentation

| Variant | Characters | o200k_base | cl100k_base | claude-legacy |
|---|---:|---:|---:|---:|
| spec/examples, comments removed | 2506 | 780 | 776 | 907 |
| the same, leading indentation removed | 2392 | 750 | 744 | 907 |
| the same, blank lines removed too | 2372 | 749 | 743 | 887 |

### lexemes: a symbol and the word NERD uses for it, each after one space

| Symbol | o200k_base | cl100k_base | claude-legacy | Word | o200k_base | cl100k_base | claude-legacy |
|---|---:|---:|---:|---|---:|---:|---:|
| `+` | 1 | 1 | 1 | `plus` | 1 | 1 | 1 |
| `-` | 1 | 1 | 1 | `minus` | 1 | 1 | 1 |
| `*` | 1 | 1 | 1 | `times` | 1 | 1 | 1 |
| `/` | 1 | 1 | 1 | `over` | 1 | 1 | 1 |
| `%` | 1 | 1 | 1 | `mod` | 1 | 1 | 1 |
| `==` | 1 | 1 | 1 | `eq` | 1 | 1 | 1 |
| `===` | 1 | 1 | 1 | `eq` | 1 | 1 | 1 |
| `!=` | 1 | 1 | 1 | `neq` | 1 | 2 | 2 |
| `<` | 1 | 1 | 1 | `lt` | 1 | 1 | 1 |
| `>` | 1 | 1 | 1 | `gt` | 1 | 1 | 1 |
| `<=` | 1 | 1 | 1 | `lte` | 2 | 2 | 2 |
| `>=` | 1 | 1 | 1 | `gte` | 2 | 2 | 2 |
| `&&` | 1 | 1 | 1 | `and` | 1 | 1 | 1 |
| `\|\|` | 1 | 1 | 1 | `or` | 1 | 1 | 1 |
| `!` | 1 | 1 | 1 | `not` | 1 | 1 | 1 |
| `0` | 2 | 2 | 1 | `zero` | 1 | 1 | 1 |
| `1` | 2 | 2 | 1 | `one` | 1 | 1 | 1 |
| `3` | 2 | 2 | 1 | `three` | 1 | 1 | 1 |
| `10` | 2 | 2 | 1 | `ten` | 1 | 1 | 1 |
| `15` | 2 | 2 | 1 | `fifteen` | 1 | 1 | 1 |
| `return` | 1 | 1 | 1 | `ret` | 1 | 1 | 1 |
| `function` | 1 | 1 | 1 | `fn` | 1 | 1 | 1 |
| `=>` | 1 | 1 | 1 |  |  |  |  |
| `->` | 1 | 1 | 1 |  |  |  |  |
| `\|>` | 1 | 1 | 2 |  |  |  |  |
| `{` | 1 | 1 | 1 |  |  |  |  |
| `}` | 1 | 1 | 1 |  |  |  |  |
| `(` | 1 | 1 | 1 |  |  |  |  |
| `)` | 1 | 1 | 1 |  |  |  |  |
| `()` | 1 | 1 | 1 |  |  |  |  |
| `{}` | 1 | 1 | 1 |  |  |  |  |
| `);` | 1 | 1 | 1 |  |  |  |  |
| `})` | 1 | 1 | 1 |  |  |  |  |
| `});` | 1 | 1 | 1 |  |  |  |  |
| `:` | 1 | 1 | 1 |  |  |  |  |
| `;` | 1 | 1 | 1 |  |  |  |  |
| `,` | 1 | 1 | 1 |  |  |  |  |
| `!==` | 1 | 1 | 1 |  |  |  |  |
| `?` | 1 | 1 | 1 |  |  |  |  |
| `??` | 1 | 1 | 1 |  |  |  |  |

### TRAMA vocabulary: tokens per lexeme (o200k_base / cl100k_base / claude-legacy)

| Group | Lexemes |
|---|---|
| keywords | `fn` 1/1/1, `law` 1/1/1, `plan` 1/1/1, `tool` 1/1/1, `let` 1/1/1, `var` 1/1/1, `if` 1/1/1, `else` 1/1/1, `match` 1/1/1, `for` 1/1/1, `in` 1/1/1, `while` 1/1/1, `break` 1/1/1, `continue` 1/1/1, `return` 1/1/1, `fail` 1/1/1, `try` 1/1/1, `catch` 1/1/1, `with` 1/1/1, `implies` 1/1/1, `distinct` 1/1/1, `true` 1/1/1, `false` 1/1/1 |
| built-in types | `Bool` 1/1/1, `Int` 1/1/1, `Nat` 1/1/1, `Float` 1/1/1, `Str` 1/1/1, `Duration` 1/1/1, `Time` 1/1/1, `Map` 1/1/1, `Set` 1/1/1, `Option` 1/1/1, `Json` 1/1/1, `Some` 1/1/1, `None` 1/1/1 |
| sized types | `I8` 2/2/2, `I16` 2/2/2, `I32` 2/2/2, `I64` 2/2/2, `U8` 2/2/2, `U16` 2/2/2, `U32` 2/2/2, `U64` 2/2/2, `F32` 2/2/2, `F64` 2/2/2 |
| library names, one word | `filter` 1/1/1, `map` 1/1/1, `take` 1/1/1, `len` 1/1/1, `enumerate` 1/1/1, `sum` 1/1/1, `sort` 1/1/1, `range` 1/1/1, `trim` 1/1/1, `lines` 1/1/1, `get` 1/1/1, `has` 1/1/1 |
| library names, two words | `group_by` 2/2/3, `sum_by` 2/2/3, `sort_by` 2/2/3, `sort_desc` 2/2/3, `to_str` 2/2/3, `starts_with` 2/2/3, `split_once` 2/2/3, `parse_nat` 2/2/3, `top_k` 2/2/3, `uniq_by` 2/2/3 |
| plan directives | `columns` 1/1/1, `rows` 1/1/1, `presized` 2/2/2, `arena` 1/1/1, `inline` 1/1/1, `noinline` 2/2/2, `specialize` 1/1/2, `simd` 2/1/2, `par` 1/1/1, `per_chunk` 2/2/3, `approx` 1/1/1, `inplace` 1/1/1 |
| punctuation | `=>` 1/1/1, `->` 1/1/1, `\|>` 1/1/2, `! {` 2/2/2, `[:]` 2/2/2, `?` 1/1/1, `@7c1e` 5/5/5 |

### alternatives: the same construct in different notations (o200k_base / cl100k_base / claude-legacy)

| Construct | Notation | Tokens |
|---|---|---|
| a small function | `fn add(a: Float, b: Float) -> Float = a + b` | 16/16/17 |
| a small function | `fn add(a, b: Float) -> Float = a + b` | 14/14/15 |
| a small function | `fn add a b⏎ret a plus b` | 9/9/9 |
| a small function | `def add(a, b):⏎    return a + b` | 11/11/12 |
| a small function | `function add(a: number, b: number): number {⏎  return a + b;⏎}` | 19/19/21 |
| a conditional value | `if c { a } else { b }` | 9/9/9 |
| a conditional value | `if c then a else b` | 6/6/6 |
| a conditional value | `c ? a : b` | 5/5/5 |
| a conditional value | `a if c else b` | 5/5/5 |
| a test on a number | `i % 15 == 0` | 7/7/5 |
| a test on a number | `i mod 15 eq zero` | 6/6/5 |
| a test on a number | `x = 0` | 4/4/3 |
| a test on a number | `x=0` | 3/3/3 |
| a filter over records | `\|> filter(.status == Paid)` | 8/8/9 |
| a filter over records | `\|> filter(o => o.status == Paid)` | 10/10/13 |
| a filter over records | `.filter(o => o.status === "paid")` | 9/9/12 |
| a filter over records | `[o for o in orders if o.status == Status.PAID]` | 14/14/16 |
| an effect row | `! {fail ConfigError}` | 6/6/6 |
| an effect row | `! {github.read, slack.write, clock, fail ToolError}` | 14/14/16 |
| an effect row | `! {github.read@7c1e, slack.write@e09a, clock, fail ToolError}` | 23/23/25 |
| two typed parameters | `orders: [Order], n: Nat` | 8/8/8 |
| two typed parameters | `orders: Order[], n: number` | 7/7/7 |
| two typed parameters | `orders: &[Order], n: usize` | 8/8/10 |

### proposals: forms the second round would add (o200k_base / cl100k_base / claude-legacy)

| What | Text | Tokens |
|---|---|---|
| an example law, value written by the author | `law shop.top_example() = top(shop.sample(), 2) == [(CustomerId("ana"), 120.0), (CustomerId("luz"), 80.5)]` | 37/36/38 |
| an example law, value left to the tool | `law shop.top_example() = top(shop.sample(), 2) == ?` | 15/16/18 |
| one read per element, TRAMA | `let cs = issues \|> map(i => github.comments(repo, i.number))` | 15/15/20 |
| one read per element, TypeScript | `const cs = await Promise.all(issues.map((i) => github.comments({ repo, number: i.number })));` | 24/24/28 |
| one read per element, Python | `cs = await asyncio.gather(*(github.comments(repo, i.number) for i in issues))` | 19/19/22 |
| a rewrite of every call | `{"op":"rewrite","from":"shop.top(?o, ?n)","to":"shop.top(?o, ?n, Desc)"}` | 29/28/31 |
| a rename | `{"op":"rename","name":"shop.top","to":"shop.top_customers"}` | 17/17/19 |
| a replace inside a definition | `{"op":"replace","name":"shop.top","old":"take(n)","new":"take(n + 1)"}` | 25/24/27 |
| the flows of a script | `flows⏎  slack.post.channel  constant⏎  slack.post.text     github.read` | 16/16/19 |
| a behaviour line, same | `behaviour same on 200 inputs` | 7/7/5 |
| a behaviour line, different | `behaviour differs: top([], 1) was [] now fail Empty` | 14/14/12 |
| a cost line | `cost was n, now n * m: `has(paid, i.id)` scans a list inside `filter`    fix fx52b1: build a Set first` | 35/35/36 |
| kept bindings | `kept issues : [Issue] (20), stale : [Issue] (3)` | 18/17/17 |
| a strength line | `strength 7 of 9; not noticed: `>` to `>=` at 3:14, `take(n)` removed at 5:3` | 32/32/29 |
