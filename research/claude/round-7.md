# Round 7: which habits of other languages TRAMA reads today with another meaning

**Question.** ADR-0015 decision 3 says that every form known to parse with another meaning becomes an error with a fix, and that this does not wait for the census. The forms known today are the ones the probes found (`docs/research/data/census`), and the probes were written by hand to look for failures. Is the list complete, or are there forms nobody thought of? This round runs the whole operator and punctuation table of five languages, their literal and comment forms, and one statement per shared keyword through the reference parser, and reads every tree that comes back.

**Not a new idea.** This is the second direction of T-011's screen of meaning ("a text in the habit of one of those languages is accepted by the candidate and does something different in TRAMA"), run on today's grammar and nothing else. It is data for T-011 and for ADR-0015 decision 3, in the way round 6 was data for ADR-0012. T-011 itself (one sheet per construct, with candidates) is not done here.

**Short answer.** Nearly complete. Of 609 mutants, the reference parser rejects 464, reads 75 the way the donor means them, and reads 70 another way. Read one by one, the other readings come down to the hazards already known (`//`, `"${x}"`, a line that starts with `-` or `(`, `x.f(a)`, bare `{x}` in a string), forms that drop a value and so become error T2007 once a checker exists, and forms no donor writes. Three are new and silent: `x = --a` (a decrement in JavaScript, Java and C; `x = a` in TRAMA), `017` (15 in Go, Java and C; 17 in TRAMA), and escapes outside TRAMA-01's list, which the checker accepts and which the repository's own `spec/cases/cases.trama` already uses (`\r`). Each has a fix that changes the parse of no valid program in the repository.

## Method and limits

- **The donors' tables come from their own toolchains** where one exists: Python's `token.EXACT_TOKEN_TYPES` (3.13.18), Go's `go/token` operators (1.27.5), the TypeScript compiler's punctuation (6.0.2, which covers JavaScript), and javac's `TokenKind` (21.0.13). Rust has no table at run time, so its list is the reference's punctuation table (https://doc.rust-lang.org/reference/tokens.html, fetched 2026-12-15). The union is 73 lexemes (`data/round-7/lexemes.tsv`, made by `tools/r7_lexemes.sh`). C and Swift, the other two of T-011's seven, have no table here: C's hazards below were run with gcc, and Swift is not installed.
- **Seven positions per lexeme** in one host function (`a`, `b`, `x` are `Int`, after `var x = 0` and `x = 1`): `x = a L b`, `x = L a`, `x = a L`, `x L b`, `L b` at the start of a continuation line, `L` at the end of a line, and `L a` as a statement. 73 × 7 = 511 mutants.
- **Literals and comments**: 38 literal forms the five languages define (number prefixes and suffixes, character and string kinds, escapes) and 6 comment forms in two places each. **Shapes**: 48 statements, one or more for each keyword TRAMA shares with a donor (`if`, `for`, `while`, `match`, `with`, `try`, `in`, `return`, `type`, `var`) and the forms the probes started from, written the donor's way.
- **The tree.** The reference parser checks syntax and keeps little of the tree. `tools/r7_tree.py` subclasses it, without changing it, so that each statement comes back with its shape; on the 121 texts of the repository (samples, `trama-invalid` blocks and probes) it accepts and rejects exactly what the reference does. A mutant is "same" when its tree is the one the donor text means with TRAMA's own operator, "other" otherwise; an other reading that leaves a bare expression statement is marked as dropping a value (T2007, TRAMA-02 §3).
- **Readings were then checked by hand**, row by row, against what the donor text means. Every hazard called new below was run in the donor's own toolchain (`data/round-7/hazards/`, output in `hazards.txt`).
- **Precedence** is a separate pass (`tools/r7_prec.py`): every ordered pair of TRAMA's thirteen binary operators, and `-` and `!` before each, parsed by TRAMA, by Python's `ast` and by the TypeScript parser; 195 expressions.
- **What this cannot see.** Only the parser exists, so a reading is a tree, not a value; where a later stage (names, types) would refuse an other reading, I say so as INFERRED from TRAMA-02. The screen finds forms whose tree differs; a form with the same tree and a different value is semantics, which `spec/cases` covers (integer `/` and `%`, `round`, NaN). The shapes are mine; the lexeme tables are not.

## Results

| Family | Mutants | Rejected | Same reading | Other, drops a value (T2007) | Other, nothing dropped |
|---|---:|---:|---:|---:|---:|
| Operators × positions | 511 | 396 | 59 | 32 | 24 |
| Literals | 38 | 26 | 12 | 0 | 0 |
| Comments | 12 | 6 | 4 | 0 | 2 |
| Statement shapes | 48 | 36 | 0 | 4 | 8 |
| **All** | **609** | **464** | **75** | **36** | **34** |

The 24 operator rows with another reading and nothing dropped, read by hand:

| Lexeme, position | TRAMA reads | Donor meaning | Verdict |
|---|---|---|---|
| `//`, `//=` in four positions | a comment: `x = a // b` is `x = a` | floor division (Python) | known: TRAMA-01 §12 item 17, probe `c-01` |
| `--` before an operand | `x = --a` is `x = -(-a)`, so `x = a` | decrement `a`, then assign (JavaScript, Java, C) | **new, silent** |
| `--` between operands | `a - (-b)` | between operands on one line, an error in JS, Java, C and Go and `a + b` in Python; at the end of a line (`x = a--`, then a line that starts with an expression), a postfix decrement in JS, Java and C | **silent** at the end of a line: TRAMA joins the next line (corrected after review) |
| `.` in four positions | field access, a chain continued on the next line | the same | same meaning |
| `;` after a statement | ends it | the same | same meaning |
| `<-` in four positions | `a < -b` | a channel send or receive (Go), only as a statement or a prefix | the Go forms are rejected or drop a value |
| `=>` in three positions | a lambda | a lambda (JavaScript) | same meaning |
| `?.` before an operand | a hole, then a field | not a form any donor writes | not a habit |

The literals with the same tree but not the same value: `017` (below); `5d`, which is a `Duration` of five days in TRAMA and the double 5.0 in Java, and so a type error at its first use as a number (INFERRED, TRAMA-02 §3: no implicit conversions); `"{a}"`, which interpolates in TRAMA and is text with braces in all five (known: IDEAS.md, R2-J1 row, keep bare `{expr}` unless the census says otherwise); `"${a}"` (known: probe `a-16`); and three escapes (below). The two comment rows are SQL's `--`, outside the five: `x = a + b -- note` is `a + b - (-note)`, refused once `note` is not a name.

The 8 shapes with another reading and nothing dropped: `x = a // b` (known); `x = xs[-1]`, an index of -1, which is a panic in TRAMA (§4.3) and the last element in Python, so loud but late; `a.max(b)` and `xs.len()` (known: §12 item 21, decided in T-012); and four that mean what the donor means (`(a\n - b)` in parentheses, `-a.abs()`, Rust's `if` with `;`, `return a;`). The 4 that drop a value include `x = a` followed by a line `[b]`, which JavaScript reads as an index; probe `a-24` has the same case with `(`.

**Precedence.** Of 195 expressions, 36 are rejected ("comparisons do not chain") and 159 parse. All 159 group as the TypeScript parser groups them. Against Python they differ in the 11 cases `!a OP b`, because Python's `not` binds looser than comparison and arithmetic (`not a == b` is `not (a == b)`, `data/round-7/hazards/notprec.py` prints `False` for two `True`s). TRAMA rejects `not`, so the risk is a model that writes `!` while thinking Python; with `Bool` operands `!a == b` is well typed. It is the only case, and a census probe is enough.

## Findings

**1. The known list is nearly the whole list.** The lexeme tables found `//` and the line that starts with `-` again without being told, the literal list found `"${x}"`; the other two known forms (`(` at the start of a line, `x.f(a)`) are among the shapes because the probes put them there. Beyond those, the tables found three silent forms, not thirty. For ADR-0015 decision 3, that means the work of giving each known foreign form a code is bounded: the forms are the ones in the probes and these three, plus the 36 that drop a value, which T2007 already covers once a checker exists. (MEASURED on today's parser; INFERRED for what later stages refuse.)

**2. `x = --a` is a decrement in three of the seven languages and the identity in TRAMA.** Run with their toolchains: JavaScript, Java and C print `4 4` for `a = 5; x = --a`; Python prints `5 5`; Rust prints `5 5` and warns "use of a double negation"; Go rejects the line. TRAMA's tree is `x = -(-a)`. Nothing is dropped and the type fits, so no later stage would object. As a statement (`--x`) it drops a value and T2007 catches it; inside an expression it is silent. Rust's own compiler treating it as worth a warning is the precedent. (VERIFIED, `hazards.txt`.)

**3. `017` is 17 in TRAMA and Rust, 15 in Go, Java, C and JavaScript scripts, and an error in Python and JavaScript modules.** TRAMA-01 defines an integer as `[0-9][0-9_]*`, so a leading zero is allowed and decimal. The languages models write disagree three ways; `spec/cases` states the rule for that case: "where the languages models write disagree with each other, an error or a named function beats a silent choice". Python 3 made the same form an error for the same reason. (VERIFIED, `hazards.txt`; TRAMA-01 lexical table.)

**4. TRAMA-01 lists seven escapes and does not say what any other one is; the checker accepts all of them, and the repository already uses one that is not listed.** The list is `\" \\ \n \t \{ \} \u{XXXX}`. The checker reads any backslash and the next character as an escape, so `"a\x41"`, `"A"` and `"a\qb"` parse. The donors disagree on the unknown ones: `\q` is an error in Rust, Go and Java, is kept as backslash and `q` in Python (with a warning), and silently becomes `q` in JavaScript. `spec/cases/cases.trama` writes `\r` in four strings (lines with `"\t\r\n x"`, `"a\r\nb\r\n"`, `"a\rb"`, `"\r"`), and `\r` is not on the list. This is item 15's kind of disagreement between the grammar and the checker, with one more text to fix. (VERIFIED, `hazards.txt` and a scan of the 119 texts the checker reads.)

**5. Neither fix changes the parse of a valid program in the repository.** A scan of the same 119 texts finds no `--` written as two adjacent minus signs and no integer with a leading zero, which is ADR-0015 decision 4's condition for a change to the reader. (MEASURED.)

## Proposals

Each is a proposal for the document named; nothing outside this folder was changed.

| Proposal | Where | Status |
|---|---|---|
| Two adjacent `-` are one lexeme that is always an error, with two fixes: `a - 1` and an assignment for a decrement, `-(-a)` for a double negation. Its message names the prefix and the postfix decrement, and it gives a pointed message for `--x` and SQL's `--` comment | TRAMA-01 lexical table and §12 (as an item 14 form); a probe beside `c-01`; before T-002 | candidate |
| An integer literal that starts with `0` followed by a digit or by `_` is an error (`017` and `0_17` alike), with the decimal value as the fix and the octal value named in the message | TRAMA-01 lexical table; a probe | candidate |
| An escape not on the list is an error with a fix (`\x41` and `A` become `\u{41}`); decide whether `\r` joins the list or `spec/cases` writes `\u{D}` | TRAMA-01 lexical table, `spec/cases/cases.trama`; the checker under item 15 | candidate |
| Record for T-011: today's precedence groups every pair of binary operators as JavaScript does, and as Python does except after `!`. The risk is narrow (a model that writes `!` already writes in a C-family habit), so a probe for `!a == b` waits for the census | T-011's sheet for operators | data |
| ~~Keep the 36 forms that drop a value on T2007's list of fixes~~ (dropped after review: item 14 and ADR-0015 decision 3 already cover them; `screen.tsv` stays as the list the messages can start from) | | dropped |

## Reproducing

From `research/claude`; Python 3, Node with TypeScript, Go and a JDK are needed for the lexeme table, and Rust and gcc for the hazards:

```sh
sh tools/r7_lexemes.sh > data/round-7/lexemes.tsv       # 73 lexemes from five toolchains and the Rust reference
python3 tools/r7_screen.py > data/round-7/screen.tsv    # 609 mutants and their readings
python3 tools/r7_prec.py > data/round-7/precedence.tsv  # 195 expressions, TRAMA against Python and TypeScript
sh tools/r7_hazards.sh > data/round-7/hazards.txt        # the hazards, run in the donors and in TRAMA's parser
```

## Correction (after review)

The [first judgement of this round](validation/round-7.md) reproduced every output and found two things to add, both checked again here with the reference parser:

- **`--` at the end of a line is silent too.** `x = a--` followed by a line `b` is read as `x = a - (-b)`: TRAMA joins the next line, where JavaScript, Java and C read a postfix decrement and a new statement. The first proposal already covers it; its message should name the postfix decrement as well as the prefix one. The table of other readings now says so.
- **A leading zero before `_` is the same hazard.** `0_17` is 17 in TRAMA and 15 in Java and Go (checked by the judgement), so the second proposal now covers a `0` followed by a digit or by `_`.

The judgement also narrows the precedence record (a probe for `!a == b` can wait for the census) and drops the proposal about the 36 forms that drop a value, which TRAMA-01 §12 item 14 and ADR-0015 decision 3 already cover. The escapes go to item 15 as evidence, for the creator to decide.
