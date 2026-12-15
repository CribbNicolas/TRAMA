# Round 7 data

What [round 7](../../round-7.md) ran, as printed by its scripts in [tools](../../tools/).

| File | What it is |
|---|---|
| `lexemes.tsv` | 73 operator and punctuation lexemes and the languages that have each: Python 3.13.18 (`token.EXACT_TOKEN_TYPES`), Rust (the reference's punctuation table, https://doc.rust-lang.org/reference/tokens.html, fetched 2026-12-15), TypeScript 6.0.2 (its compiler's punctuation, for JavaScript), Go 1.27.5 (`go/token`), Java 21 (javac's `TokenKind`). From `r7_lexemes.sh` |
| `screen.tsv` | 609 mutants: family, item, languages, position or meaning, result (`rejected`, `same`, `other`, `other_dropped`) and the reading or the parser's message. From `r7_screen.py` |
| `precedence.tsv` | 195 expressions of two operators, grouped by TRAMA, Python's `ast` and the TypeScript parser. From `r7_prec.py` |
| `hazards/` | One file per hazard and language (`.py`, `.rs`, `.js`, `.cjs`, `.mjs`, `.go`, `.java`, `.c`), and the TRAMA side as `.tprobe` files, which are read by the parser and are not samples of valid TRAMA |
| `hazards.txt` | What each hazard file does with its own toolchain (rustc 1.97.0, go 1.27.5, gcc 13.3.0, javac 21.0.13, node 22.23.5, python 3.13.18). From `r7_hazards.sh` |
