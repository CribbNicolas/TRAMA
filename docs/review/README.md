# The review

The specification is being refined in rounds before anything is implemented. This folder is the whole record of that, so that the project can be picked up from the repository alone.

## How a round works

- Five fresh reviewers read a copy of the repository without its Git history, its credits or this folder, so that none of them knows what an earlier one said: four judges, each with a different lens, and a devil's advocate.
- Each must research, question every choice (by fit, never by habit), and report a verdict, six scores out of ten, findings with evidence, improvements, cuts and what it did not check.
- After a round every finding is triaged, the accepted ones are applied, the checks are run, and the next round starts from the new text.
- The rounds stop when one produces no blocker and at most two accepted major findings, and never before the sixth.

## What is here

| File | What it holds |
|---|---|
| [IDEAS.md](IDEAS.md) | Every idea a round produced, where it came from and what became of it. Nothing is deleted from it |
| [`_records/LEDGER.md`](_records/LEDGER.md) | The triage of each round as it was written |
| [`_records/brief-common.md`](_records/brief-common.md) | The brief every reviewer receives |
| `_records/round-N/lenses.md` | The lens given to each reviewer of that round |
| `_records/round-N/J1.md` … `DA.md` | The reports, unedited |
| `_records/round-N/work/` | What the reviewers built to test their claims: parsers' inputs, prototypes, simulations, programs in several languages |

The records are raw. They quote section numbers and file names of the day they were written, and they are skipped by the repository's checks.

## The rounds so far

| Round | Lenses | Verdicts | Soundness | Fit | Evidence | Feasibility | Clarity | Novelty |
|---|---|---|---|---|---|---|---|---|
| 1 | semantics; agent experience and tokens; security; implementation and evaluation; devil's advocate | 4 yes after changes, 1 no | 5.4 | 4.8 | 6.0 | 4.2 | 6.2 | 6.0 |
| 2 | first author; types and effects; the experiment; red team; "a subset of a known language wins" | 5 yes after changes | 5.8 | 5.2 | 5.6 | 5.0 | 5.8 | 5.8 |
| 3 | builds a slice of the core; held writes as an operator; the human reviewer over a year; the cost model; "too large to test" | 4 yes after changes, 1 no | 5.2 | 4.8 | 5.8 | 4.8 | 5.2 | 5.4 |
| 4 | translation by hand; the pillars measured on itself; what models improve at; the experiment for the pillars; "the language already exists" | 4 yes after changes, 1 no | 6.0 | 4.6 | 5.4 | 6.0 | 5.6 | 4.8 |
| 5 | preparing and piloting the census; "does this language already exist", at the sources; the semantics a translator needs; a new session starting from the repository alone; "no language can meet the second pillar" | in progress | | | | | | |

## What the rounds changed, in one line each

1. The thesis became something that can fail; the first stages were cut down; a threat model was written.
2. The security design moved to holding writes; the type and effect rules were written out; the experiment got a workable rule.
3. The creator set three pillars and the scope (a language, nothing more). The plan became one notation translated to a fast existing language, tested on programs first; the design of a host was parked.
4. The prior was written down and it is against the second pillar on small tasks: models already write Rust well and cheaply. The census became the first test, with a stop rule and existing languages as rivals. In-place update and ownership decided at translation were proposed; a hand translation to Rust and C measured what translation costs; the rule of the experiment was made able to decide.

## What the measurements made in review say so far

| Measured by a reviewer | Result | Where |
|---|---|---|
| First attempts from the reference alone, 24 scripts | 20 parse; 3 use only names that exist | round-2/J1 |
| A slice of a typed core with two front ends | Buildable; a Python subset over TRAMA's meanings is a dialect | round-3/J1 |
| A cost model of a run | The spelling of a line moves about 1% of the cost of a script; one failed attempt 12 to 36% | round-3/J4 |
| Sixteen tasks in TRAMA, Python and Rust, first attempts | 2,613, 2,075 and 3,249 tokens; Python and Rust 16 of 16 correct, TRAMA 10 clearly, 4 unclear, 2 wrong | round-4/J2 |
| Four examples translated by hand to Rust and C | Same values in both; 0.8 to 1.2 times direct code for loops and kernels with analysis, 1.8 for pipelines over records, about 6,000 with naive counting | round-4/J1 |
| The decision rule, simulated | A true ratio of 0.65 is recognised 24% of the time by a ratio of totals and 94% by a paired ratio, at 100 tasks | round-4/J4 |

None of these ran TRAMA: nothing executes it yet.
