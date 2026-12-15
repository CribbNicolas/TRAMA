# T-016: What the research rounds change

| | |
|---|---|
| Stage | 0.5 and 1 (parts A to D); parts E and F are notes placed where later stages will find them |
| Depends on | nothing to start. Each part says what it does if the task it touches is already done, in progress or not started |
| Needs the creator | nothing more: he answered all seven points (see "Needs the creator") |
| Size | medium, and wide: one session for parts A to D, a short one for E and F |

## Why

[research/claude](../../research/claude/README.md) holds twelve rounds of research and a separate judgement of each ([validation](../../research/claude/validation/README.md)). They propose and decide nothing, and nothing outside that folder was changed. Meanwhile the tasks are being built. An idea that is right and stays in a research folder is lost to whoever builds the lexer, seals the vectors or fills the prelude without having read it.

This task carries into the project the proposals that fit it, each to the one place where it takes effect. It is a task of its own, and not edits to the tasks concerned, because those may already be under way in another session: a task file changed under a session that is halfway through it is worse than a late correction.

The selection was made by reading the index, the twelve judgements and what each idea is said to wait for. The rounds' scripts were not rerun for this task; the judgements say they reproduced every round.

## Read first

- [research/claude/README.md](../../research/claude/README.md): the table of ideas and their status.
- [research/claude/validation/README.md](../../research/claude/validation/README.md): the criteria and "What recurs across rounds".
- For each part below, the round it names and that round's judgement, including the round's "Correction (after review)". Where a round and its correction differ, the correction is what is carried.

## The rule for every part

Before touching anything, look at the state of the task the part names, on `main` and in open pull requests:

- **Not started**: change the task's file, so that whoever does it finds the point there.
- **In progress** (an open branch or pull request): do not touch its files. Write the point as a comment on that pull request, or leave the part for after its merge and say so in this task's report.
- **Done**: change what the task delivered, as a correction, in this task's pull request.

Every change keeps its source: the round, and the tag the round gave its evidence.

## Part A: before the lexer and the decided syntax (T-002, T-003, T-012)

Three forms that TRAMA's parser reads today, silently, with a meaning other than the one a habit from another language intends ([round 7](../../research/claude/round-7.md), MEASURED against the reference parser and the donors' own toolchains). [ADR-0015](../../spec/adr/0015-a-reader-fitted-to-its-authors.md) decision 3 already says such a form becomes an error without waiting for the census; these are three it did not list.

| Form | Today | Proposed |
|---|---|---|
| Two adjacent `-`: `x = --a`, `x = a--` followed by a line `b` | a double negation; and the second joins the next line as `a - (-b)` | one lexeme that is always an error, with two fixes (a decrement written out, `-(-a)`); the message names the prefix and the postfix decrement and SQL's comment |
| An integer that starts with `0` followed by a digit or `_`: `017`, `0_17` | 17 | an error naming both values (17 and the octal 15), with the decimal as the fix |
| An escape that is not on TRAMA-01's list: `\x41`, and `\r`, which `spec/cases` already uses | read as written | an error with a fix (`\u{41}`); `\r` either joins the list or `spec/cases` writes `\u{D}` |

**Done in [T-012](T-012-the-decided-syntax.md)**, as one change with the decided syntax: the probes `c-02` to `c-04`; the three errors in TRAMA-01 §2 and §12 and in `tools/check_examples.py`, as T1013, T1014 and T1015 (TRAMA-03 §4.2), with `\r` on the list; T-002's "What exists today", since the Rust lexer does not exist yet; and the two lines for T-011. No sample used any of the three forms.

What to do:

1. A probe for each form in `docs/research/data/census/probes`, beside `c-01`. This needs no decision and is done first.
2. With the creator's yes: the rows of the lexical table of TRAMA-01 §2, the forms in §12 (item 14 for the first two, item 15 for the escapes), `tools/check_examples.py`, and the examples if any uses them. One change, by the rule that grammar, parser and examples move together.
3. The same in the Rust lexer if T-002 is done; in T-002's file, under "What exists today", if it is not.
4. `--` leaves the list of candidates for the comment lexeme: one line in T-011.
5. Also for T-011, as data and not as a change: today's precedence groups every pair of binary operators as JavaScript does, and as Python does except after `!`; a probe for `!a == b` waits for the census to show it written.

## Part B: the task set (T-008, done) and how the runs are read (T-009, T-010)

**Done** (points 1 to 5; point 6 was done in T-008's pull request): `tools/eval/mutants.py` and `check_tasks.py --mutants`; four added vectors in `docs/eval/tasks/added`, which `drive.py` reports apart and `--solve` proves; the creator's answer and the first pass in [docs/eval/tasks](../eval/tasks/README.md), "Added vectors"; the sentences of points 3 and 5 in [docs/eval](../eval/README.md) and T-010; T-009's verdict with the added vectors beside it. The held-back set gave counts only.

**T-008 is merged.** It delivered 11 fixed tasks and 9 held back, and `docs/eval/tasks/SELECTION.md` says why the sets are smaller: of the 81 eligible exercises only two are a structure changed step by step that can be compared by one result, so `state` has two fixed tasks (`camicia`, `save-the-cow`) and none held back. The exercises written as a list of operations (`bank-account`, `circular-buffer` and their like) were passed over, because their cases have no result of their own. So everything in this part is a correction to what T-008 delivered, or a note for the runs.

1. **Mutants of the reference solutions** ([round 5](../../research/claude/round-5.md)). For each of the 20 tasks, every single-point change of its Python reference solution is run through `tools/eval/drive.py`, and the survivors that behave differently from the reference are read. Each is a wrong program that the vectors count as solved. The output is the list of survivors, each with a case it gets wrong; **no score** (annex F §3 and ADR-0010 decision 7 already refuse a mutation score). It becomes `python3 tools/eval/check_tasks.py . --mutants`, run by hand and not in CI. **It is done before the first run of T-009**, by the creator's second condition on point 3. It starts with `save-the-cow`, `armstrong-numbers` and `alphametics`: with 7, 7 and 8 hidden vectors, they have the fewest in the fixed set (MEASURED, the task files). The round's `research/claude/tools/r5_mutants.py` is the starting point. For the held-back set the report gives counts only.
2. **What a survivor is allowed to change.** T-008 says vectors are never edited and statements take nothing added. So a gap has two honest outcomes, and the creator chooses which is allowed (point 3 under "Needs the creator"): the task carries added vectors in a separate file, each with its reason and never mixed with the source's; or the gap is recorded beside the task and every run reports that task with the caveat.
3. **The task set cannot show the update form.** [Round 4](../../research/claude/round-4.md) found that the question ADR-0019 waits for (does a function that updates its argument also return a value) can only be read on tasks with operations over a structure: on the pilot kit 0 of 144 programs define such a function, and on five state exercises all 30 do. Those are exactly the exercises T-008's rule passed over. With two `state` tasks, neither a list of operations, the coarse tests will say nothing about that form, and a reader could take the silence for "it never appears". Two things follow:
   - one sentence in docs/eval and in T-010: the fixed and held-back sets are not evidence for or against the update form;
   - a question for the creator (point 7): add a small third set for that one question, the five state exercises of round 4 with the statements it wrote (`research/claude/data/round-4/state/tasks.md`), kept apart from the two sets and never mixed into their ratios.
4. **Counting, when that form is read**: three classes of updating function, returns nothing, can fail, returns a value. Counted as one class, "returns something" is nearly three times the shape the question is about.
5. **One model's samples agree with each other** (rounds 2 and 5): six programs from one model agreed on all 4,071 inputs. Agreement between samples is not evidence that an edge is decided. One sentence in docs/eval, where samples are described.
6. **Done in T-008's pull request.** T-009's size: its file said 12 tasks and 48 cells. With 11 fixed tasks it is 44 cells and about 59 calls; correct the table there if T-009 is not started, and leave the ceiling as it is.

## Part C: the prelude and the table of cases (T-004, `spec/cases`)

`spec/cases` is proposed and not accepted; its rows are accepted by the creator. This part prepares the rows and the `open` lines; point 4 below asks for them.

1. **The donor columns were written from memory; now they were run** ([round 8](../../research/claude/round-8.md), MEASURED, six toolchains). Correct the six cells the round lists; mark the columns as run, with the versions and the script; cite Java's `Double.equals` as the precedent for `same`.
2. **`trim`**: no file lists the 25 `White_Space` code points it is said to use. List them, and add rows for U+0085 and U+001C, where the targets' own `trim` disagree.
3. **The order of floats** is not IEEE 754 `totalOrder`. Add a row with the NaN of `0.0 / 0.0` beside `sort` and `max`, and the note for a translator: every NaN is made one value before comparing, and `total_cmp` is not called on the value. (That the order differs between processors is INFERRED in the round, not run.)
4. **Rows**: `split("a,", ",")`; `to_str` at each end of its positional range; a string order above U+FFFF, which UTF-16 order gets wrong and the current rows do not catch.
5. **Entries a habit reads another way** ([round 10](../../research/claude/round-10.md)), each an `open` line in T-004's data file and a row:
   - `sort_desc`: equal keys keep their input order. The row uses tied names against alphabetical order, as the correction asks: `sort_desc([("c", 1), ("b", 2), ("a", 1)], .1) == [("b", 2), ("c", 1), ("a", 1)]`;
   - `uniq` and `uniq_by` keep the first occurrence;
   - `group_by` groups every element of a key, not runs; its type already says so, so a row and no `open` line.
6. **`divmod`: decided by the creator**, `Nat` only for now; the floor pair is the option if it is later opened to negative numbers. This goes into T-004's entry and replaces the sentence there that `divmod` "says in its entry which pair it returns".
7. **The order of evaluation** ([round 9](../../research/claude/round-9.md)): a new section of cases for TRAMA-02 §4.4, with the two places where a translator written the natural way breaks it in silence, a lazy `take` and a sort key computed more than once, and the count of iterations of the round's case B3b. "A key is called once per element" needs a counter and may belong in the translator's own tests; say which was chosen.

## Part D: sentences of the specification that the rounds show to be wrong or silent

Each is one sentence, and each is the creator's to accept (point 5 below).

1. **TRAMA-02 §7.1, class C**: a top-k rewrite is said to be "checked by the laws". On `shop.top`, three readings of the sort change 999, 864 and 337 of 2,000 results and pass all four laws (round 10). Proposed: "checked by the behaviour comparison of ADR-0012", with a tie at the cut as an input of the conformance corpus.
2. **TRAMA-02 §6**, on generated values: with uniform generation the behaviour comparison sees none of those changes in 200 seeds; with values that start small it sees all within 68 inputs ([round 11](../../research/claude/round-11.md)). Proposed, as a property and not a mechanism: two generated values of one type are equal often enough that a change visible only on equal values is found within the budget.
3. **A self-test of the generator** in the conformance corpus (ADR-0016): a `uniq` pair and a `shop.top` tie pair must be told apart within the budget. It is what checks the sentence above.
4. **ADR-0019**: carry into the record the two answers its own review record already gives (a pair from the value call; no second updated argument), which rounds 3 and 4 found the ADR still lacks.

## Part E: for the design of the tool surface (T-006, ADR-0020)

Data to be found by whoever designs the surface. Nothing is decided here.

1. **A card with its laws written out is not shorter than the definition** ([round 12](../../research/claude/round-12.md), MEASURED over 382 TRAMA definitions): `shop.top`'s card is 158 tokens against a target of 60 to 80, and such cards cost 12% more tokens than the definitions. With the laws listed by name they save 48%. The judgement's correction is kept: against a reader who needs the laws, the fair baseline is the definition plus its laws.
2. **The ablation of the card runs its laws arm twice**, names and verbatim, each against both baselines. This is the measurement; listing laws by name, and showing the definition when the card is no shorter, wait on it. TRAMA-00 and ADR-0020 describe the card as showing "its laws as written", so the outcome changes the creator's description.
3. **Changes land where the lines are** ([round 6](../../research/claude/round-6.md), five projects): half the functions have 8 lines or fewer and 16% of the changes land in them. The condition written in review for when `replace` is needed ("definitions average under 8 lines") counts the wrong thing. Proposed: measure the length of the definitions that change, weighted by change, in tasks that edit existing code; state any threshold in tokens, not in lines of Python.
4. If T-006 is not started, these go into its file under "What exists today"; if it is done, into annex J's last section as evidence that arrived after it.

## Part F: parked, with the place each comes back

| Idea | Round | Comes back when |
|---|---|---|
| Declarations of outside crates generated from rustdoc and checked by a rustc shim; refuse one whose result is a mutable borrow; generics by instantiation; an owned record for a type with only getters | 3 | ADR-0021 is opened (stage 2). The rule on the mutable borrow goes into that record as its first line |
| Stop generation at the first unrecoverable syntax error and repair from the prefix | 1 | T-010 has answers written with the reference: measure the share of text after the first error there. Check first whether cancelling a stream stops what is counted |
| `opt ?? default` beside `expr else fallback`; a type on a local binding (`var x: [T] = []`); no leading `\|` for a single variant with a payload | 2 | T-011: three candidates with their counts, for the sheets of the constructs concerned |
| What a Go target must do for §4.4 | 9 | a second target is chosen |
| Three added vectors of the pilot kit | 5 | the kit is next used |

For this task, "parked" means one line in the document named, pointing at the round. Nothing else.

## Not carried, and why

- What was already in the repository before the research: the validation counts nine of fifty-four ideas, among them tokens per solved task, the time model, the tolerant reader, and the repair cost of integer `/`.
- A soft limit on the size of a definition (round 1): no argument for any threshold.
- The forms on which round 2's samples agreed with TRAMA: the brief used TRAMA's own words (`catch`, `law`, `Some`), so those rows measure whether the model kept the brief.
- Any percentage of mutants killed.

## Needs the creator

1. **Part A**: yes to the three forms becoming errors, as one change; and for `\r`, whether it joins the list of escapes (proposal: yes, since `spec/cases` already writes it and every donor has it).
2. **Part A, timing**: before T-002's lexer if it is not started; otherwise as a correction to it, together with T-012.
3. **Part B**: may a task carry added vectors in a separate file (proposal: yes, each with its reason, reported apart from the source's), or is a task with a gap passed over?
4. **Part C**: yes to the rows and `open` lines as listed. A yes to the list is enough; any single row can be refused.
5. **Part D**: yes to the four sentences, or his wording.
6. **Rule (3) of `spec/cases` against the parsers** (round 8): keep the stated grammar and refuse `"+5"`, `".5"` and `"5."`, which every donor accepts, or accept them. Either keeps the round-trip law. Proposal: keep the grammar; a narrow rule is easier to state and to translate.
7. **A third, small set for the update form** (part B, point 3): the five state exercises of round 4, read apart from the fixed and held-back sets. Proposal: yes, when T-010 is built, since ADR-0019 is a working assumption that only this can test; it adds about thirty cells per language.

**Answered by the creator:**
1. Yes to the three forms becoming errors, as one change. `\r` joins the list of escapes.
2. Together with T-012, before T-002's lexer, so that the lexer is written once. T-012's file says so.
3. Yes: added vectors in a separate file, each with its reason, reported apart from the source's. Two conditions go with the yes:
   - **A vector is added only where the task's statement decides the answer.** Where the statement is silent, nothing is invented: the edge is recorded as open, and no vector uses it.
   - **It is done before the first run of T-009.** If the vectors changed after that run, the baseline of Python and Rust would have been measured against a different ruler.
4. Yes to the rows and `open` lines of part C as listed.
   - **His condition**: the pull request lists every row and every `open` line it wrote, each on its own, so that any one can be refused later without stopping the work.
   - Point 6 of part C (`divmod`) was written into T-004 when his answers were recorded.
5. Yes to the four sentences of part D as written. The same condition applies: the pull request lists each sentence it wrote, each on its own.
6. Keep the stated grammar, and refuse `"+5"`, `".5"` and `"5."`.
7. Yes to the third set, **in the TRAMA arm only**: five exercises, two samples, ten cells. Python and Rust are not run again; round 4's 30 programs are their side. The reasons and how it is read are in [T-010](T-010-the-trama-arm.md), "The creator's answers".

## Choices made here, and why

- **One task for all of it.** The proposals are small and many, and their value is in not being forgotten. Twenty edits scattered over tasks in motion would be hard to review and easy to lose; one file is a checklist a person can tick.
- **Organised by where an idea takes effect, not by round.** A round is how the idea was found. The session that builds the prelude needs "what changes in the prelude", in one place.
- **Probes first, changes after a yes.** A probe records that the grammar reads a form with another meaning and changes nothing; it is safe now and it keeps the evidence in the checks.
- **Later-stage ideas get a line, not a design.** Stage 2 and stage 4 questions answered now would be design ahead of results, which the creator ruled out. A pointer costs nothing and is enough to find the round again.
- **The judgement's corrections win over the rounds' first text.** The research and its judgement were both done by the same model, and three rounds drew their samples from that model too. The judgement found real errors; where it corrected a number or a row, the corrected one is carried.

## Out of scope

- New research, or rerunning the rounds.
- Accepting `spec/cases` as a whole.
- The spelling of any construct: T-011, T-014, T-015.
- Editing anything under `research/claude`, except its table of statuses, which this task updates for every idea it carried or parked.

## Steps

1. Read the state of T-002, T-003, T-004, T-006, T-008, T-009, T-010, T-011 and T-012: merged, open, or untouched.
2. Add the three probes (part A, step 1). Run the checks; the count of probes changes and is corrected where it is quoted.
3. Put the points to the creator; write his answers into this file.
4. Parts A to D, each by the rule for every part.
5. Parts E and F.
6. Update the status column of `research/claude/README.md`.
7. Run every check.

## Done when

- Each row of the table of ideas in `research/claude/README.md` that this file names has a status that says where it went: a task, a document and section, parked with its place, or refused by the creator.
- The three forms of part A have a probe each; with the creator's yes, `tools/check_examples.py` refuses them with a message that names what was meant, and the Rust lexer agrees if it exists.
- `check_tasks.py --mutants` exists, its survivors for the fixed set are listed in the pull request, and the answer on added vectors is written into `docs/eval/tasks/README.md`.
- docs/eval and T-010 say that the two sets are not evidence about the update form.
- The corrected cells of `spec/cases` cite the versions they were run with.
- No file of a task that was in progress was changed; the report lists what was left for after its merge.
- The checks pass.

## Risks

- **A session is halfway through a task this one touches** and no branch shows it. Ask the creator which tasks are in hand before step 4; it is the one thing that cannot be read from the repository.
- **A proposal no longer fits** because the task it touches chose something else on the way. Record the difference and leave the task's choice.
- **Part A lands after the lexer and after T-012**, in three separate changes to the grammar. That is the "one gap at a time" the rules forbid: fold it into whichever of the two is still open, or make it one change of its own.

## Report

The pull request says: for each part, what was changed and where; what was left for later and why; the creator's answers; the probes added and the new counts; the checks run.
