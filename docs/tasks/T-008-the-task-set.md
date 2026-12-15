# T-008: The task set of the coarse tests

| | |
|---|---|
| Stage | 0.5 |
| Depends on | T-001 |
| Needs the creator | a yes to the source of the tasks before work starts: it is the one choice here that is costly to change once results exist |
| Size | medium: one or two sessions |

## Why

Every figure this project will quote is a ratio against the same tasks written in another language ([docs/eval](../eval/README.md), "How measuring starts"). So the tasks come before any run: a dozen, taken from outside the project, fixed from one version of the language to the next, and a second dozen held back so that the language is not shaped to the first. This task chooses them by a rule that cannot favour TRAMA, puts them in a form no language owns, and proves that their vectors are right by solving each one in Python and in Rust.

It needs no model, no key and no decision about TRAMA's syntax. It is the first piece of the measuring track and everything else in that track stands on it.

## Read first

- [docs/eval/README.md](../eval/README.md), "How measuring starts: loose, then strict".
- [docs/eval/census/README.md](../eval/census/README.md): what the pilot kit is, and that nothing in it was checked by anyone but its author.
- [TRAMA-00, "Decisions"](../../spec/TRAMA-00-Principles-and-Scope.md), the row "Measuring".

## What exists today

- **A source outside the project.** The repository `exercism/problem-specifications` holds exercises as prose plus test data that belongs to no language. MEASURED on a clone at commit `81954f93` (2 December 2026):
  - its `LICENSE` is the MIT licence, copyright Exercism;
  - 152 exercises; 143 have a `canonical-data.json`; 13 are marked deprecated; 135 have data and are not deprecated;
  - a case is an object with `description`, `property` (the function asked for), `input` (named arguments) and `expected`; cases can be nested in groups; the median exercise has 13 cases;
  - 100 of the 135 ask for one function only, and 83 of those have at least eight cases;
  - an expected failure is written `{"error": "<message>"}`; 34 of the 135 have such cases;
  - a task with state is written as one function over a list of operations (`bank-account`).
- **A pilot kit inside the project**: 24 prompts with 167 vectors in `docs/eval/census/kit/prompts.json`, with `gen_rust_harness.py` and `run_python.py`. Its author had not read the grammar, but he was a reviewer of this project, and nobody has checked the kit.
- **No task set, no runner, no protocol file.** `python3` and `rustc` are the only toolchains the yardsticks need.

## What to deliver

1. **`docs/eval/tasks/SELECTION.md`**: the rule below, the commit of the source, and the whole walk as a table: every exercise looked at, in order, with its family, and `fixed`, `held back` or the reason it was passed over.
2. **Twenty-four task files**: `docs/eval/tasks/fixed/<id>.json` (twelve) and `docs/eval/tasks/held-back/<id>.json` (twelve). Each holds:
   - `id`, and `source`: repository, commit, path, licence;
   - `family`: `state`, `text`, `numbers` or `collections`;
   - `prose`: the statement, from the exercise's `instructions.md`, with anything that addresses a learner or names a language removed and nothing added;
   - `function`: a name, parameters and a result in **neutral types** (`int`, `float`, `bool`, `str`, `list<T>`, `map<K, V>`, `tuple<…>`, `option<T>`, `record{…}`), and whether it can fail;
   - `examples`: the cases a model is shown: the first two cases that succeed and the first that fails, if any;
   - `vectors`: all the other cases, never shown;
   - `compare`: how a result is compared when equality is not enough (a tolerance for floats; a list in any order).
3. **`docs/eval/tasks/task.schema.json`** and **`tools/eval/check_tasks.py`**: every task file is valid; no name in any `function` is a reserved word of Python, Rust, C, Go, TypeScript, Swift or TRAMA; every task has at least five vectors.
4. **`tools/eval/render.py`**: from a `function`, the signature and the literals of the vectors in Python (with type hints) and in Rust. A failure is an exception in Python and an `Err` in Rust; the message is never compared.
5. **`tools/eval/drive.py`**: given a task, a language and a file with a candidate solution, it builds a program that calls the function on every example and vector, runs it under a time limit, and prints one line per case: `ok`, `wrong`, `failed` (the declared failure, where one was expected or not) or `crashed`, and a last line `solved` or `not solved`. It never prints an expected value.
6. **Reference solutions**: `docs/eval/tasks/solutions/<id>.py` and `<id>.rs` for all twenty-four. `check_tasks.py --solve` runs each through `drive.py`; every one is `solved`.
7. **`docs/eval/protocol.json`**, started: the version of Python, the version of `rustc` and its flags (`--edition 2024 -C overflow-checks=on`), the time limit per case. The runner (T-009) adds the model and the rest.
8. **Credit**: a row in `ACKNOWLEDGEMENTS.md` and an entry in `THIRD_PARTY_NOTICES.md` with the MIT notice, since prose and data are copied.
9. **In CI**: `check_tasks.py` in the job `checks`; `check_tasks.py --solve` in a job that has `rustc`.
10. **One rule added to AGENTS.md, "Rules"**: a session that works on the language does not open `docs/eval/tasks/held-back`; the runner reports that set as totals only.

## The rule of selection

It is fixed here so that nobody chooses tasks after seeing how any language does on them.

1. **Eligible**: an exercise at the pinned commit that has canonical data, is not deprecated, asks for one function, and has at least eight cases.
2. **Order**: the eligible slugs sorted by name, then shuffled with Python's `random.Random(1)`.
3. **Walk** the list from the top. For each exercise, in this order:
   - pass it over, with the reason, if it needs something the tasks exclude: randomness, the clock or dates of the real calendar, input or output, concurrency, or data the neutral types cannot hold;
   - give it a family by what its statement is mostly about, **before** looking at whether that family still has room: `state` (a structure changed by a sequence of operations), `text` (characters, words, parsing, formatting), `numbers` (arithmetic, digits, bounds), `collections` (everything else over lists and maps);
   - take it if its family has room, else pass it over as `family full`.
4. **Room**: three per family for the fixed set. When the fixed set has its twelve, the walk goes on and fills the held-back set, three per family again.
5. If the list ends before a family is full, the set is smaller in that family and `SELECTION.md` says so. Nothing is added by hand.

## Choices made here, and why

- **This source.** The creator asked for problems from outside the project. This one gives prose and vectors that no language owns, under a licence that lets the project keep adapted copies beside its own Apache-2.0 text, and Exercism publishes the same exercises as tracks for many languages, which matters when the yardsticks grow to C and to the two most popular others (INFERRED from general knowledge; confirm for Python, Rust and C in step 1). Set aside: the pilot kit (written inside the project, unchecked; it stays as material for the check of meaning in T-010); benchmark sets shaped around Python's types and idioms, which would need the same neutralising with less to start from; puzzle sites whose statements may not be copied.
- **Its weakness, said plainly.** Every frontier model has read these exercises solved in Python and in Rust, many times. The yardsticks start with that advantage and TRAMA with none. That is the comparison the project has to win in the end, and it errs against TRAMA, which is the safe side for a project told not to argue its thesis into being true. It also means these tasks say little about new problems: they are a fixed ruler for comparing versions of the language, not a proof.
- **A seeded walk with quotas, not a picked list.** A person choosing twelve tasks for a language he is designing chooses, without meaning to, the ones it does well. The seed is 1 because any number written down before the walk is as good as another.
- **Four families, three each.** `state`, `text` and `numbers` are where TRAMA's meanings claim to matter (update in place, text indexed by scalar values, checked integers and named division); `collections` is where every language is at ease and a difference would be surprising. A set drawn without quotas from this source would be mostly `text` and `numbers`.
- **One function per task.** The driver stays a function call and a comparison in every language, and the hundred exercises that qualify are enough.
- **Neutral types and generated signatures.** A signature written by hand for each language carries its author's idiom into the prompt and is a second place for mistakes; with five yardsticks it is sixty signatures. One schema and a renderer per language is less text than that and is checked once.
- **Three examples shown, chosen by position.** A model needs to see the shape of a call and of a failure; which cases it sees must not be a choice.
- **The driver compares inside the generated program and prints a verdict per case.** The alternative, printing results as JSON and comparing outside, needs a serialiser in every language, and in Rust without libraries that is more generated code than the comparison. The driver never prints expected values because its output is what a model will be shown when a run is repaired (T-009).
- **Rust with overflow checks on.** A sum that wraps silently would be reported as `wrong`; with checks it is `crashed`, which is what a careful Rust author's tests would show. No timing is taken in these tests, so the flag costs nothing that is measured.
- **The held-back set lives in the repository.** Its exercises are public, so secrecy is not available. What can be had is that the set is fixed before any result exists, that sessions shaping the language are told not to open it, and that its results come out as totals.
- **No large tasks.** The saving is looked for in programs of several hundred lines and inside repositories; this source has none. That is stage 1 and stage 2's subject. This set can show that something is clearly wrong, which is what the creator asked of the first measurements.

## Out of scope

- Calling a model, counting tokens, prompts: T-009.
- TRAMA: no signature renderer, no solutions, no reference text: T-010.
- A sandbox for code a model wrote. The driver takes a time limit and runs in a temporary directory; T-009 decides where untrusted code may run, and until then the driver runs only the reference solutions of this task.
- More languages. A renderer per yardstick is added when that yardstick is.

## Steps

1. Clone the source at the pinned commit outside the repository. Confirm the figures under "What exists today" and read the `LICENSE` file itself.
2. Write the script that lists the eligible exercises and shuffles them; commit its output as the first column of `SELECTION.md` before reading any exercise.
3. Walk the list. For each exercise taken, write the task file: the schema first, then the prose. Stop at twenty-four.
4. Write `task.schema.json` and `check_tasks.py`.
5. Write `render.py` and `drive.py` for Python; write the twelve plus twelve Python solutions; make `--solve` pass.
6. The same for Rust.
7. For each task, break the reference solution in one line and confirm the driver says `not solved`; restore it. A driver that cannot fail proves nothing.
8. Add the credits, the protocol file, the rule in AGENTS.md and the CI steps. Run every check.

## Done when

- `python3 tools/eval/check_tasks.py .` validates twenty-four files and exits with 0.
- `python3 tools/eval/check_tasks.py . --solve` prints `solved` forty-eight times and takes under three minutes.
- `SELECTION.md` can be reproduced: running the listing script on the pinned commit prints the same order, and every exercise above the last one taken has a family and a verdict.
- Each family has three tasks in each set, or `SELECTION.md` says why not.
- No task file contains the name of a programming language in its `prose`.
- The pull request shows, for one task, a deliberately wrong solution reported as `not solved` in both languages.
- The earlier checks print what they printed before.

## Risks

- **A family cannot be filled** (`state` is the likely one: few exercises are a structure under a sequence of operations). The rule already says what happens: a smaller set, stated. Do not widen the family's meaning to fill it.
- **Canonical data that is loose**: a result accepted in any order, several right answers, a float. Use `compare` when one rule covers it; pass the exercise over, with that reason, when it needs a judge of its own.
- **Reference solutions disagree with the data.** The data has been used by many tracks and is more likely right than a new solution; if it is wrong, pass the exercise over and say so. Do not edit vectors.
- **A statement that leans on its examples**, so that removing the learner's framing leaves it ambiguous. Keep the original wording rather than rewrite; a rewritten statement is no longer from outside the project.

## Report

The pull request says: the commit of the source; how many exercises were walked, taken and passed over, by reason; the count of vectors per set; the time of `--solve`; anything in the source's data that looked wrong.
