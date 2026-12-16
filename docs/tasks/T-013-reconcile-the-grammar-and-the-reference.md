# T-013: Reconcile TRAMA-01 with the reference

| | |
|---|---|
| Stage | 1 |
| Depends on | T-002, T-003 and T-012, all merged |
| Needs the creator | nothing more: he answered, under "Needs the creator" |
| Size | medium: one session, one change to the grammar |

## Why

There are now three descriptions of what TRAMA accepts: the text of [TRAMA-01](../../spec/TRAMA-01-Grammar.md), the reference parser in `tools/check_examples.py`, and the Rust lexer and parser, which were held to the reference on purpose. Porting them found every place where the first two differ or where the text is silent and the reference decides by accident. They are listed in [crates/core/REFERENCE.md](../../crates/core/REFERENCE.md), each MEASURED.

TRAMA-01 §12, item 15, says this reconciliation is closed before stage 1 whatever it shows, and that each point is the creator's. Until it is, "what the language accepts" has no single answer: the pass over names and the checker would be built on behaviour nobody chose, and each such behaviour becomes harder to change with every example and every measured answer written against it.

Several of the accidents are of the kind the project treats as worst: a text that is accepted and read with a meaning other than the one its author's habit intends.

## Read first

- [crates/core/REFERENCE.md](../../crates/core/REFERENCE.md), whole. It is the input.
- [TRAMA-01](../../spec/TRAMA-01-Grammar.md) §2, §7, §9, §11 and §12 item 15.
- [ADR-0015](../../spec/adr/0015-a-reader-fitted-to-its-authors.md): what is accepted on input because authors write it, and decision 3, on forms that are read with another meaning.
- T-012, for how a change to the grammar is made in one pull request, and T-016 part A, for the three lexical errors already decided.

## What exists today

Checked on `main` at `4a1e165`.

- The Rust lexer and parser agree with the reference on 66 samples, 58 probes, 582 edge texts and 10,000 mutants, with zero differences, in CI.
- `REFERENCE.md` lists: nine places where §2 is silent and the reference decides; three places where the Rust parser and the reference disagree (two limits, one position); six places where both follow the reference against the text of TRAMA-01; two places where one construct has two spellings.
- `check_parser.py` carries named rules that make the comparison pass over known differences: "interpolation positions", "leading bar", "strings by value".
- `check_examples.py` is still the definition of "every example parses".
- The lexer accepts any character inside a string as itself, a NUL or U+2028 included, and §2 does not say whether it may.
- §12 item 15 names two faults of the EBNF besides the parsers: `target` is defined twice, for a plan in §4 and for an assignment in §6, with different meanings; and `if_expr` is used in `primary` (§7) and defined nowhere. Neither needs the creator: each is a fault of the text, corrected under "What to deliver".

## Needs the creator

**The creator's answers.** Yes to all twenty rows, as they stand in commit `f2195b5`. And a decision of his own, for comments, which becomes row 21 below: U+2028 and U+2029 (Zl, Zp), every character of Cc except the tab, and the characters of row 11 are errors inside a comment; the rest of Cf is allowed there, so that a comment can be written in Persian or carry an emoji. His reason: an editor shows U+2028 as a line break, so what follows looks like code and is not compiled.

Three kinds of answer appear below. **Text**: the text of TRAMA-01 is right and both parsers change. **Reference**: the behaviour is right and the text is written to say so. **Error**: the form becomes an error with a message that says what to write.

The principle behind the proposals, so that it can be disagreed with once and not twenty times: a form that an author from another language would read differently becomes an error; a form every such author writes and that can mean only one thing is accepted on input; where neither applies, the stricter reading wins, because loosening later breaks nothing and tightening later breaks programs.

### The lexer, where §2 is silent

| # | Input | Today | Proposal |
|---|---|---|---|
| 1 | `5minx`, `3hd` | `int` then `name`, no error | **Error**: a number directly followed by a letter or `_` that is not a unit; the message lists the units |
| 2 | `@abcx` | `@` then `name` | **Error**: a hash is followed by something that is not part of it |
| 3 | `1e5` | `int` then `name` | **Accepted as a float.** Every donor reads it so and it can mean nothing else; the formatter writes `1.0e5`. `1.e5` and `1.5e` are errors |
| 4 | `x.5s`, `x.1e5` | a duration after a dot; a float broken up | **Error**: after a `.` only a name or a plain integer |
| 5 | `1_`, `1_s`, `1__` | accepted | **Error**: `_` only between digits |
| 6 | a lone `\r` | whitespace | **`\r\n` is a line break; a lone `\r` is an error.** Tools disagree on whether it starts a line, so positions would differ between them |
| 7 | U+00A0, form feed | T1001 | **Reference**, and §2 says it: whitespace is space and tab, nothing else |
| 8 | U+FEFF at the start | T1001 | **Reference**, with a message of its own that says to remove the byte order mark |
| 9 | `////` | a plain comment | already decided by the creator: only exactly `///` is documentation. §2 says it |

### Characters inside strings and comments

| # | Question | Proposal |
|---|---|---|
| 10 | May a string hold a raw character a reviewer cannot see: a control character (NUL, a raw tab, U+007F, U+0085), U+2028 and U+2029, a zero-width or direction mark (U+200B to U+200F, U+2060, U+061C, U+FEFF)? | **No, by Unicode category: in a string every character of Cc, Cf, Zl and Zp is written as an escape.** A reviewer cannot see them, and two tools already disagreed on U+2028 as a line end (T-002's review). A rule by category is shorter to state and to test than a list. Its known cost: Cf holds U+200C and U+200D, which join emoji sequences and are ordinary spelling in Persian and several Indic scripts, so such text must be written with escapes. §12 records that cost, to be revisited when a real program needs it; only Cf may be loosened, never Cc, Zl, Zp or the characters of row 11 |
| 11 | May a string or a comment hold the characters that reorder text on screen (U+202A to U+202E, U+2066 to U+2069)? | **No, anywhere in a program.** They make what a reviewer sees differ from what is compiled, and this language exists to be reviewed. In a string they are written as escapes; in a comment they are an error. (The attack is known for other languages; the task cites its source, read there, before the row enters TRAMA-01) |
| 21 | May a comment hold U+2028, U+2029 or a control character? | **No, decided by the creator.** In a comment, Zl, Zp, every Cc except the tab, and the characters of row 11 are errors; the rest of Cf is allowed. An editor shows U+2028 as a line break, so what follows looks like code and is still read as the comment |

### The parser

| # | Input | Today | Proposal |
|---|---|---|---|
| 12 | `type T = …` | the reference saves its position, tries a type, goes back | **Text, corrected to two tokens.** After `=`: a `\|` starts a sum; a type name followed by `(` or `\|` starts a sum; anything else is an alias. No saved position in either parser. §11's "one token" becomes "two" |
| 13 | `x = a catch { e => b } \|> f` | accepted as `(a catch {…}) \|> f` | **Reference.** The arms are closed by a brace, so it can be read one way only. §7 is written to allow it |
| 14 | `a \|> f[0]`, `a \|> f(b).g`, `a \|> f(b).len()`, `a \|> f(b)(c)`, `a \|> f with (c: d)` | accepted, and applied to the whole pipeline: `(a \|> f)[0]`, `(a \|> f(b)).len()` | **Text: an error**, with the fix that adds the parentheses. An author reads `f[0]` and `f(b).len()` as the stage. `a \|> f(b).len()` matters most, since `x.f(a)` is decided syntax, and gets an edge text of its own. A qualified name as a stage (`a \|> f.g`, `orders \|> shop.top(3)`) is already read as the stage, keeps working and gets a case |
| 15 | `(a,)` | the grouping `(a)` | **Error.** Python and Rust read a tuple of one, and TRAMA has none. `(a, b,)` stays a tuple of two |
| 16 | `match s { "{x}" => 1 }` | a string in a pattern is not read for interpolations | **One rule for every string.** Braces are escaped in a pattern as anywhere else, and an interpolation in a pattern is an error that says a pattern cannot compute |
| 17 | an error inside an interpolation | reported at the string's first character | **At the character itself**, with the string's start as a note. A model corrects what it is pointed at. Both parsers change, and the rule "interpolation positions" leaves `check_parser.py` |

### Limits, spellings and who defines the language

| # | Question | Proposal |
|---|---|---|
| 18 | T-003's rule: every link of a chain (a field, a call, an operator, a pipeline stage, `catch`, `with`, `else if`) counts as a level towards the limit of 256, so `a + a + …` with 256 terms is refused | **Yes**, written into §11 as a stated limit. The message says it is a chain and the fix says to bind part of it with `let`. A second, larger limit for flat chains would need every later pass to walk chains without recursion, which is work with no program yet asking for it |
| 19 | Two spellings: a leading `\|` on a sum of several variants; `"A"` and `"\u{41}"` | Both stay valid input. The formatter writes one: the character itself unless it is one of rows 10 and 11. The leading bar is the spelling of a construct and goes to T-011 as a candidate |
| 20 | After this task, which is the definition: `check_examples.py` or the Rust parser? | **Both, until the grammar chosen by measurement lands (T-015).** Two implementations held to each other are what caught every finding in this file, and that change is the largest the grammar will see. After it, the Rust parser is the definition and `check_examples.py` calls it |

## What to deliver

One pull request, the specification first.

1. **TRAMA-01**: §2, §7, §9 and §11 say what was decided, each sentence written so that it can be tested; §12 item 15 says it is closed and points here, and §12 records the known cost of row 10 for Cf.
   - **The two faults of the EBNF**, with no change to what is accepted: the plan's `target` of §4 takes another name (`plan_target`), and the conditional in `primary` becomes a rule `if_expr` of its own, which `primary` and the `else` branch both use. A few lines added to an existing check confirm that every rule used in the EBNF of TRAMA-01 is defined exactly once.
2. **`tools/check_examples.py` and the Rust lexer and parser**, changed together, with `check_lexer.py` and `check_parser.py` at zero differences.
3. **A probe or an edge text for every row**, so that each decision is held by a check.
4. **The examples**, if any uses a form that became an error.
5. **`crates/core/REFERENCE.md`**: every entry either gone, because the two now agree with the text, or marked as decided with the row above. The file ends with what is still open, which should be nothing.
6. **The named rules of `check_parser.py`** removed where the difference they covered is gone.
7. **TRAMA-03 §4.2**: a row for every new diagnostic.
8. **The stack**: a test that parses the deepest text the limit allows on a thread of 4 MB, and the requirement written in `crates/core/README.md`, so that whoever embeds the core knows it before it fails.

## Choices made here, and why

- **One change for every row.** The rule forbids closing the grammar's gaps one at a time, and these are the remains of one audit.
- **Stricter where in doubt.** At this point there are a few dozen TRAMA programs in the world. Every form refused today can be allowed tomorrow at no cost; every form allowed today is in someone's program tomorrow.
- **Errors carry the fix.** Each new error is a correction a model will pay for. The cost is one round trip when the message says exactly what to write, and several when it does not.
- **Row 3 goes the other way, on purpose.** `1e5` is the one form here that every author writes and that cannot be misread. Refusing it would be strictness for its own sake, which ADR-0015 already decided against.
- **The reference is kept for now.** It costs writing each change twice. It is also the only independent check the parser has, and it has just paid for itself.

## Out of scope

- The spelling of any construct, the comment lexeme, the layout: T-011, T-014, T-015.
- Recovery inside a definition, fixes applied automatically, the formatter.
- New forms. Row 3 accepts a spelling of something the language already has.

## Steps

1. Put the twenty rows to the creator; write his answers into this file. Done: see "Needs the creator".
2. Record the starting point: the outputs of every check, and for each row what both parsers do today.
3. Change TRAMA-01. Then the reference, row by row, with its probe or edge text first, failing.
4. Change the Rust lexer and parser until both comparison scripts are at zero.
5. Remove the named rules that are no longer needed; confirm the scripts still fail when a parser is broken on purpose, as T-002 and T-003 did.
6. The stack test, `REFERENCE.md`, the rows of TRAMA-03, and item 15 of the open decisions of TRAMA-01.
7. Run every check, and the fuzzers of T-002 and T-003 at their larger sizes once.

## Done when

- Every row has a test that failed before its change and passes after.
- `check_lexer.py` and `check_parser.py` report zero differences, with fewer named rules than before or the reason each remains.
- No entry of `REFERENCE.md` describes a behaviour that TRAMA-01 does not state.
- A text with a raw U+202E in a string, and one with it in a comment, are refused, each with a message that names the character by its code. So is a string with a raw U+200D, with the escape as its fix, and a comment with a raw U+2028; a comment with U+200D is accepted.
- Every rule used in the EBNF of TRAMA-01 is defined exactly once, and a check says so.
- The samples, probes and tasks that parsed before still parse, or the pull request lists each that changed and why.
- The checks pass in CI.

## Risks

- **A stricter rule breaks an example nobody noticed.** The checks find it; correct the example and list it.
- **Row 14 breaks qualified stages.** Its case is written before the change.
- **Row 12 changes which error a wrong `type` gets.** Compare the messages for the mutants that touch `type` before and after, and keep the clearer.
- **The creator answers some rows differently.** Each row is independent; the task is the same with any mix.

## Report

The pull request says: the creator's answers; for each row, the test and what changed; the examples that had to change; the rules removed from `check_parser.py`; what is left in `REFERENCE.md`.
