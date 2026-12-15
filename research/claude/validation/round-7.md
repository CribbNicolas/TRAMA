# Round 7, judged

[Round 7](../round-7.md): which habits of other languages does TRAMA read today with another meaning?

**In short: every output reproduces byte for byte, the three new forms are real and not in the repository, and none of the three fixes changes the parse of any TRAMA text in the repository.** This is the kind of round that is worth most: it applies a rule the repository already has (ADR-0015 decision 3: a form that parses with another meaning becomes an error, without waiting for the census) to forms nobody had listed. Like round 6, it says at the start that it brings data for existing items, which is accurate.

## What was rerun

- All four scripts, on the same machine: `r7_lexemes.sh` (with Python, Go, the TypeScript compiler and a JDK), `r7_screen.py`, `r7_prec.py` and `r7_hazards.sh` (with Node, Python, Go, Java, Rust and gcc). Each output is identical to the committed file in [data/round-7](../data/round-7/README.md).
- **The checker's string rule.** In `tools/check_examples.py` a string is `"(?:\\.|[^"\\\n])*"`: a backslash and any character. Finding 4 is the checker's rule as written, not an accident of the screen.
- **Nothing in the repository uses the three forms.** I tokenized every TRAMA text in the repository with the reference lexer (`.trama` and `.tprobe` files and `trama` blocks in Markdown, 394 texts, a wider set than the round's 119, review records and this folder left out): no two adjacent `-`, no integer with a leading zero, and one unlisted escape, `\r`, only in `spec/cases/cases.trama` (four strings on lines 71, 80 and 82, as the round says). The census probes contain none of the three forms, and no text in `spec/`, `docs/` or IDEAS.md mentions a decrement, octal or an unlisted escape.
- **Is the list nearly complete?** The screen tries one lexeme or one literal at a time, so I tried 30 forms built from more than one token, which it does not cover: the ternary `c ? a : b`, Python's `a if c else b`, `**`, `^`, `&`, `|`, `>>`, `~`, `!==`, `a?.b`, `a!`, a slice, `0x1F`, `1e3`, `.5`, `5.`, single quotes, `and`, `is`, `in`, `as`, `#` and `/* */` comments, `+=`, a tuple index, and lines that start with `.`, `*`, `+` and `[`. Every one is rejected or reads as its donor means it, except the line that starts with `[`, which is the known case the round lists. That supports Finding 1.
- **The cited texts.** ADR-0015 decision 3, TRAMA-01's lexical table and §12 items 14, 15 and 17, TRAMA-02 §3 (T2007), and the rule in `spec/cases/cases.md` ("an error or a named function beats a silent choice") say what the round quotes.

## One reading to add

The round's table says `--` between operands is a form "no donor writes with another meaning". One of its positions is: `--` at the end of a line, `x = a--` followed by a line that starts with an expression. In JavaScript, Java and C that is a postfix decrement and a new statement. TRAMA continues the line, so `x = a - (-b)`, silently. The round's first proposal covers it, so the verdict does not change, but the message for `--` should name the postfix decrement too.

## Ideas

### Two adjacent `-` are one lexeme that is always an error, with a fix: advance

- **New?** Yes. No probe, item or ADR names it.
- **Evidence.** Reproduced in all four donors that have a compiler here; the parse is the reference parser's own. It is silent: the type fits and nothing is dropped, so no later stage would catch it.
- **Worth.** It closes a silent wrong answer at the cost of one row of the lexical table. It also gives the T2007 cases (`--x` as a statement) and SQL's `--` comment a message that names what the author meant.
- **To advance.** An item 14 form in TRAMA-01 §12 and a probe beside `c-01`, now; the change to the lexical table is the creator's, by ADR-0015 decision 3. Two things to settle with it: the comment lexeme is still open (TRAMA-00, "Still open" row 3), and this closes `--` as a candidate; and T-002 writes the lexer from the reference, so the decision is cheaper before that task than after.

### An integer with a leading zero and another digit is an error, naming both values: advance

- **New?** Yes.
- **Evidence.** Reproduced: 15 in Go, Java, C and JavaScript scripts, 17 in Rust and TRAMA, an error in Python and JavaScript modules. `spec/cases` already states the rule that decides it.
- **Correction.** The rule should also cover a leading zero followed by `_` and a digit: Java and Go print 15 for `0_17` (checked here), and Python refuses it. "A `0` followed by a digit or by `_`" is the safer statement.
- **To advance.** As the first: a probe now, the row of the lexical table by the creator, before T-002.

### An escape not on the list is an error, and `\r` is either added or written as `\u{D}`: advance, as evidence for item 15

- **New?** The disagreement between grammar and checker is item 15's kind, and T-003 notes that the creator has reserved item 15 for himself. What is new is that the specification's own `spec/cases` relies on an escape the grammar does not define, and that the donors split three ways on unknown escapes.
- **Evidence.** Reproduced, and confirmed in the checker's code and in the repository scan above.
- **To advance.** Add it to item 15 as a fourth disagreement, with the `\r` question named. Which way `\r` goes is the creator's choice; either way `spec/cases` and the grammar should agree.

### Record that today's precedence groups like JavaScript, and like Python except after `!`: refine

- **Evidence.** Reproduced: 159 of 195 parse, all grouped as TypeScript groups them, 11 differ from Python.
- **Correction.** The risk the round names is narrow. A model writing in Python's habit writes `not`, which TRAMA rejects. A model writing `!` is already in a C-family habit, where the grouping matches. The case left is a model that turns `not` into `!` while keeping Python's grouping in mind.
- **To advance.** One line in T-011's sheet for operators. A probe for `!a == b` is cheap, but it can wait for the census to show `!` written in Python's sense.

### Keep the 36 forms that drop a value on T2007's list of fixes, naming the donor's meaning: drop

- TRAMA-01 §12 item 14 already says such forms are "caught by T2007 once a checker exists", and ADR-0015 decision 3 already gives every known foreign form a code that names the TRAMA form. The 36 rows in `screen.tsv` are useful as the list the checker's messages start from, but that is data, not a new proposal.

## Summary

| Idea | Verdict |
|---|---|
| `--` as one lexeme that is always an error | advance |
| A leading zero is an error (also before `_`) | advance |
| Unlisted escapes and `\r`, under item 15 | advance |
| The precedence record and `!a == b` | refine |
| The 36 dropped-value forms on T2007's list | drop |
