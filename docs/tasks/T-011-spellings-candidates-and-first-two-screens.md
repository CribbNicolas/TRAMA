# T-011: The spellings: constructs, candidates, and the two screens that need no model

| | |
|---|---|
| Stage | 0.5 |
| Depends on | T-001. It is better after T-010, whose list of constructs where attempts broke says where to look first, and it does not have to wait for it |
| Needs the creator | nothing to do it; at the end, his reading of the sheets. It decides nothing by itself |
| Size | medium to large: two sessions. It is the first of three; T-014 and T-015 follow |

## Why

The fourth rule of [TRAMA-00](../../spec/TRAMA-00-Principles-and-Scope.md) is what the creator called a merge of the best syntax: no language is the model, and for each construct the candidates are the ways existing languages write it, chosen by measurement of three things **in this order**: that it cannot silently mean something else; how reliably models write and read it; what it costs in tokens.

Two of those need no model: whether a spelling means something else in a language models write daily, and what it costs. This task does those two for every construct, so that the expensive test (models writing and reading, T-014 and T-015) is run only on candidates that survived, and only where the survivors differ. It is the difference between testing sixty spellings with a model and testing fifteen.

## Read first

- [TRAMA-00](../../spec/TRAMA-00-Principles-and-Scope.md), rule 4 under "What changes with the models", whole, including what it says about borrowing a construct with its surrounding forms.
- [SPELLINGS.md](../research/data/tokens/SPELLINGS.md) and `tools/measure_spellings.mjs`: the first table and how it was made.
- [TRAMA-01](../../spec/TRAMA-01-Grammar.md) §12: the open items, many of which are a choice of spelling.
- `docs/research/data/census/README.md`: the probes, which are forms that already parse with another meaning.

## What exists today

- `SPELLINGS.md` (MEASURED, three offline tokenizers, none that of a current model): four constructs in up to seven languages, the layout of one function three ways, and bindings three ways. Its findings so far: no language is cheapest throughout; a type with two cases and a function over it costs 35 tokens in the cheapest spelling and 75 in the dearest, with TRAMA's at 53; indentation costs 37 where braces cost 44; single-letter keywords save nothing.
- One hazard is documented and decides nothing yet: `//` starts a comment in TRAMA and divides in Python, so `let h = total // 2` parses as `let h = total` (TRAMA-01 §12, item 17). `--` is not a candidate for the comment lexeme: since T-012 it is an error, T1013 ([T-016](T-016-what-the-research-rounds-change.md), part A).
- The probes: 58 habitual forms, each run through the parser; some parse with another meaning.
- Data for the precedence of operators, not a change ([round 7](../../research/claude/round-7.md)): today's precedence groups every pair of binary operators as JavaScript does, and as Python does except after `!`. A probe for `!a == b` waits for the census to show it written.
- Decided already and not reopened here: `let` and `var`; a written return type; no `try` marks in stored text; `x.f(a)` is a call; integer `/` is an error, and `%` on `Int`; `--`, a number with a leading zero and an escape not on the list are errors; the lexical and parsing rows of [T-013](T-013-reconcile-the-grammar-and-the-reference.md).
- A candidate left by T-013 (row 19): a sum of two variants or more may be written with a leading `|` or without one, and the formatter writes it. Whether input keeps both spellings is a choice of spelling, for this task.
- No list of constructs. No candidates beyond the four of the table.

## What to deliver

1. **`docs/research/data/spellings/CONSTRUCTS.md`**: the list of constructs the language has to spell, each with the section of TRAMA-01 that defines it today and the open item of §12 it settles, if any. It includes the ones that are not keywords: the layout of blocks, how a statement ends, the brackets of type arguments, where a type is written, the comment lexeme.
2. **For each construct, a sheet** `docs/research/data/spellings/<construct>.md` with:
   - **the candidates**: two to five, each one the spelling of a named language, with the page of that language's own reference where it is defined (VERIFIED, with URL), and today's spelling among them;
   - **what comes with it**: the forms that surround the construct in its language and would have to be borrowed too or refused by name (rule 4);
   - **the first screen, meaning**: for each candidate, whether the same text is valid in Python, Rust, TypeScript, Go, Java, C or Swift with a different meaning. Each claim of "valid, and means something else" is shown by a file run through that language's own toolchain, kept under `docs/research/data/spellings/hazards/`;
   - **the second screen, cost**: tokens for one fixed set of small programs written with each candidate, by the tokenizers pinned in T-001;
   - **the verdict of the two screens**: out (a hazard), or still in; and among those still in, whether the cheapest and the dearest differ by more than a quarter.
3. **`tools/measure_spellings.mjs` extended**, or a successor: it reads the candidates from data files and prints every table. The sheets' tables are generated regions, checked as in T-004.
4. **`docs/research/data/spellings/SUMMARY.md`**: one row per construct: candidates in, candidates out and why, the spread in cost, and one of three outcomes: **settled by the screens** (one candidate left, or the rest are within a quarter and today's spelling is among them, so it stays); **needs the reading test** (T-014); **needs the creator** (a hazard that every candidate has, or a choice between bundles).
5. **Two lines in [the list](README.md)** made into what they need to be by this task's result: T-014, the reading test, and T-015, the writing test and the proposal of a grammar as one change.

## The two screens, exactly

**Meaning.** A candidate fails when a text a model could plausibly write in it is accepted by one of the seven languages and does something different there, **or** when a text in the habit of one of those languages is accepted by the candidate and does something different in TRAMA. The second direction is the one that has already been seen (`//`). A candidate that is simply an error elsewhere passes: an error is loud. A hazard is recorded with the two texts and the two results.

**Cost.** The programs are the reference solutions of the fixed set of T-008 if that task is merged, written once in TRAMA's current syntax and then rewritten mechanically for each candidate of one construct, with everything else unchanged. If T-008 is not merged, the programs under `docs/research/data/tokens/samples`. The figure is the total over the programs, per tokenizer. A difference is counted only above a quarter of the cost **of the construct's own tokens**, and the sheet also gives it as a share of the whole program, because a construct that is rare cannot matter however dear it is.

## Choices made here, and why

- **Hazards are shown by running, not by knowing.** Everyone is sure what `//` does in a language they use and less sure of the sixth language on the list. A file and its output cost a minute and cannot be misremembered.
- **Seven languages for the screen of meaning.** They are the ones models have written most. A hazard matters in proportion to how strong the habit is, and a clash with a language models rarely write is recorded and does not eliminate.
- **Candidates come only from existing languages, with the page that defines them.** That is the rule, and it has a reason beyond tidiness: a spelling a model has seen a million times is written reliably before the model has read a line of TRAMA's reference. An invented spelling starts at zero whatever it costs.
- **The construct's surroundings are written on the sheet.** Rule 4 warns that a borrowed form drags its neighbours' expectations with it. An equation over patterns is cheap in the language it comes from partly because of how that language applies functions; taken alone it may promise things TRAMA does not have.
- **Cost on whole programs, changed one construct at a time.** The table that exists compares a construct across languages, which mixes the construct with everything else those languages do. Holding the rest fixed isolates what the choice is worth, and the share of the whole program says whether it is worth deciding at all.
- **Offline tokenizers here, the provider's count later.** The plan says a decision rests on the provider's count. This task decides nothing; it removes candidates that are out for meaning and orders the rest. T-015 recounts the finalists with the provider before anything is proposed.
- **When the screens do not separate the candidates, today's spelling stays.** Stability is one of the concepts of [DIRECTION.md](../../DIRECTION.md): every change to the grammar is paid for in every example, every reference and every answer already measured.
- **Three tasks and not one.** The reading test needs only a model and programs to show it. The writing test needs a parser for each surviving candidate, which is real work and should be spent on the few that are left. Each of the three ends in something the creator can read.

## Out of scope

- Any model call: T-014 and T-015.
- Any change to TRAMA-01, the parser or the examples.
- Choosing. The summary says what the screens show; the creator decides each construct, at the end of T-015, as one change.
- The names of the prelude (the census and T-010) and what a name costs: a line in the summary notes the method, and it is done when the prelude is.
- New constructs. The list is what the language has, plus the forms §12 says it lacks.

## Steps

1. Write `CONSTRUCTS.md` from TRAMA-01 §4 to §10 and §12. Have it read against the canonical programs: every form that appears in them is on the list.
2. For each construct, find the candidates at the languages' own references. Start with the constructs where T-010's answers broke, if that list exists; otherwise with layout and the type with cases, where the first table shows the widest spread.
3. Install the seven toolchains in a container whose image is pinned. Write the hazard files as each candidate is added.
4. Write the programs for the cost screen and the mechanical rewriting per candidate. Check each rewritten program by eye; nothing parses them.
5. Generate the tables, write the verdicts, then the summary.
6. Write the files of T-014 and T-015 as far as this result determines them, or their lines in the list.

## Done when

- Every form used in `spec/examples` belongs to a construct on the list.
- Every candidate has a URL to its language's reference that was fetched in this session.
- Every hazard claimed has a file and a recorded output; every candidate marked as clean was run in the seven languages, or the sheet says which could not be installed.
- The tables are generated regions and the check passes.
- The summary has one of the three outcomes for every construct, and the count of each.
- `//` appears as a hazard with its two texts, found by the method and not carried over from the grammar's note.
- The earlier checks pass.

## Risks

- **The list of constructs grows without end.** Cut by use: a construct that appears in none of the canonical programs and none of the tasks' solutions is listed and not screened.
- **A candidate cannot be rewritten mechanically** because it changes the shape of the program (equations over patterns in place of a `match`). Write it by hand, say so on the sheet, and treat its cost as less certain.
- **Layout dominates everything.** The first table suggests it might: seven tokens in forty-four on one function. It is the choice with the widest consequences (the lexer, every example, how a statement ends) and the one a model's habits are strongest about. Give it the first and most careful sheet, and expect it to be marked as needing both tests.
- **A hazard that every candidate has**, as with any infix operator some language reads differently. Then no spelling is safe and the question becomes which error is loudest; mark it for the creator with the evidence.

## Report

The pull request says: the number of constructs listed and screened; candidates out for meaning, with the hazards found that were not known before; the constructs where cost separates the candidates by more than a quarter; the count of each outcome; which constructs go to the reading test first and why.
