# Round 6: what does it cost to send a whole definition for a small change?

TRAMA changes a program one whole definition at a time ([ADR-0001](../../spec/adr/0001-canonical-text-and-derived-graph.md) decision 6, [ADR-0020](../../spec/adr/0020-a-code-first-tool-surface.md) decision 4, [TRAMA-03](../../spec/TRAMA-03-MCP-Surface.md) §3.2: "there are no edits to parts of one"). [ADR-0012](../../spec/adr/0012-rewrites-and-behaviour-reports.md) decision 4 adds a `replace` of a piece of one definition for stage 2, keeps the whole definition as the default, and leaves one number open: "the reference says from which length a replace pays, and that number comes from the evaluation". Round 1 of review asked for `replace` in stage 1 and named the condition that would change its mind: "definitions in the evaluation average under 8 lines" (`docs/review/_records/round-1/J2.md`, F5). Output tokens are the slow ones (pillar 1), so the question is worth a number before stage 1 is built.

**This is not a new idea.** It is data for that open number. I searched TRAMA-01 §12, the census probes and docs/eval before starting: none of them measures the length of a definition or the cost of resending one.

**Short answer: for a function of 8 lines or fewer, sending it whole costs a few more tokens than an exact search and replace; above 16 lines it costs about twice as many or more, and the changes land mostly in long functions.** Over 3,075 changes to Python functions in five projects, the whole function was never cheaper on the median, and scoping the search text to one definition, as ADR-0012 already does, makes a non-unique match about five times rarer than scoping it to the file.

## Method and limits

- **Changes.** The 400 most recent commits touching Python in five projects (requests, flask, click, attrs, httpx; commits and licences in [data/round-6](data/round-6/README.md)). For each commit with one parent and each modified file that parses before and after, [r6_edits.py](tools/r6_edits.py) splits the change into hunks of lines and assigns each hunk to the innermost function (with its decorators) that holds it in both versions. Changes outside any function (imports, module or class level) and functions new in the commit are counted apart, not compared. Commits that change more than 10 functions (reformatting, renames) are left out: 5,599 function changes in 146 commits.
- **What is compared, per change of one function in one commit.** *Whole*: the function as it is after the commit, the text a whole-definition edit sends. *Search and replace*: for each hunk, the old text and the new text, widened by lines of context until the old text occurs exactly once in the old file, as an exact `str_replace` needs; a pure insertion gets one line of context as its anchor. *Scoped*: the same, but the old text need only be unique inside the old version of that function, as ADR-0012 decision 4 scopes it. *Without docstrings*: the whole function with its docstring removed ([r6_nodoc.py](tools/r6_nodoc.py)), since TRAMA may keep documentation out of the text an edit resends. Tokens: `o200k_base` ([r6_tok.mjs](tools/r6_tok.mjs)); summary by [r6_summary.py](tools/r6_summary.py).
- **Limits.**
  - These are commits by people, not edits by agents. An agent may make one call per hunk or one per function, and misses its anchor sometimes. The miss rate of agents was to come from T-007's trajectories, but the host that serves them is not reachable from this session, so it is not measured here.
  - Python, not TRAMA. The lines of a Python function include blank lines and docstrings; a TRAMA definition has neither in the same way.
  - The cost counted is output tokens of the edit only. A miss also costs a round trip (reasoning, a turn and the context resent), which is where whole definitions gain.

## Results (MEASURED, `o200k_base`)

Pooled over the five projects ([summary.txt](data/round-6/summary.txt)): 3,075 changes to functions in 1,270 commits.

| Function length (lines, after the change) | Changes | Whole costs no more than search and replace | Median whole ÷ search and replace | Median extra tokens of whole |
|---|---|---|---|---|
| 1 to 8 | 488 | 193 | 1.23 | 7 |
| 9 to 16 | 627 | 133 | 1.97 | 45 |
| 17 to 32 | 792 | 101 | 2.64 | 106 |
| 33 or more | 1,168 | 64 | 7.15 | 362 |
| all | 3,075 | 491 | 2.73 | |

- **Sizes.** The functions that changed have a median of 24 lines (quartiles 12 and 47) and 188 tokens; the search and replace edits a median of 56 tokens.
- **Without docstrings** the median ratio is 2.14 instead of 2.73, and the whole function costs no more in 731 changes instead of 491.
- **Each project alone** gives a median ratio between 2.0 and 4.0 (summary.txt), and in all five the ratio grows with each length class.
- **The cut at 10 functions per commit does not decide the result.** Keeping only commits that change one function: median ratio 4.60 (635 changes); keeping every commit: 2.14 (8,674 changes).
- **Uniqueness of the old text.** Of 4,085 hunks that replace or remove text, the changed lines alone occur more than once in the file in 617 and more than once in their own function in 113. Scoping the search text to one definition cuts search-and-replace tokens by 14% in total.
- **TRAMA definitions written so far.** In the 16 programs of review round 4 (R4-J2), 23 functions have a median of 9 lines (quartiles 5 and 16, largest 32), and 12 of them have more than 8. The seven samples in `docs/research/data/tokens/samples` have 9 functions with a median of 6 lines. All are small tasks.

## Findings

**1. The length from which `replace` pays sits between 8 and 16 lines, and changes fall mostly above it.** Below 8 lines a whole definition costs a median 7 tokens more than a search and replace: less than any miss would cost, so the whole definition is the better default there, as ADR-0012 says. From 9 to 16 lines it costs about twice the tokens, and above 16 lines from two and a half to seven times. Only 488 of 3,075 changes were to functions of 8 lines or fewer. These were human commits on Python. They support J2 F5's condition, and they say on which side of it a repository falls: changes concentrate in long definitions, because long definitions are where most of the code is. (MEASURED ratios; INFERRED for TRAMA, whose definitions on real repositories are not known.)

**2. The size that matters is the size of what gets changed, and small tasks cannot show it.** The TRAMA functions written so far have a median of 6 to 9 lines, under the threshold. But they come from small tasks written from scratch, and a census or a stage-1 evaluation on small tasks would read "definitions are short, whole definitions are fine", the same trap round 4 found for the update form: the shape that costs only appears in a repository. Weighted by change, the Python functions in this round have a median of 24 lines against R4-J2's 9, though the two are counted differently (blank lines and docstrings count in Python). (MEASURED sizes; INFERRED consequence.)

**3. Scoping the search text to one definition is the right choice, and it is worth more than it looks.** ADR-0012 decision 4 already says `old` must occur once in one definition. On these changes, the old lines alone were ambiguous in the file 617 times and in their own function 113 times: the scope removes about four out of five of the cases where an exact match fails for being found twice, before any model error. It also needs less context, 14% fewer tokens in total. (MEASURED.)

**4. Where a miss costs a round trip, the inequality can be stated with these numbers.** ADR-0012's rule of thumb (annex G, "replace edit: adapt") is that `replace` wins when the output tokens it saves exceed the miss rate times the cost of a round trip. With the medians above, a function of 9 to 16 lines saves 45 tokens per change, so `replace` wins unless the miss rate times the output cost of a retry exceeds 45: with a retry costing 500 output tokens (an assumption, for reasoning and a resent edit), a miss rate above about 9%. For 17 to 32 lines the break-even rises to about 21%, above 33 lines to about 72%. The one rate this round has, ambiguity of the changed lines inside their own function (113 of 4,085 hunks, before any model error), is far below all three; what agents add to it is the open question below. (INFERRED; the cost of a retry is assumed, not measured.)

**5. A record says something the ADR no longer does.** The review ledger lists, as accepted, "rewrite/replace move to stage 1b (J2 F5)" (`docs/review/_records/LEDGER.md`, line 54). ADR-0012 decision 6 puts them in stage 2, and TRAMA-00's "Still open" places ADR-0010 to ADR-0012 in stage 2 and later. The ADR is the text that decides, so it is probably the later word; the ledger line reads as if `replace` were planned for stage 1. (VERIFIED, both texts read.)

## Proposals

| Proposal | For | Status |
|---|---|---|
| Put the threshold in the reference as data: a whole definition under about 8 lines, `replace` above about 16; between the two, either | ADR-0012 decision 4 (the number it leaves to the evaluation) | candidate |
| Bring `replace`, scoped to one definition as decided, into stage 1 if stage 1 is measured on repositories; keep it in stage 2 if stage 1 is small tasks only | ADR-0012 decision 6; J2 F5 | candidate |
| Measure the length of the definitions that get changed, weighted by change, in whatever repository-shaped tasks stage 1 uses, before deciding the above | docs/eval; T-008 | candidate |
| Measure the miss rate of agents' exact edits, per scaffold, from T-007's trajectories, which this round could not reach | ADR-0012 decision 4 | open question |
| Note in the ledger, or in ADR-0012, that J2 F5's move to stage 1b was superseded by decision 6 | docs/review/_records/LEDGER.md | candidate |

## Reproducing

See [data/round-6](data/round-6/README.md): one clone and three commands per project, then the summary over all five. The TRAMA sizes come from splitting each `.trama` file at lines that start with `fn`, `type`, `law` or `tool` and counting non-blank lines.

## Correction (after review)

The [first judgement of this round](validation/round-6.md) found one sentence wrong: finding 5 said the stages were renamed after round 1 and that 1a and 1b no longer exist. The records of rounds 2 and 3 still use 1a and 1b, so that sentence is gone from finding 5. The finding stands on the texts themselves: ADR-0012 decision 6 says stage 2 and the ledger line says 1b. The judgement also drops the proposal to note this in the ledger (the ledger is the raw record of review, not a text to correct), and expresses the threshold of finding 3 in tokens of the changed definition: about 64 and 128 tokens, with the extra cost of a whole definition over a search and replace growing from a median of 5 tokens up to 64 to 42 between 65 and 128. It is a prior for the evaluation of ADR-0012, not a measure of TRAMA.
