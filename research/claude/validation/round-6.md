# Round 6, judged

[Round 6](../round-6.md): what does it cost to send a whole definition for a small change?

**In short: the measurement reproduces byte for byte and holds up under the checks I added; its most useful result is one it states only in passing.** Changes fall where the lines of code are, not where the definitions are: in these five projects half the functions have 8 lines or fewer, but only 16% of the changes land in them. So the flip condition review round 1 wrote for `replace` ("definitions in the evaluation average under 8 lines", J2 F5) counts the wrong thing, and a census that counts definitions would read "short, whole definitions are fine" on a repository where they are not.

The round says plainly that it is not a new idea but data for the number ADR-0012 decision 4 leaves open. That is accurate, and it is the right way to present it.

## What was rerun

- The whole pipeline on all five projects at the pinned commits (`r6_edits.py`, `r6_nodoc.py`, `r6_tok.mjs`, `r6_summary.py 10`): the output is identical to the committed [summary.txt](../data/round-6/summary.txt), and the skipped counts match [skipped.txt](../data/round-6/skipped.txt).
- **A cost per call.** The round counts only the text of each edit. An agent pays a few tokens per call (tool name, path, field names), and a change of several hunks may take several calls. Adding 15 or 30 tokens per call (one call for the whole definition, one per hunk for search and replace) moves the median extra cost of the whole definition by at most 15 tokens in any length class: 7 to 6 tokens for 1 to 8 lines, 45 to 39 for 9 to 16. The result does not depend on it.
- **Nearby hunks merged.** `difflib` splits a change into small hunks that a person or an agent would often send as one edit, and the context added to each can overlap. Merging hunks separated by 3 unchanged lines or fewer (a one-line variant of `r6_edits.py`, not committed) leaves the table almost the same: medians of 13, 46, 106 and 359 extra tokens by length class, against 7, 45, 106 and 362.
- **The comparison ADR-0012 decided.** The round's table compares the whole definition with a search text made unique in the whole file. ADR-0012 decision 4 makes it unique in one definition, which is cheaper. Against that, the whole definition costs a median 14, 53, 121 and 378 extra tokens by length class (ratios 1.45, 2.39, 3.35, 8.28). The round's table is the conservative one, in the whole definition's favour.
- **Where the code is.** I counted every function in the five projects at the pinned commits (6,398, median 8 lines): 52% have 8 lines or fewer, but they hold 16% of the lines in functions. The shares of lines by length class (16%, 22%, 27%, 35%) match the shares of changes (16%, 20%, 26%, 38%). The round's sentence "changes concentrate in long definitions, because long definitions are where most of the code is" is right, and this is the measurement behind it.
- **TRAMA's definitions in tokens.** The 23 functions of review round 4 (R4-J2) have a median of 9 lines, as the round says, and 95 tokens (10 of 23 at 64 tokens or fewer, 7 above 128), at 9.4 tokens a line against Python's 8.2.
- **The texts cited.** ADR-0012 decisions 4 and 6, J2 F5's flip condition, the ledger's line 54 and TRAMA-00's "Still open" row 6 say what the round says they do. One detail is off: stage 1b was not renamed "after round 1"; the records of rounds 2 and 3 still use 1a and 1b. That does not change the finding.

## Limits that stay

- **Lines do not carry over from Python to TRAMA; tokens do, roughly.** By the length of the whole definition in tokens, the same data gives medians of 5 extra tokens up to 64 tokens, 42 from 65 to 128, 106 from 129 to 256 and 369 above. A threshold in tokens can be read directly against a TRAMA definition; one in lines cannot, since blank lines, docstrings and line breaks differ.
- **Test functions are included.** The projects' test suites are part of the data, and tests are changed in their own way. It is unlikely to move the medians much, but the round could say so.
- **People's commits, not agents' edits**, as the round says. An agent rewriting code it wrote a minute ago may change more of a definition at once.

## Ideas

### Measure the length of the definitions that get changed, weighted by change, before deciding when `replace` comes: advance

- **New?** Yes. Nothing in docs/eval, the census or T-008 measures it, and J2 F5's flip condition measures the length of definitions, not of changed ones.
- **Evidence.** Reproduced, and confirmed by the count of all functions above: weighted by definition the median is 8 lines, weighted by change it is 24.
- **Worth.** It decides on which side of J2 F5's condition TRAMA falls, at the cost of one count in whatever repository-shaped tasks stage 1 uses. It also corrects the condition itself.
- **To advance.** One line in docs/eval (or T-008) asking for the length of changed definitions, weighted by change, in the tasks that edit existing code; and the creator replacing "definitions average under 8 lines" with that measure.

### Bring `replace`, scoped to one definition, into stage 1 if stage 1 is measured on repositories: refine

- **New?** No: it is J2 F5's request, which the ledger accepted and ADR-0012 decision 6 later placed in stage 2. The round adds data and a condition.
- **Evidence.** Sound for Python repositories; the comparison ADR-0012 decided makes the case slightly stronger than the round's table.
- **To advance.** It hangs on a decision that is the creator's: whether stage 1 includes tasks that change existing code of some size. State it as that question, with this round's numbers and the advanced idea above as the check that would settle it. ADR-0012 is proposed, so changing its order is his call.

### Put the threshold in the reference: whole definition under about 8 lines, `replace` above about 16: refine

- **Evidence.** The numbers are right for Python written by people.
- **Correction.** ADR-0012 decision 4 says the number "comes from the evaluation", that is, from agents writing TRAMA. These numbers are a prior for that evaluation, not the number. They are also better stated in tokens (about 64 and 128 tokens of the definition), which is the unit that carries over to TRAMA.
- **To advance.** Carry the prior in tokens into the evaluation plan as the expected result, and let the evaluation set the reference's number.

### Measure agents' miss rate on exact edits from T-007's trajectories: refine

- **New?** It is the other half of ADR-0012's rule of thumb (annex G, "replace edit: adapt"), which the round puts into numbers.
- **Correction.** ADR-0012 decision 4 compares `old` as a sequence of tokens, "so spacing and line breaks cannot cause a miss". A miss rate measured on agents' `str_replace` calls in Python counts misses of whitespace that TRAMA's `replace` cannot have, so it is an upper bound. The measurement should count misses by cause (not found because of whitespace, not found otherwise, found twice) and use only the last two.
- **To advance.** When T-007's trajectories are reachable, count the failed exact edits per scaffold by those causes. The round's break-even (about 9%, 21% and 72% for a retry of 500 output tokens) then gives the comparison directly.

### Note in the ledger, or in ADR-0012, that J2 F5's move to stage 1b was superseded: drop

- [docs/review/README.md](../../../docs/review/README.md) already says the ledger is "the triage of each round as it was written" and that the records "quote section numbers and file names of the day they were written". TRAMA-00's "Still open" places ADR-0010 to ADR-0012 in stage 2, which is the current word. Editing a raw record would break the rule that keeps them raw, and a note in ADR-0012 would repeat what TRAMA-00 says.

## Summary

| Idea | Verdict |
|---|---|
| Measure the length of changed definitions, weighted by change | advance |
| `replace` in stage 1 if stage 1 runs on repositories | refine |
| The threshold in the reference | refine |
| Agents' miss rate from T-007 | refine |
| A note on the ledger's line 54 | drop |
