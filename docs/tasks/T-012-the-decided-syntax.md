# T-012: The decided syntax, in the grammar, in one change

| | |
|---|---|
| Stage | 0.5 |
| Depends on | T-001. It comes **before** T-010: the first measurement of TRAMA should not be taken on a syntax already known to be replaced |
| Needs the creator | nothing more: he answered the six points under "Needs the creator" |
| Size | medium, and wide: one session, about seventy texts changed together, every one of them read by a person afterwards |

## Why

The creator has decided four things about the syntax "for a first implementation" ([TRAMA-00, "Decisions"](../../spec/TRAMA-00-Principles-and-Scope.md)): `let` and `var`; a return type on every named definition; no `try` marks in stored text; `x.f(a)` is a call. The grammar, the reference parser, the examples, the skill and the server instructions still describe the starting point (AGENTS.md, "The v0.1 texts lag the decisions"). Until they agree, three things go wrong: a model given the reference text is taught a syntax the project has dropped; the first figures for TRAMA would measure that syntax; and the Rust parser (T-003) would be built against it and rebuilt.

These four are not gaps fixed one at a time, which the rules forbid. They are a batch the creator decided together, and they enter together, in one pull request, with the specification first. Every other spelling stays as it is until it is chosen by measurement (T-011).

## Read first

- [TRAMA-01](../../spec/TRAMA-01-Grammar.md) §1, §2, §4, §6, §10 and §12 items 1, 2, 3, 11, 14, 21 and 23.
- [ADR-0003](../../spec/adr/0003-short-input-elaborated-canonical-text.md), marked "to be revised" for exactly this.
- [ADR-0019](../../spec/adr/0019-in-place-update-and-static-ownership.md), decision 3 and "Spec changes if accepted": what of the method form is **not** part of this change.
- The rule in AGENTS.md: a change of grammar changes TRAMA-01, `tools/check_examples.py` and the examples together.

## What exists today

Checked on `main` at `27b19f3`.

- **Bindings.** `name = expr` binds a new immutable name; `var name = expr` declares a variable; on a variable `=` assigns (TRAMA-01 §6). `let` is not a reserved word. Binding a visible name again is T2004. The parser cannot tell a binding from an assignment; only a pass over names can, and none exists.
- **Return types.** `fn_def` has `[ "->" type ]`: optional. The "short form" leaves it out and the formatter is meant to write it (§1, §4). A `law` has no return type in the grammar; it returns `Bool`. A `tool` already requires one.
- **`try`.** A reserved word and a prefix the formatter is meant to add and remove (§10). The samples that parse contain the word thirteen times, three of them in `spec/examples/settings.trama`.
- **`x.f(a)`.** It parses, as a field access followed by a call (§12, items 14 and 21). Nothing in the grammar changes for it; its meaning is in TRAMA-02.
- **What is checked.** 66 samples (64 that must parse, 2 that must fail) in the `.trama` files and in the Markdown of the repository; 55 probes, of which 26 are rejected today. Two of the rejected probes contain `let` (`a-01_let`, `b-01_let`).
- **The size of the change** (MEASURED with the reference's tokens over the samples that parse): 60 `fn` definitions, 39 of them without a return type; 43 lines that start with `name =`, bindings and assignments together; 13 `try`.
- **Texts a model loads**: the skill in `.agents/skills/trama-syntax` (copied to `.claude/skills`), `spec/mcp/server-instructions.txt` (3,352 of 4,096 characters allowed) and the tool descriptions in `spec/mcp/tools.json`.
- **Figures that depend on the samples**: the tables of `docs/research/data/tokens`, made by `tools/measure_tokens.mjs` and `tools/measure_spellings.mjs`, and every sentence that quotes them.

## What was done

Done with [T-016](T-016-what-the-research-rounds-change.md)'s part A, as one change to the grammar. Run on the machine where this was written: Python 3.14.4, rustc 1.100.1.

- **The decisions** are in TRAMA-00's "Syntax" row, in TRAMA-01 §2, §4, §6, §7, §10 and §12 (items 1, 2, 11, 14, 15, 21 and 23 open with what was decided), in TRAMA-02, in TRAMA-03 §4.2 and in ADR-0003, which keeps only the derived effect row. New codes: T1013 (`--`), T1014 (a leading zero), T1015 (an escape not on the list), T1016 (a `fn` without a return type), T2011 (`=` on a name never declared). T3010 now means a body that does not fit the written return type, and T4004 is kept so that the code is never reused, but is no longer produced.
- **`tools/check_examples.py`** reserves `let`, parses `let pattern = expr`, requires `->` on `fn`, and refuses the three lexical forms with a message that names what was meant. It also no longer reads `\u{…}` in a string as an interpolation, a bug that §12 item 15 recorded.
- **The samples** (MEASURED with the reference's tokens over the 64 that must parse): 54 `let`, and 2 more in the two `trama-invalid` blocks, which fail with the same messages as before, four columns later; 39 return types, each in [T-012-returns.md](T-012-returns.md); the 13 `try` marks removed. Every plain `=` that starts a statement now targets a `var` or a path rooted at a parameter: checked by a script over the reference's tokens and by reading.
- **The probes** were brought to the decided syntax, by the creator's answer when 44 of them began to fail for the missing `->` before reaching their own form. 50 probes took a return type or `let` where neither is the form they test; `a-01` and `b-14`, which test exactly those, kept their text. Three probes were added (`c-02` to `c-04`). Of the 55 old probes one changed verdict: `b-01_let` now parses. Two kept their verdict with another message: `a-01_let` and `b-14_return_type_colon` now report the missing return type.
- **The figures that moved** (o200k_base, `tools/measure_tokens.mjs`) are corrected in annex D, TRAMA-00, TRAMA-01 §12 item 10, ADR-0018 and the second round. Over the six samples TRAMA as written is 479 tokens against 429 for Python; on the starting syntax it was 450. The sizes of the texts a model loads were corrected in TRAMA-03, ADR-0007, ADR-0015 and T-010: skill 2,827 tokens, server instructions 894 tokens and 3,523 characters, tool definitions 1,258.
- **Rulings** made on the way:
  - The kit's meaning items were given return types and `let` because the checks parse them; nothing else in the kit changed.
  - The token samples' "short form" became "as written", meaning the return type and `let`, with no `try`; "canonical" is that text plus the effect row.
  - The record in `measure_spellings.mjs` was invalid TRAMA, and was corrected.

## What to deliver

One pull request in which all of the following agree.

1. **TRAMA-01.**
   - §2: `let` is a reserved word.
   - §6: `statement` gains `"let" pattern "=" expr`. `name = expr` and the compound operators are assignment only. The paragraph on scope is rewritten around `let`; the reason it gives (a rebinding inside a loop that silently leaves the outer name unchanged) no longer applies and is replaced by the rule itself.
   - §4: `fn_def` has `"->" type` without brackets. The paragraph on `fn` says the return type is written by the author and checked against the body; only the effect row is derived.
   - §1: the pair "short form" and "canonical text" becomes one program and what the formatter adds to it, which is now the effect row alone.
   - §10: `try` as the creator decides in point 4 below.
   - §12: items 1, 2, 11, 21 and 23 stay, each with a first sentence saying what was decided. No item is deleted.
2. **TRAMA-02**: where `x.f(a)` is resolved (point 5 below); the sentences that speak of a derived return type.
3. **TRAMA-03 §4.2**: T2004 reworded for `let`; a new code for an assignment to a name that was never declared, with the fix that adds `let`; T4004 marked as no longer produced if `try` leaves the input. Codes are never reused or removed.
4. **ADR-0003**: rewritten as what remains of it, with the two decisions that replaced the rest. Its status stays a working assumption.
5. **`tools/check_examples.py`**: `let` in `KEYWORDS` and in `statement`; `->` required after the parameters of a `fn`, with a message that says what to write. The docstring names the grammar it follows.
6. **Every sample**: each binding takes `let`; each `fn` takes its return type; `try` goes where point 4 says. The two `trama-invalid` blocks still fail **for the reason they were written to show**.
7. **The probes are not edited.** They are forms other languages make habitual, and their verdicts are the point. *Changed by the creator during the work*: once `->` was required, 44 probes failed for it before reaching their own form, so they were brought to the decided syntax wherever the return type and `let` are not the form they test ("What was done"). The table in `docs/research/data/census/README.md` is regenerated and the sentence of `docs/eval/README.md` that quotes the count is corrected.
8. **The model-facing texts**: the skill (both copies), the server instructions (still within the limit), the tool descriptions if they show code.
9. **The token tables**: both scripts rerun, the tables regenerated, the TRAMA strings inside `measure_spellings.mjs` rewritten in the new syntax. Every sentence that quotes a figure which moved is corrected, or says that it was measured on the starting syntax where the comparison it makes is about that.
10. **`docs/tasks/T-012-returns.md`**: a table of every `fn` that gained a return type, with the type written and one line of why. It is what the reviewer checks, since nothing mechanical can.
11. **AGENTS.md**: the sentence about lagging texts no longer lists what this task has brought up to date.

## Needs the creator

Each point has a proposal. A yes to all six is enough to start.

1. **Timing.** Proposal: now, before TRAMA is first measured. The alternative is to measure the starting syntax first, to have a before and after; it costs a run on a syntax nobody intends to keep.
2. **`let` everywhere a new name appears in a statement**, including unpacking: `let (q, r) = divmod(a, b)`. The names of a `for`, of a `match` arm and of a lambda's parameters are introduced by those constructs and take no `let`. Binding a name that is already visible stays an error (T2004); whether to allow it is item 3 of §12 and waits for the census.
3. **`name = expr` on a name that was never declared is an error**, found by the pass over names, with a fix that adds `let`. Proposal: yes. A model that forgets `let` hears of it in one answer with the fix attached.
4. **`try` on input.** The decision covers stored text. For input there are two ways: (a) it is still accepted, means nothing, and the formatter drops it; (b) it is refused with a message that failures propagate without a mark. Proposal: (a) for now. Models write `try` by habit from two languages they know well, and refusing it costs a correction each time for a word that changes nothing; the census counts how often it is written, and (b) can follow from that. Either way no example in the repository shows it.
5. **What `x.f(a)` means.** Proposal: if the type of `x` has a field `f`, it is that field, called; otherwise it is the function `f` with `x` as its first argument, exactly as `f(x, a)`. It does not update `x`. The form that updates in place needs the mark on the first parameter, which ADR-0019 keeps out of the grammar until both forms are measured; this task does not add it.
6. **Return types.** Required on `fn`. A `law` has none, because it always returns `Bool`. A function that returns nothing writes `-> ()`. Proposal: yes.

**Answered by the creator: yes to all six, and (a) for point 4.**
- On point 1, his reason: measuring a syntax already decided to change spends a run and teaches nothing.
- On point 4, his reason: refusing `try` costs a correction each time for a word that changes nothing. The census says whether to move to (b).
- **The three lexical changes of [T-016](T-016-what-the-research-rounds-change.md) part A go into this same change**, at his answer to T-016's points 1 and 2:
  - `--` is one lexeme that is always an error;
  - an integer with a leading zero is an error;
  - an escape not on the list is an error, and `\r` joins the list.

  That keeps the grammar to one change and the lexer of T-002 to one writing.

## Choices made here, and why

- **One pull request.** The rule that grammar, parser and examples move together exists because a repository where they disagree for a day teaches the wrong syntax to whichever session reads it that day.
- **The parser stays a parser.** Telling a binding from an assignment needs to know which names are visible, and that is the pass over names (T-005). Putting a table of names inside the reference to catch a missing `let` would make it a second, partial implementation of that pass, which T-003 would then have to copy. The cost is stated under "Risks".
- **The probes keep their text.** Rewriting them in the new syntax would erase the evidence they are: which habitual forms the grammar accepts. Their changed verdicts are the first measured effect of this change. *Overruled by the creator during the work*: a verdict about the missing `->` was evidence about nothing, so only the form each probe tests was kept.
- **Figures are regenerated in the same change.** A table tagged MEASURED "by a script in `tools/`" must be what that script prints today. Where a sentence compares the starting syntax with another language as part of an argument already made (the review records, an annex's history of a decision), it keeps its figure and says which syntax it measured: the argument was about that text.
- **A table of the return types added.** Thirty-nine types written by hand with no checker are thirty-nine places to be wrong, and a wrong type in a canonical example will be learned by every model that reads the reference. A reviewer cannot find them in a diff of seventy files; in one table he can.
- **`inout` and the comment lexeme are not in this change**, although both have a decided direction. The first waits for the census by the record that defines it. The second is "decided by counting", which is T-011.
- **Integer division is not in this change.** That `/` on integers is an error is a decision about meaning: it changes TRAMA-02 and the prelude (T-004), and no rule of the grammar.

## Out of scope

- Any other item of TRAMA-01 §12.
- The Rust parser. If T-003 is already merged, it is changed in this same pull request so that the two never disagree, and `check_parser.py` stays at zero differences.
- The review records under `docs/review/_records`: they are the record of what was reviewed and are not rewritten.
- The pilot kit under `docs/eval/census/kit`: unchecked material written against the starting syntax. One line in its README says so.

## Steps

1. Get the creator's answers. Write them into TRAMA-00, "Decisions", in the row "Syntax", before anything else.
2. Record the starting point: the output of the four checks, of both token scripts, and for each `trama-invalid` block the message and position it fails with.
3. Change TRAMA-01, TRAMA-02, TRAMA-03 and ADR-0003. At this point the examples inside them fail; that is expected and is the list of work.
4. Change `tools/check_examples.py`. Run it: every `fn` without a return type is now reported. That list is the skeleton of the table of item 10.
5. Work through the samples file by file: return types first (the parser finds every missing one), then `let`, then `try`. After each file, run the check.
6. For `let`, where the parser cannot help: in each definition, list the names that appear as the target of a plain `=`; each must have a `let`, a `var`, a parameter or a pattern above it in an enclosing block. Do this with a short script over the reference's tokens and by reading; say in the pull request which.
7. Check the two `trama-invalid` blocks against step 2: the same kind of message, at the corresponding place. A block that now fails earlier, for a missing `let`, is wrong.
8. The skill and its copy, the server instructions, the tool descriptions. Run `check_repo.py`.
9. Rerun the token scripts; regenerate the tables; search the repository for every figure recorded in step 2 that changed.
10. Regenerate the table of probes; correct the count where it is quoted.
11. Read the complete diff of `spec/examples` and of the skill once more as a reader who has never seen the old syntax.

## Done when

- The four checks pass. `check_examples.py` reports the same number of samples as before, with 0 failed.
- `grep -rn "^\s*[a-z_][a-z0-9_]* = " spec/examples` shows only assignments to names declared with `var`, each confirmed in the pull request.
- No `.trama` file and no block tagged `trama` contains `fn` without `->`, or `try` (if point 4 is answered as proposed).
- Each `trama-invalid` block fails with the message recorded in step 2, or the pull request says why it changed.
- `diff -r .agents/skills .claude/skills` is empty and the server instructions are within their limit.
- The table of probes and both token tables are what the scripts print today.
- `docs/tasks/T-012-returns.md` has a row for every `fn` that had no return type: 39, or the pull request says why the count differs.
- TRAMA-00, TRAMA-01 §12, ADR-0003 and AGENTS.md say the same thing about what is decided.

## Risks

- **A binding left without `let` still parses**, as an assignment to a name that does not exist, and no check catches it until the pass over names does. Step 6 and the reading of step 11 are the only guard. T-005 must run its pass over every sample as part of being done, and this task adds that line to T-005's entry in [the list](README.md).
- **A return type written wrong.** Nothing checks types. The table of item 10 is the guard; where a type is not obvious from the body and the prelude, say so in the table rather than guess quietly.
- **A figure quoted somewhere the search does not reach**: in a sentence that words the number differently ("about a fifth"). Search for the numbers and for the names of the tables; list in the pull request the files read.
- **The server instructions pass their limit.** `let` and a return type add characters to its example. Shorten the example, not the rules.
- **The creator answers point 4 with (b).** Then `try` leaves the grammar's expression rule, the parser refuses it with a message, T4004 is retired, and the probes that use `try` change verdict. The rest of the task is the same.

## Report

The pull request says: the creator's six answers; the checks run and their output before and after; how many bindings took `let`, how many functions took a return type, how many `try` marks went; the probes whose verdict changed; the figures that moved, old and new; which types in the table the author was least sure of.
