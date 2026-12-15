# TRAMA: start here

Proposed text for AGENTS.md, which every harness loads by itself. Two pages; everything else is read on demand.

## What this is

A typed language for programs that models write and people review, translated to an existing fast language. It is a language: no host, no platform, no agent framework.

## Where it stands

- **Stage 0, specification. Nothing is implemented.**
- **Accepted by the creator: nothing yet.** Every ADR is `proposed`, `open` or `parked`.
- **Next: stage 0.5, the census** (docs/eval/README.md, "Stage 0.5"). It may start: see "What you may do".
- The thesis is unproven and the measurements so far are against it on small tasks. That is known; do not soften it and do not argue it away.

## What success, failure and stopping mean

| | Rule | Where |
|---|---|---|
| Goal | For two of three vendors, against the stronger fast baseline: tokens below 0.8, fewer calls, success within 5 points, speed within 1.25 | docs/eval, "The decision rule" |
| Keep going | Token ratio at most 1.0 and success within 5 points | same |
| Stop | Ratio at least 1.3 or success 10 points lower; or a second result between the two | same |
| First gate | The census: see its protocol | docs/eval/census/protocol.json |
| The project ends | After two reviews of the foundations that are each followed by a failed gate, the results and the advice are published and work stops | TRAMA-00 |

## What you may do without asking

- Anything under `tools/` and `docs/eval/census/` that the census protocol names.
- Fix a contradiction between two documents when one of them is plainly stale; say which in the commit.
- Research, with sources fetched and marked as the annexes do.

## What needs the creator

A change to any ADR, to the grammar (frozen until the census has run; TRAMA-01 §12 lists the gaps, do not fix them one by one), to a threshold, or to the protocol after its first run. The decisions that are waiting, and what each blocks:

| Decision | Blocks |
|---|---|
| The census protocol, its budget and its models | stage 0.5 |
| T2004 scope, locals named like the prelude | the names pass |
| ADR-0018 (translate) and ADR-0008 (to what, written in what) | stage 1 |
| ADR-0019 (in-place update), TRAMA-01 §12 items 1 to 3, 11, 23 | the grammar after the census |
| ADR-0001 to 0007 | stage 2 |
| Everything parked (ADR-0009, 0013, 0017, TRAMA-04, half of 0014) | nothing here: a host is another project |

## Do next

1. Run the checks. All must pass before and after your change.
2. Open `docs/eval/census/protocol.json` and take the first task that is not done.
3. If the protocol does not exist, write it from docs/eval "Stage 0.5" and stop for the creator.

## Rules that differ from habit

- The specification changes first; code follows. A change of grammar changes TRAMA-01, `tools/check_examples.py` and the examples together.
- Every `trama` block parses; `trama-invalid` blocks fail; `spec/examples` is canonical text.
- A number names its method. A number from a paper is read at its source before it enters an ADR.
- Proposed ADRs 0009 to 0019 are not written into TRAMA-01 to 03, the tool definitions or the skill.
- English everywhere. Diagnostics have a stable code, a position, found and expected, and a fix when one exists.
- Safety invariants are a floor and are not traded for cost.
- Say what you ran.

## Checks

```sh
python3 tools/check_examples.py
python3 tools/check_repo.py
python3 tools/check_sections.py
python3 tools/run_probes.py
python3 tools/census_names.py spec/examples
```

## Read on demand

| To do this | Read |
|---|---|
| Write or read TRAMA | the skill `trama-syntax` |
| Work on the census or the evaluation | docs/eval/README.md |
| Touch the grammar or the names pass | TRAMA-01; TRAMA-02 §1 to §3 |
| Understand why a decision was proposed | its ADR, then the annex sections it names |
| Stage 1 | ADR-0018, ADR-0008, ADR-0019 |
| Not needed before stage 2 | TRAMA-03, TRAMA-04, ADR-0009 to 0017, the annexes |
