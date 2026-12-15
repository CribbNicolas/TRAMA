# TRAMA: start here

This file is the entry point for any agent or person who opens the repository. It is short on purpose; everything else is read when a task needs it.

## What this is

A typed language whose programs are written by AI agents and reviewed by people, translated to an existing fast language. It is a language: no host, no platform, no agent framework.

It is judged against **three pillars** set by the creator ([TRAMA-00](spec/TRAMA-00-Principles-and-Scope.md)): a model reaches a solution in less of its own time writing TRAMA than writing an existing language (thinking and writing; translating and compiling do not count); significantly fewer tokens, in and out; and the code that results is fast and of a high standard.

## Where it stands

- **Stage 0, specification. Nothing executes TRAMA yet.** There is a grammar with a parser that checks every example, semantics, proposed decisions, research with sources, and five rounds of blind review.
- **Accepted by the creator: nothing yet.** Every record is `proposed`, `open` or `parked`.
- **The thesis is unproven, and what has been measured is against the second pillar on small tasks.** Models already write Rust well and cheaply there; TRAMA's text is shorter than Rust on programs with pipelines and laws and longer on arithmetic at the edges. This is known. Do not soften it and do not argue it away: measure.
- **Next: stage 0.5, the census** ([docs/eval](docs/eval/README.md), [docs/eval/census](docs/eval/census/README.md)).

## What success, failure and stopping mean

| | Rule | Where |
|---|---|---|
| The goal | The pillars are met against a fast language written by the same model, for two of three vendors | docs/eval, "The decision rule" |
| Keep going | Tokens not above the baseline and success within 5 points | same |
| Stop | 1.3 times the tokens, or 10 points lower; or a second result between the two. Stopping means reviewing the foundations, not giving up | same |
| The numbers | Several thresholds are proposals that wait for the creator | TRAMA-00, "Decisions" |

## What needs the creator

The table of [TRAMA-00, "Decisions the creator has to make"](spec/TRAMA-00-Principles-and-Scope.md) lists thirteen decisions, what each blocks and what review proposes. Ask before changing an ADR, a pillar, a threshold, the grammar (frozen until the census has run; TRAMA-01 §12 lists the gaps, do not fix them one by one), or the census protocol after its first run.

## What you may do without asking

- Build what the census needs under `tools/` and `docs/eval/census/`: a parser that builds a tree, the pass over names, the evaluator that judges census answers, the table of cases, the runner, the analysis script.
- Fix a contradiction between two documents when one of them is plainly stale; say which in the commit.
- Research, with sources fetched and tagged as the annexes do.
- Add to [docs/review/IDEAS.md](docs/review/IDEAS.md) or change a status there. Never delete a line.

## Do next

1. Run the checks below. All pass today.
2. Read [docs/eval/census/README.md](docs/eval/census/README.md): what exists (a pilot kit from review) and the seven things that do not.
3. Go through [docs/before-implementation.md](docs/before-implementation.md) with the creator: the agenda of what has to be settled before an implementation plan is written. The census cannot be run without decisions 1 and 2 of TRAMA-00; the evaluator cannot be finished without 8.
4. Meanwhile, build the tree-building parser and the names pass with tests, starting from the prototype in the kit.

## Rules

- **The specification comes first.** A change to grammar, semantics or tools starts in `spec/`; if it changes a decision, in an ADR. A change of grammar changes TRAMA-01, `tools/check_examples.py` and the examples together.
- **Every example parses.** Blocks tagged `trama` and every `.trama` file go through `tools/check_examples.py`; blocks tagged `trama-invalid` must fail. `spec/examples` is canonical text.
- **Proposed records are not written into the v0.1 texts.** ADR-0009 to ADR-0019 each list the changes they would make; TRAMA-01 to TRAMA-03, the tool definitions and the skill wait for acceptance.
- **Evidence is tagged.** VERIFIED (source fetched, URL given), MEASURED (by a script in `tools/`) or INFERRED. A number from a paper is read at its source before it enters an ADR. A count of tokens names its tokenizer.
- **Other people's work is credited**: in the annex that uses it and in [ACKNOWLEDGEMENTS.md](ACKNOWLEDGEMENTS.md) when a decision rests on it. Paraphrase; one short quotation per source at most.
- **Safety is a floor**: no ambient effects, every effect visible in a type, bounded execution, the same result from the same inputs.
- **Model-facing texts have budgets**, enforced by `tools/check_repo.py`. Skills are edited in `.agents/skills/` and copied to `.claude/skills/`.
- **English everywhere.** Diagnostics have a stable code, a position, what was found and expected, and a fix when one exists.
- **History lives in Git.** No dated logs in documents.
- **Choose by fit, never by habit**, and say what you ran before you claim it works.

## Checks

```sh
python3 tools/check_examples.py      # every example parses
python3 tools/check_repo.py          # links, budgets, mirrored skills (needs: pip install jsonschema)
python3 tools/check_sections.py      # every "§n" reference exists
python3 tools/run_probes.py          # forms from other languages against the parser
```

Token counts: `node tools/count_tokens.mjs` and `node tools/measure_tokens.mjs` (need `npm install` of the tokenizer packages they import).

## Read on demand

| To do this | Read |
|---|---|
| Write or read TRAMA | the skill `trama-syntax` (`.agents/skills`) |
| Work on the census or the evaluation | [docs/eval/README.md](docs/eval/README.md) |
| Touch the grammar, the names pass or the evaluator | TRAMA-01; TRAMA-02 §1 to §4; `spec/cases` |
| Build stage 1 | ADR-0018, ADR-0008, ADR-0019 |
| Understand why something was proposed | its ADR, then the annex sections it names |
| See what review found and every idea it produced | [docs/review](docs/review/README.md) |
| Not needed before stage 2 | TRAMA-03, TRAMA-04, ADR-0009 to ADR-0017, most annexes |
