# Token cost of one construct in the spelling of several languages

MEASURED by `tools/measure_spellings.mjs` with three tokenizers, none of which is that of a current model. Each construct is written the way its language usually writes it; the rows of a construct are ordered by the first tokenizer. The table is a first look for the method of TRAMA-00 ("the spelling of each construct is chosen by measurement"): it says what a spelling costs to read and write, and nothing about how reliably a model writes it or what it leads a model to expect.

| Construct | Spelling | characters | o200k_base | cl100k_base | claude (legacy) |
|---|---|---|---|---|---|
| A function with typed parameters | Kotlin | 37 | 15 | 15 | 16 |
| A function with typed parameters | Haskell | 42 | 15 | 15 | 15 |
| A function with typed parameters | Go | 44 | 15 | 15 | 16 |
| A function with typed parameters | Swift | 42 | 17 | 17 | 18 |
| A function with typed parameters | TypeScript | 60 | 17 | 17 | 18 |
| A function with typed parameters | TRAMA today | 40 | 17 | 17 | 18 |
| A function with typed parameters | Python | 49 | 18 | 18 | 19 |
| A function with typed parameters | Rust | 40 | 20 | 20 | 21 |
| Keep the positive numbers and double them | Python | 28 | 14 | 14 | 13 |
| Keep the positive numbers and double them | Haskell | 24 | 14 | 14 | 13 |
| Keep the positive numbers and double them | Kotlin | 35 | 15 | 15 | 14 |
| Keep the positive numbers and double them | Swift | 35 | 17 | 17 | 16 |
| Keep the positive numbers and double them | JavaScript | 37 | 17 | 17 | 18 |
| Keep the positive numbers and double them | TRAMA today | 43 | 19 | 19 | 21 |
| Keep the positive numbers and double them | Elixir | 51 | 21 | 21 | 23 |
| Keep the positive numbers and double them | Rust | 64 | 27 | 27 | 30 |
| A type with two cases and a function over it | Haskell | 102 | 35 | 35 | 34 |
| A type with two cases and a function over it | OCaml | 123 | 39 | 39 | 38 |
| A type with two cases and a function over it | TRAMA today | 148 | 53 | 53 | 57 |
| A type with two cases and a function over it | Rust | 169 | 61 | 61 | 67 |
| A type with two cases and a function over it | Swift | 201 | 62 | 62 | 65 |
| A type with two cases and a function over it | Python | 218 | 68 | 70 | 68 |
| A type with two cases and a function over it | TypeScript | 220 | 75 | 75 | 80 |
| Call something that can fail and pass the failure on | Python (exception, unmarked) | 12 | 5 | 5 | 6 |
| Call something that can fail and pass the failure on | TRAMA today (no mark) | 16 | 6 | 6 | 7 |
| Call something that can fail and pass the failure on | Rust | 18 | 7 | 7 | 8 |
| Call something that can fail and pass the failure on | Swift | 20 | 7 | 7 | 8 |
| Call something that can fail and pass the failure on | Zig | 23 | 7 | 7 | 8 |
| Call something that can fail and pass the failure on | Go | 51 | 19 | 19 | 22 |
| A record with two fields | TRAMA today | 26 | 10 | 10 | 11 |
| A record with two fields | Go | 35 | 11 | 11 | 14 |
| A record with two fields | TypeScript | 37 | 12 | 12 | 12 |
| A record with two fields | Kotlin | 40 | 13 | 13 | 14 |
| A record with two fields | Haskell | 41 | 13 | 13 | 13 |
| A record with two fields | Rust | 31 | 13 | 13 | 13 |
| A record with two fields | Python | 45 | 15 | 16 | 14 |
| Bindings in a small function: words, single letters, or nothing | bare name, `var` to reassign | 112 | 48 | 48 | 43 |
| Bindings in a small function: words, single letters, or nothing | `let` and `var` | 120 | 50 | 50 | 45 |
| Bindings in a small function: words, single letters, or nothing | `L` and `V` | 114 | 50 | 50 | 45 |
| The same small function with braces, indentation and `end` | Indentation | 76 | 37 | 37 | 32 |
| The same small function with braces, indentation and `end` | `end` | 83 | 42 | 42 | 34 |
| The same small function with braces, indentation and `end` | Braces | 93 | 44 | 44 | 39 |

What it shows:

- **Characters are not tokens.** The Rust function is 40 characters and 20 tokens; the TypeScript one is 60 characters and 17.
- **The spread is large where structure is involved.** A type with two cases and a function over it costs 35 tokens with equations over patterns, 53 in TRAMA today, 61 to 75 in the languages models write most.
- **No single language is cheapest throughout.** Kotlin, Haskell and Go lead on the function, Python and Haskell on the comprehension, Haskell and OCaml on cases, TRAMA and Go on the record. (The first version of this table wrote TRAMA's record as `type Point = (x: Int, y: Int)`, which the grammar refuses, and counted 12 tokens for it; the record is `type Point(x: Int, y: Int)`.)
- **Layout matters as much as keywords.** The same function is 37 tokens with indentation and 44 with braces.
- **A shorter keyword is not a cheaper one.** `let` and `var` are one token each, so replacing them by single letters saves nothing and gives up a spelling every model knows.
