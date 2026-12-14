# The first two weeks, as I would run them (J4, round 5)

## Decisions of the creator that block work

| # | Decision | Blocks |
|---|---|---|
| D1 | Accept stage 0.5 as work that may start (today every record is `proposed`, and 02-Second-round §9 says nothing starts before acceptance) | everything |
| D2 | Budget in money and tokens; API access to three vendors; the six model versions by exact id; reasoning effort | T7, T10, T11 |
| D3 | Who writes the 60 prompts "without having read the grammar" (an isolated session with no access to the repository is the only candidate) | T6 |
| D4 | The statistic of the first gate: which models, point estimate or bound, how "no lower rate of solving" is judged | T2, T13 |
| D5 | Scope rule for T2004 (C1), whether a local may take a prelude name, whether T2006 covers parameters | T4 |
| D6 | Nearest languages: all of Swift, Roc, MoonBit, or one in the first run | T8, T9 |
| D7 | How a TRAMA answer is scored as solved: twenty by hand (docs/eval), or a throwaway evaluator (ADR-0018 decision 2 forbids an evaluator of TRAMA's own) | T12 |
| D8 | Whether foreign-form diagnostics may be added to the checker before the census (C3) | T5 |

## Tasks

| # | Task | Produces | Checked by | Missing artefact it assumes |
|---|---|---|---|---|
| T1 | Green baseline | `.claude/skills` mirror or a check that no longer needs it; one list of commands in README and AGENTS | all four checks exit 0 on a clean tree | — |
| T2 | Protocol | `docs/eval/census/protocol.json` and a page: arms, model ids, effort, samples, caps, prompt template, answer-extraction rule, measures, gate statistic | schema in `check_repo.py`; the creator accepts it; runs name its commit | the protocol file docs/eval "Method" requires |
| T3 | Prelude as data | `spec/prelude.toml` (name, parameters, result, can-fail, cases); the block in TRAMA-02 §3 and in the skill generated from it | names pass over `spec/examples` reports no unknown name; `check_repo.py` fails when the block and the table differ | a machine-readable prelude; today a `text` block read by regular expression |
| T4 | Names pass | `tools/census_names.py` (prototype in this directory, 870 lines) | differential test: accepts and rejects exactly what `check_examples.py` does on every sample; golden output for the 55 probes and the examples | a tree: `check_examples.py` discards blocks, arms, patterns, stages, types and lambda parameters. D5 |
| T5 | Detectors of forms that parse and mean something else | `${`, `//` between operands, a line starting with `-`, `x.f(a)`, named arguments on a function | the probes named in data/census/README are classified as that page says | a list of the forms and the code of each (TRAMA-03 §4.2 has none yet) |
| T6 | Prompts | 60 tasks and 20 meaning checks in the task format of docs/eval; reference solutions in Python and Rust; hidden vectors | every reference passes its vectors in a pinned container; a second model looks for unstated ties and ranges | the prompts, the vectors, the expected answers, the container |
| T7 | Runner | `tools/census_run.py`: three provider adapters, raw answers and `usage` kept as JSON lines | a stub provider in CI; the first hundred real calls replace the 15 to 25 million estimate | provider adapters; where runs are stored |
| T8 | Checkers for the other arms | parse, compile and run for Python and Rust; toolchains for the nearest languages | the reference solutions pass through the same path | toolchains for Swift, Roc, MoonBit; D6 |
| T9 | References | a TRAMA reference for a session with no tools (C11); references of the same token count for each nearest language | a script compares the counts | all of them |
| T10 | Pilot | 10 prompts, every arm, one sample; harness defects fixed; protocol frozen | A/A run of one arm reports no difference | — |
| T11 | Full run | about 7,500 first attempts and their repair round | row counts against the protocol | D2 |
| T12 | Scoring TRAMA | solved or not, for the answers that parse and resolve | hand translation: seeded selection, a second translator blind to the first; or the evaluator against the conformance cases | D7; the rule for an answer that would not type-check |
| T13 | Analysis | validity by construct and model; names reached for, by frequency; tokens; the gate | the script first runs on simulated answers with a known difference | the analysis script |
| T14 | Memo to the creator | each item of TRAMA-01 §12 with its count; prelude v1; go or stop | — | — |

T1 to T5 need no decision beyond D1 and D5 and fit in three days. T6 to T9 are the real cost: four of the fourteen tasks are the harness for other languages, which "nothing else is built" leaves out. Two weeks is enough for T1 to T10 with one person and agents; T11 to T14 need a third.

## What I tried

- `check_examples.py`: 44 samples, 0 failed. `check_sections.py`: 601 references, 0 unresolved. `run_probes.py`: 55 probes, 26 rejected. `check_repo.py`: exit 1 (C19, and the link to docs/review, which is absent by design).
- `work/tools/census_names.py`: about 500 lines re-derive the parser as a tree builder, about 350 resolve names. Four hours of agent time would be a fair estimate for a version with tests.
- On `spec/examples`: 3 of 5 files clean; `split_once` unknown; `triage.trama` needs its tools declared.
- On the 29 probes that parse: 15 clean; 4 method calls, 1 `${`, 2 named arguments, 1 T2004, 3 cases of C1.
- On three first attempts I wrote as a model would (`attempts/`): all parse; `words = words(lower(text))` and `var max = 0 … max(max, x)` pass a names check and cannot work; two updates of a parameter have no code.
