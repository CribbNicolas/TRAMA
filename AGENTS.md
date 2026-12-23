# TRAMA: start here

This file is the entry point for any agent or person who opens the repository. It is short on purpose; everything else is read when a task needs it.

## What this is

**Read [DIRECTION.md](DIRECTION.md) first.** It is one page on where the project is going and what it offers over writing an existing language directly; it comes before the pillars and before this file.

A typed language for programs that AI agents write and people review. It lives in a repository as the source of truth and has no engine of its own: a command turns it into compiled, working code in an existing language that the developer chooses. Rust is the first target; the language is specified without reference to any. It is a language: no host, no platform, no agent framework.

It is judged against **three pillars** set by the creator ([TRAMA-00](spec/TRAMA-00-Principles-and-Scope.md)): less of the model's own time to a solution (thinking and writing; translating and compiling do not count); significantly fewer tokens, in and out; code that is fast and of a high standard.

**What leads is the cost of the correction loop.** The gain is in the input: the least that is precise and readable, failures that are fast and cheap, answers built for a model, a text that is cheap to read. Performance comes later.

## Where it stands

- **Stage 0, specification. Nothing translates TRAMA yet**; a small evaluator (`tools/evaluator`) judges the answers of the coarse tests and is no engine. There is a grammar with a parser that checks every example, semantics, records of decisions, research with sources, and five rounds of blind review.
- **The creator has decided the foundations**: [TRAMA-00, "Decisions"](spec/TRAMA-00-Principles-and-Scope.md). Each record is accepted, a working assumption, proposed, open or parked.
- **The syntax of today is a starting point.** No language is its model: the spelling of each construct is to be chosen among those of existing languages, by measurement.
- **The thesis is unproven.** Nothing measured so far shows a saving or an error avoided: not on small tasks, not on programs of 150 to 380 lines written from nothing, and not on changes to them ([T-029](docs/tasks/T-029-changes-to-programs.md)), whose rule, agreed beforehand, was not met. What is left untried is work inside a large repository. Do not soften this and do not argue it away: measure, coarsely first.
- **Next: stage 0.5, first measurements, and stage 1, the loop** ([TRAMA-00, "Stages"](spec/TRAMA-00-Principles-and-Scope.md); [docs/eval](docs/eval/README.md)).

## What success, failure and stopping mean

| | Rule | Where |
|---|---|---|
| Now | Coarse tests with the latest frontier model (and, in T-028, two smaller ones: the creator), always against the same tasks in Python and Rust; only differences above a quarter are acted on; the expectation is written before each run | docs/eval, "How measuring starts" |
| From stage 2 | The strict plan: a real application in TRAMA, Python and Rust; the decision rule and its thresholds are proposals until then | docs/eval |
| Stop | Three months without a favourable measurement on some pillar, or two reviews of the foundations each followed by a failed gate. Stopping means reviewing the foundations | TRAMA-00, "Decisions" |

## What needs the creator

[TRAMA-00, "Decisions"](spec/TRAMA-00-Principles-and-Scope.md) lists what he has decided and the five things still open. Ask before changing a pillar, a decision, an accepted record or a threshold. The grammar changes only by the method of rule 4 (a spelling chosen by measurement) and never one gap at a time.

## What you may do without asking

- Build what stages 0.5 and 1 need: the parser, the pass over names, the checker, the table of cases, the runner of the coarse tests.
- Fix a contradiction between two documents when one of them is plainly stale; say which in the commit.
- Research, with sources fetched and tagged as the annexes do.
- Add to [docs/review/IDEAS.md](docs/review/IDEAS.md) or change a status there. Never delete a line.

## Do next

1. Run the checks below. All pass today.
2. Read [docs/before-implementation.md](docs/before-implementation.md): what was settled with the creator and what an implementation plan still needs.
3. Take the next task that is ready from [docs/tasks](docs/tasks/README.md): the work of stages 0.5 and 1, one file per task, each written to be read cold. The list there is the implementation plan as far as it has been written with the creator.
4. The stage under way is errors and iterations ([T-028](docs/tasks/T-028-errors-and-iterations.md), and now [T-029](docs/tasks/T-029-changes-to-programs.md)); its rule was not met, so the language is not polished further until the creator has reviewed the idea underneath. That review is under way over ordinary Rust: [T-030](docs/tasks/T-030-what-a-report-would-show.md) and [T-031](docs/tasks/T-031-the-case-nobody-thought-of.md), which finds that a list of cases made before the code holds most of the cases agents miss. Agents that made the list finished one task more of five, at 1.41 times the output, and the rule asked for two ([T-032](docs/tasks/T-032-the-same-agent-with-and-without-the-list.md)): what follows is the creator's to decide.
5. The tool surface ([ADR-0020](spec/adr/0020-a-code-first-tool-surface.md)) and its study wait: the creator wants the language to show fewer tokens or more quality first ([T-027](docs/tasks/T-027-the-cost-of-writing.md)). The ceiling of what reading less can save is measured: [annex K](docs/research/annexes/K-The-ceiling-of-reading-less.md).

## Rules

- **The specification comes first.** A change to grammar, semantics or tools starts in `spec/`; if it changes a decision, in an ADR. A change of grammar changes TRAMA-01, `tools/check_examples.py`, the Rust lexer and parser, `tools/grammar_cases.py` and the examples together.
- **Every example parses.** Blocks tagged `trama` and every `.trama` file go through `tools/check_examples.py`; blocks tagged `trama-invalid` must fail. `spec/examples` is canonical text.
- **The v0.1 texts lag some decisions.** TRAMA-01 to TRAMA-03, the tool definitions and the skill carry the decided syntax ([T-012](docs/tasks/T-012-the-decided-syntax.md)), and the prelude carries integer division by named functions (T-004), but not yet every decided meaning. The decisions of TRAMA-00 and the accepted records win where they differ, and the texts are brought up to date as each stage needs them.
- **Evidence is tagged.** VERIFIED (source fetched, URL given), MEASURED (by a script in `tools/`) or INFERRED. A number from a paper is read at its source before it enters an ADR. A count of tokens names its tokenizer.
- **Other people's work is credited**: in the annex that uses it and in [ACKNOWLEDGEMENTS.md](ACKNOWLEDGEMENTS.md) when a decision rests on it. Paraphrase; one short quotation per source at most.
- **Safety is a floor**: no ambient effects, every effect visible in a type, bounded execution, the same result from the same inputs.
- **The prelude is edited in [spec/prelude/prelude.toml](spec/prelude/prelude.toml) and nowhere else.** `python3 tools/prelude.py render` writes the block of TRAMA-02 §3, the skill's and the table of `spec/prelude`.
- **Model-facing texts have budgets**, enforced by `tools/check_repo.py`. Skills are edited in `.agents/skills/` and copied to `.claude/skills/`.
- **English everywhere.** Diagnostics have a stable code, a position, what was found and expected, and a fix when one exists.
- **History lives in Git.** No dated logs in documents.
- **The held-back tasks stay closed.** A session that works on the language does not open `docs/eval/tasks/held-back`; the runner reports that set as totals only.
- **Choose by fit, never by habit**, and say what you ran before you claim it works.

## Checks

```sh
python3 tools/check_examples.py      # every example parses, every decided case of the grammar holds
python3 tools/check_repo.py          # links, budgets, mirrored skills (needs: pip install -r tools/requirements.txt)
python3 tools/check_sections.py      # every "§n" reference exists
python3 tools/run_probes.py          # forms from other languages against the parser
python3 tools/eval/check_tasks.py .  # every task file of the coarse tests is valid
python3 tools/prelude.py check && python3 tools/prelude.py render --check   # the prelude's data file, and what it generates
cargo fmt --check && cargo clippy --all-targets -- -D warnings && cargo test
cargo build --release && python3 tools/check_lexer.py   # the Rust lexer agrees with the reference
python3 tools/check_parser.py        # the Rust parser agrees with the reference; its tree loses nothing
python3 tools/check_names.py         # the pass over names: the canonical programs resolve, no use or definition escapes it
python3 tools/evaluator/test_evaluator.py   # the judge of TRAMA answers: what it accepts and what it refuses (needs the release build)
python3 tools/eval/test_runner.py    # the runner of the coarse tests, with no model (needs Docker, and the release build)
```

The six Python checks run on every pull request and every push to `main` (`.github/workflows/checks.yml`), and so does `check_tasks.py . --solve --break`, which needs `rustc`. So do the cargo commands, the core built for `wasm32-unknown-unknown`, `check_lexer.py`, `check_parser.py`, `check_names.py`, `test_evaluator.py` and `test_runner.py`. The Rust release is pinned in `rust-toolchain.toml`.

Token counts: `node tools/count_tokens.mjs` and `node tools/measure_tokens.mjs` (need `npm ci` in `tools/`, which installs the pinned tokenizers).

## Read on demand

| To do this | Read |
|---|---|
| Write or read TRAMA | the skill `trama-syntax` (`.agents/skills`) |
| Work on the census or the evaluation | [docs/eval/README.md](docs/eval/README.md) |
| Touch the grammar, the names pass or the evaluator | TRAMA-01; TRAMA-02 §1 to §4; `spec/cases` |
| Build stage 1 | ADR-0018, ADR-0008, ADR-0019, ADR-0020 |
| Choose a spelling | TRAMA-00 rule 4; `docs/research/data/tokens/SPELLINGS.md`; TRAMA-01 §12 |
| Understand why something was proposed | its ADR, then the annex sections it names |
| See what review found and every idea it produced | [docs/review](docs/review/README.md) |
| Not needed before stage 2 | TRAMA-03, TRAMA-04, ADR-0009 to ADR-0017, most annexes |
