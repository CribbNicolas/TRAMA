# Research D — NERD, and what syntax costs in tokens when it is measured

Date: 2026-12-14. Target: TRAMA, a general-purpose, performance-oriented language whose primary author is an AI agent.

Claims are tagged **VERIFIED** (primary source read this session: the page fetched or the repository cloned, reference given), **MEASURED** (counted by `tools/measure_tokens.mjs`; samples in `docs/research/data/tokens/`, full output in [`data/tokens/RESULTS.md`](../data/tokens/RESULTS.md)) or **INFERRED** (reasoning / prior knowledge).

Three tokenizers were used: `o200k_base` and `cl100k_base` (OpenAI), and Anthropic's published tokenizer for earlier models, called `claude-legacy` here. Anthropic documents the last one as inaccurate for Claude 3 and later, so **no number in this annex is a count for a current Claude model**. Where one figure is given it is `o200k_base`; where the tokenizers disagree in a way that matters, all three are given as `o200k / cl100k / claude-legacy`.

## 1. What NERD is

- NERD (No Effort Required, Done) is an experimental language meant to be written by LLMs and not by people. It was founded by Guru Sattanathan and is licensed under Apache 2.0 (VERIFIED: repository README at commit `edeafd5`, 2026-01-24).
- Its position: machines write the source, people observe it and do not edit it, and a request for a change is made in natural language (VERIFIED: README; `docs/blog/thought-process.md`).
- The authors present it as an early experiment that is not ready for real use and whose thesis may be wrong (VERIFIED: README; https://www.nerd-lang.org/about.html).
- The syntax has no parentheses, braces or commas. Operators are English words (`plus`, `minus`, `times`, `over`, `eq`, `lt`), small numbers are words (`zero` to `ten`), parameters can be referred to by position (`first`, `second`), a call is `call f a b`, and blocks end in `done` (VERIFIED: `docs/site/llms.txt`).
- Types exist as `num`, `int`, `str`, `bool`, `void` and a result form `type result ok num or err str`; function parameters carry no annotations in the examples (VERIFIED: `llms.txt`, `examples/`).
- A bootstrap compiler in C produces LLVM IR, which clang compiles to a native binary (VERIFIED: README; `bootstrap/src/`).
- The project now puts agents first: calls to a model (`llm claude "…"`), HTTP requests, JSON access and an MCP client (`mcp tools`, `mcp use "url" "tool" "args"`) are statements of the language. The reasoning given is that tools absorb integration work and what is left for an agent is thin orchestration. The MCP client implements protocol version 2025-03-26 (VERIFIED: README; `docs/site/llms.txt`; `docs/site/docs/roadmap.html`).
- Not present at that commit: the reference lists no collection types (arrays, lists, maps) and no way to import code; string operations are on the roadmap as the next phase, and the generator of the human-readable view is listed as exploration (VERIFIED: `docs/site/llms.txt`; `docs/site/docs/roadmap.html`).
- The post that introduces NERD names TOON (§6) as the precedent for its argument: if data sent to a model is worth compressing, so is the code a model writes (VERIFIED: `docs/blog/thought-process.md`).
- The last commit in the repository is dated 2026-01-24 (VERIFIED: `git log`, shallow clone on 2026-12-14).

## 2. Its thesis about tokens

- The claim: symbols such as `{`, `}`, `=>` and `===` "often fragment into multiple tokens", common English words are single tokens, and so a language made of words costs fewer tokens than one made of symbols (VERIFIED: `thought-process.md`).
- The headline is a saving of 50 to 70 percent. The published table gives, for four arithmetic functions, NERD 32, Python 47, JavaScript 70 and TypeScript 96; for FizzBuzz, NERD 49, Python 73, JavaScript 99 and TypeScript 126; and for a calculator, NERD 55 against TypeScript 135 (VERIFIED: README; `llms.txt`; `thought-process.md`).
- The post shows the NERD and TypeScript code for the arithmetic functions and the calculator. It names no tokenizer and no counting method, and shows no Python or JavaScript (VERIFIED: `thought-process.md`).

## 3. Reproducing the published numbers

The NERD and TypeScript samples below are the files published by NERD, unmodified (`data/tokens/third_party/nerd/`, with NERD's licence). The other languages are our own versions in each language's standard formatting.

| Sample | Published | Measured, `o200k / cl100k / claude-legacy` |
|---|---:|---:|
| Four arithmetic functions, NERD | 32 | 39 / 39 / 42 |
| The same, the TypeScript shown in the post | 96 | 52 / 52 / 59 |
| Calculator, NERD | 55 | 62 / 62 / 63 |
| Calculator, the TypeScript shown in the post | 135 | 124 / 124 / 137 |
| FizzBuzz, NERD | 49 | 60 / 60 / 64 |

- The published NERD figures for the first two samples are exactly the number of words in each file, 32 and 55, which is also what all three tokenizers return when line breaks are not counted (MEASURED). Line breaks end statements in NERD, so they are part of the program.
- The published 96 for the TypeScript of the first sample could not be reproduced with any of the three tokenizers on the code shown, which has no type annotations (MEASURED: 52 / 52 / 59).
- Counted the same way on both sides, NERD takes 25% fewer tokens than the TypeScript shown for the arithmetic functions and 50% fewer for the calculator, where the TypeScript wraps arguments and results in objects (MEASURED).
- Against Python the difference is smaller: 17% fewer for the arithmetic functions (39 against 47), 22% for FizzBuzz (60 against 77), 16% for a factorial loop (32 against 38) and 7% for the calculator (62 against 67) (MEASURED; the Python is ours).

## 4. Where the difference comes from

Single lexemes, each counted after one space, as they appear inside code (MEASURED):

| What | Tokens, `o200k / cl100k / claude-legacy` |
|---|---|
| `+` `-` `*` `/` `%` `==` `===` `!=` `<` `>` `<=` `>=` `&&` `\|\|` `!` `=>` `->` | 1 / 1 / 1 each |
| `plus` `minus` `times` `over` `mod` `eq` `lt` `gt` `and` `or` `not` | 1 / 1 / 1 each |
| `neq` | 1 / 2 / 2 |
| `lte`, `gte` | 2 / 2 / 2 |
| `\|>` | 1 / 1 / 2 |
| `0`, `1`, `3`, `10`, `15` | 2 / 2 / 1 each |
| `zero`, `one`, `three`, `ten` | 1 / 1 / 1 each |
| `{` `}` `(` `)` `()` `{}` `);` `})` `});` | 1 / 1 / 1 each |

- **Operators written as symbols are single tokens** in all three tokenizers, including `===` and `=>`. The words that replace them cost the same, and three of them cost more (MEASURED). The thesis of §2 does not hold for these tokenizers.
- **A small number after a space is two tokens in both OpenAI encodings** and one in the legacy Claude tokenizer; the number word is one everywhere (MEASURED). This is the one place where NERD's words save a token, and it depends on the tokenizer.
- **The saving is punctuation and type annotations.** `fn add a b⏎ret a plus b` is 9 tokens, `def add(a, b):⏎    return a + b` is 11 and `fn add(a: Float, b: Float) -> Float = a + b` is 16: two tokens of delimiters separate NERD from Python, and the three annotations account for six of TRAMA's seven extra tokens (MEASURED).
- What NERD removes to get there is what lets a compiler answer before running: parameter types, and delimiters that make the extent of a call independent of the arity of what is called (INFERRED).

## 5. Programs of realistic size

NERD at this commit has no collections or string functions, so it cannot express these two; the comparison is between TRAMA and three mainstream languages (MEASURED; all versions are ours, in `data/tokens/samples/`). "As written" is the text an agent sends in the syntax the creator decided: return types written, `let` before each new name, no `try`. "Canonical" adds the effect row.

| Task | TRAMA as written | TRAMA canonical | Python | TypeScript | Rust |
|---|---:|---:|---:|---:|---:|
| Top customers: filter, group, sum, sort, take | 69 | 69 | 66 | 104 | 122 |
| Parse `key=value` text with two failure cases | 142 | 148 | 134 | 198 | 175 |
| Four arithmetic functions | 67 | 67 | 47 | 76 | 88 |
| FizzBuzz | 85 | 94 | 77 | 91 | 94 |
| Factorial loop | 46 | 46 | 38 | 47 | 50 |

- On the two larger tasks TRAMA as written takes 5% and 6% more tokens than untyped Python (69 against 66, 142 against 134), 28% to 34% fewer than typed TypeScript and 19% to 43% fewer than Rust, while carrying parameter types, return types and failure types (MEASURED).
- Over all six samples TRAMA as written totals 479 tokens against 429 for Python (11.7% more, first tokenizer). The Python samples carry no type annotations; with them Python grows (MEASURED for the totals; a reviewer's count for typed Python, not reproduced here).
- **On the starting syntax**, in which the return type was left out and derived, the same six samples totalled 450 (4.9% more than Python), and the two larger tasks were level with Python (62 and 134), with the direction changing with the tokenizer on one of them. The creator's decision to require the return type costs those 29 tokens over six samples, and was taken knowing that it costs a few tokens per function (TRAMA-01 §12, item 23).
- **A larger count by a reviewer, not produced by the scripts of this repository**: sixteen tasks written as first attempts in three languages total 2,613 tokens in TRAMA, 2,075 in Python with type hints and 3,249 in Rust (same tokenizer; files in `docs/review/_records/round-4/work/J2`). That is 1.26 times Python and 0.80 times Rust. Nine of the tasks needed library functions the provisional prelude lacks, and the reviewer estimates 2,107 with those and three changes of syntax. "Level with Python" above holds for the six samples only.
- On functions of one line TRAMA costs more than Python, because the parameter annotations are a larger share of the text (MEASURED).
- The canonical text, which adds only the effect row, costs 0% to 11% more than the text as written on these samples, and nothing on a pure function (MEASURED). That is what an agent saves by leaving the row out, and what a reader pays for text that needs no tool.
- One call to an MCP tool with one argument: 10 tokens as a typed TRAMA call, 15 as TypeScript in a Code Mode, 19 as a JSON tool call, and 27 in NERD, where the server's address and the arguments as an escaped JSON string are part of every call (MEASURED).

**Inside a tool call.** A model does not send code to a tool as plain text. It sends a JSON string, in which every line break and every quote is escaped (MEASURED; `o200k_base`):

| Task | TRAMA as written | Python | TypeScript | Rust |
|---|---|---|---|---|
| Top customers, plain → JSON string | 69 → 77 | 66 → 74 | 104 → 114 | 122 → 136 |
| Parse `key=value`, plain → JSON string | 142 → 161 | 134 → 168 | 198 → 232 | 175 → 205 |
| FizzBuzz, plain → JSON string | 85 → 93 | 77 → 95 | 91 → 107 | 94 → 124 |

- Escaping adds 9% to 13% to TRAMA, 12% to 25% to Python, 10% to 18% to typed TypeScript and 11% to 32% to Rust (MEASURED). The samples with more lines pay more.
- On the parsing task TRAMA becomes 161 tokens against 168 for Python, and on the three tasks together TRAMA takes 2% fewer tokens than Python once both are tool arguments (MEASURED: 331 against 337). On the starting syntax it was 7% fewer (314 against 337).
- How a provider generates and bills the arguments of a tool call is its own matter; this counts the JSON text (INFERRED).

## 6. What goes back to the model

The same eight records, as a tool might return them (MEASURED):

| Format | Tokens |
|---|---:|
| JSON, indented | 448 |
| TRAMA values, one constructor per row | 328 |
| JSON, compact | 272 |
| A table: the type and field names once, then rows | 224 |
| TOON, tabular form | 202 |

- TOON is a compact encoding of the JSON data model for prompts, by Johann Schopplich, under the MIT licence, at specification version 4.4. For uniform arrays it writes a header with the length and the field names and then one row per element (VERIFIED: https://github.com/toon-format/toon, stored copy of 2026-10-27).
- Its own benchmarks, counted with `o200k_base`, report 32.7% fewer tokens than indented JSON and 1.6% more than compact JSON on data of mixed structure; on flat data, 35.2% fewer than compact JSON and 5.9% more than CSV (VERIFIED: same page).
- On retrieval accuracy over 244 questions and four models the formats are close: 72.2% for TOON against 69.0% to 71.4% for compact JSON, YAML, XML and indented JSON, each with an interval of about ±2.8 points. The page says that a difference inside overlapping intervals is not statistically meaningful, and lists when not to use the format: for deeply nested or irregular data compact JSON often wins, and for purely tabular data CSV is smaller (VERIFIED: same page).
- Writing each record as a constructor with named fields is worse than compact JSON. A table is 18% better than compact JSON and half of indented JSON (MEASURED).
- TOON's table is 10% smaller than ours on this sample because it leaves strings unquoted unless a quote is needed, and ours writes every cell as a TRAMA literal (MEASURED: 202 against 224). Whether to adopt TOON's header and quoting rule for tables is an open item in TRAMA-03 §7.

Three answers of `trama_put`, as the compact text of TRAMA-03 and as the same content in the JSON shape of `spec/mcp/results.schema.json` (MEASURED):

| Answer | Text | JSON, compact | JSON, indented |
|---|---:|---:|---:|
| A saved change | 43 | 65 | 113 |
| A type error with a fix | 69 | 116 | 171 |
| A failed law with its counterexample | 80 | 114 | 175 |

The text takes 30% to 41% fewer tokens than compact JSON and 54% to 62% fewer than indented JSON.

## 7. What formatting costs in TRAMA

The four canonical examples in `spec/examples`, with comments removed: 780 tokens. With all leading indentation removed: 750, which is 4% fewer. With blank lines removed as well: 749 (MEASURED; with the legacy Claude tokenizer indentation costs nothing and blank lines 2%).

The reason is in the tokenizers: in both OpenAI encodings a run of leading spaces is one token whatever its length, so indentation costs one token per indented line and nothing more for depth; the legacy Claude tokenizer charges nothing for it (MEASURED: `a⏎b` is 3 tokens and `a⏎    b` is 4 in both OpenAI encodings, 3 and 3 in the legacy Claude tokenizer).

Annex A §3.2 reports formatting at about a quarter of input tokens for brace languages. That figure includes line breaks and the spaces inside a line. In TRAMA a line break ends a statement, so it cannot be removed, and the spaces inside a line were not measured here.

## 8. TRAMA's own vocabulary

| What | Tokens, `o200k / cl100k / claude-legacy` | Note |
|---|---|---|
| Every keyword, including `let`, `law`, `plan`, `fail`, `try`, `implies`, `distinct` | 1 / 1 / 1 | |
| `Bool` `Int` `Nat` `Float` `Str` `Map` `Set` `Option` `Json` `Duration` `Time` | 1 / 1 / 1 | |
| `I8` … `U64`, `F32`, `F64` | 2 / 2 / 2 | The same as Rust's `f64` and `i64` |
| `filter` `map` `take` `len` `sum` `sort` `enumerate` | 1 / 1 / 1 | |
| `group_by` `sum_by` `sort_desc` `to_str` `starts_with` `split_once` | 2 / 2 / 3 | An underscore splits the name |
| A pin such as `@7c1e` | 5 / 5 / 5 | Hexadecimal text tokenises badly |
| `! {github.read, slack.write, clock, fail ToolError}` | 14 / 14 / 16 | |
| The same row with a pin on each tool scope | 23 / 23 / 25 | |
| `if c { a } else { b }` | 9 / 9 / 9 | |
| `if c then a else b` | 6 / 6 / 6 | |
| `c ? a : b`, and Python's `a if c else b` | 5 / 5 / 5 | |
| `fn add(a: Float, b: Float) -> Float = a + b` | 16 / 16 / 17 | |
| `fn add(a, b: Float) -> Float = a + b` | 14 / 14 / 15 | |
| `\|> filter(.status == Paid)` | 8 / 8 / 9 | |
| `\|> filter(o => o.status == Paid)` | 10 / 10 / 13 | |

All MEASURED.

## 9. What NERD gets right, and what it leaves open

- **Agents as the first use.** A language that starts from calling a model, calling a tool and branching is aimed at the code agents write most (INFERRED). TRAMA takes the same use as its first stage, with one difference of design: in NERD a model call and a tool call are statements with strings for the address and the arguments; in TRAMA they are typed functions with an effect, so the type of a script says what it will touch before it runs.
- **People observe; they do not have to author.** TRAMA agrees on who writes. It differs on what people read: NERD proposes a generated view and a source nobody edits; TRAMA keeps a canonical text that a person can review in Git, because a review of a view is only as good as the generator of the view (INFERRED; annex A §1.1 for what happened when Zero made a non-text form canonical).
- **Token cost matters and should be designed for.** Agreed, with the unit changed: annex A §3.3 finds the cost of an unfamiliar language in the process, and §3 to §6 above find that, counted the same way on both sides, NERD's notation is worth 7% to 22% against Python and 25% to 50% against the TypeScript it publishes, while the format of what a tool returns is worth 18% to 41% against compact JSON and more than half against indented JSON.
- **Open in NERD at this commit**: there is no measurement of whole tasks, no account of how a model that has never seen NERD does on it, and nothing that checks a program before it runs (INFERRED from the pages read; the authors call the project an experiment).

## 10. Limits of these measurements

- Three tokenizers, none of them the one a current Claude model uses. The direction of each result is the same in all three; the sizes are not.
- The samples are small, and the versions in Python, JavaScript, TypeScript, Rust and TRAMA are ours. Another author would format or factor them differently; the files are in the repository so that anyone can change them and run the script again.
- These are counts of text. They say nothing about whether a model writes the text correctly, how many attempts it needs, or how much it reasons first, which is where annex A §3.3 finds most of the cost.
- NERD was read at one commit. Anything published after 2026-01-24 outside that repository was not seen.

## 11. Takeaways for TRAMA (INFERRED)

1. **Do not replace symbols with words.** Operators are one token either way, and three of NERD's words are worse. Keep the symbols models already know (ADR-0002 stands).
2. **Count line breaks, and say how you count.** Every number TRAMA publishes names its tokenizer and method and can be regenerated; `tools/measure_tokens.mjs` is that method.
3. **The notation is not where the tokens are, against Python.** TRAMA as written is 12% above untyped Python over six samples (5% on the starting syntax, which left return types out) and a fifth to two fifths below Rust on the two larger ones. The measured gains are in what tools return: text instead of JSON (30% to 41%), and a table instead of JSON for records (18%). Both are now in TRAMA-03.
4. **Take pins out of effect rows.** A pin costs five tokens each time it is read, and the structural hash already ties a definition to the exact tool it uses. The row names scopes; the pin stays on the `tool` definition and in the approval request. Done in TRAMA-01, TRAMA-02 and TRAMA-03.
5. **Do not build a projection without indentation.** It would save 4%: one token per indented line.
6. **Measure every name in the prelude.** A name with an underscore costs two or three tokens and a single common word costs one. Listed as an open decision in TRAMA-01 §12.
7. **A conditional value costs three tokens more with braces** than with `then`. Listed as an open decision in TRAMA-01 §12.
8. **Parameter and return types are TRAMA's main cost on small functions, and they stay**: they are what makes inference local and lets a mistake be reported before anything runs.
9. **A model call belongs in the catalogue**, as a tool with its own effect scope, and not in the grammar.
10. **Do not tune the language to one tokenizer.** The cost of `|>`, of a digit after a space and of an underscore differs between the three measured. Prefer lexemes that are one token in all of them.
11. **Count code where it travels.** As a tool argument, code with fewer lines pays less for escaping, and TRAMA moves from 7% above Python to 2% below it on the three tasks measured that way (296 against 277 plain, 331 against 337 as arguments). The evaluation should count the argument, not the plain text.

## Not verified

- Which tokenizer and method NERD used for its published figures; the pages do not say.
- NERD's Python and JavaScript samples, which are not published; our versions may differ from theirs.
- Counts with the tokenizer of any current Claude model. Anthropic's counting endpoint was not available in the environment where this was measured.
- TOON's benchmark figures were read from its README and not re-run.
- Whether NERD has continued outside the repository after 2026-01-24.

## Sources (primary, read this session)

- Guru Sattanathan and the NERD authors (2026). *NERD: No Effort Required, Done*. Repository, commit `edeafd53c4282a322bfe882bab05e7890e4766fd` (2026-01-24): `README.md`, `docs/site/llms.txt`, `docs/blog/thought-process.md`, `docs/site/agent-first.html`, `docs/site/docs/roadmap.html`, `docs/site/docs/spec.html`, `examples/`, `bootstrap/`. https://github.com/Nerd-Lang/nerd-lang-core
- NERD website (author not stated on the pages; the repository names Guru Sattanathan). https://www.nerd-lang.org/ and https://www.nerd-lang.org/about.html
- Johann Schopplich and the TOON contributors (2025 to present). *TOON: Token-Oriented Object Notation*. README, copy of 2026-10-27. https://github.com/toon-format/toon
- Measurements: `tools/measure_tokens.mjs` with js-tiktoken 1.0.21 and @anthropic-ai/tokenizer 0.0.4, run on 2026-12-14; output in `docs/research/data/tokens/RESULTS.md`.
