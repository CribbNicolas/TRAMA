# T-001: The checks in continuous integration

| | |
|---|---|
| Stage | 0 (it protects everything that follows) |
| Depends on | nothing |
| Needs the creator | one repository setting at the end, and perhaps a permission (see "Risks") |
| Size | small: one session, a few hours |

## Why

The repository has four checks, and today they run only when someone remembers. Everything after this task changes the grammar, the examples and the tools at once; a pull request that breaks an example, a link or a section reference should be refused by a machine before a person reads it. This is the "failures fast and cheap" of [DIRECTION.md](../../DIRECTION.md) applied to the project itself, and it is in the creator's decisions ([TRAMA-00, "Decisions"](../../spec/TRAMA-00-Principles-and-Scope.md), "Way of working": the checks in continuous integration; `main` changes by pull request).

## Read first

- [AGENTS.md](../../AGENTS.md), "Rules" and "Checks".
- The docstring at the top of each script in `tools/`.

## What exists today

Checked on `main` at `27b19f3` with Python 3.13.18, Node 22.23.5 and jsonschema 4.26.0.

- The four checks pass and together take under a second (MEASURED, `time` over the four commands: 0.28 s):

  | Command | Last line of output |
  |---|---|
  | `python3 tools/check_examples.py .` | `66 samples (64 valid, 2 invalid), 0 failed` |
  | `python3 tools/check_repo.py .` | `357 relative links checked, 0 problems` |
  | `python3 tools/check_sections.py .` | `section references checked: 663 unresolved: 0` |
  | `python3 tools/run_probes.py .` | `55 probes, 26 rejected, 29 parse` |

  At `6c41436`, when the task was merged, the second and third read `452 relative links checked, 0 problems` and `section references checked: 736 unresolved: 0`: the task files, `research/claude` and `tools/eval` added since carry links and references of their own. The other figures were unchanged.

- Each takes the repository root as an optional argument. The first three exit with 1 on a problem. `run_probes.py` always exits with 0: it reports which habitual forms the grammar rejects and judges nothing, so it can fail only by crashing.
- `check_repo.py` imports `jsonschema` and reports a problem when it is missing. No file in the repository names the version.
- Three scripts count tokens: `count_tokens.mjs`, `measure_tokens.mjs`, `measure_spellings.mjs`. They import `js-tiktoken` and `@anthropic-ai/tokenizer`. There is no `package.json` and no lock file: the versions behind the figures already in the repository (js-tiktoken 1.0.21, @anthropic-ai/tokenizer 0.0.4) are written down nowhere. `node tools/count_tokens.mjs` prints 1,265 tokens for the tool definitions, 841 for the server instructions and 2,728 for the syntax skill.
- There is no `.github` directory. `.gitignore` already ignores `node_modules/` and `__pycache__/`.

## What to deliver

1. **`tools/requirements.txt`** with `jsonschema` pinned to the exact version above.
2. **`tools/package.json` and `tools/package-lock.json`** with the two tokenizer packages pinned to the exact versions above, `"private": true`, no scripts. After `npm ci` in `tools/`, `node tools/count_tokens.mjs` run from the root prints the three figures above unchanged.
3. **`.github/workflows/checks.yml`**, one workflow with two jobs:
   - **`checks`** (the gate): Python 3.13, `pip install -r tools/requirements.txt`, then the four commands in the order of the table, each as its own step so that a failure names the check.
   - **`tokens`** (it must run, and judges no figure): Node 22, `npm ci` in `tools/`, then `node tools/count_tokens.mjs`, with its output written to the job summary.
   - It runs on every pull request and on every push to `main`.
4. **AGENTS.md and README.md, "Checks"**: the two install lines become `pip install -r tools/requirements.txt` and `npm ci` in `tools/`; one sentence says the checks run on every pull request. The usage comments at the top of the three `.mjs` scripts and of `check_repo.py`, the message `check_repo.py` prints when `jsonschema` is missing, and the paragraph of `THIRD_PARTY_NOTICES.md` about the tokenizer packages say the same (the packages are still installed when a script is run and are not distributed with the repository).
5. **The status of this task** set to done in [the list](README.md).

## Choices made here, and why

- **GitHub Actions.** The repository is on GitHub, it is public, so the minutes cost nothing, and the result appears on the pull request where the reviewer already is. Nothing else was a candidate once the repository's home was fixed.
- **One workflow, two jobs, not one job.** The gate has to stay fast and has to be able to fail for one reason only. The token job depends on packages from npm; if the registry is down, a pull request that touches no model-facing text should still pass its gate. Only `checks` is made a required check.
- **The token job judges nothing.** Budgets are enforced in characters by `check_repo.py`, which needs no tokenizer. Token counts are estimates by tokenizers that are not those of a current model; a gate on them would be precision the numbers do not have. The job exists so that the scripts cannot rot unnoticed and so that a reviewer sees the counts of a change.
- **Exact versions, and a lock file.** Every figure in the repository is tagged MEASURED "by a script in `tools/`"; a figure is reproducible only if the tokenizer's version is. This is the smallest change that makes the tag true.
- **The manifest goes in `tools/`, not the root.** The root will hold the Rust workspace (T-002). A `package.json` there would tell every tool and every reader that this is a JavaScript project. Node finds `tools/node_modules` from a script in `tools/` without further settings.
- **Python 3.13 and Node 22**: the versions the checks were last verified with. A matrix of versions was set aside: the scripts are the project's own tools, not a library other people install.
- **Third-party actions are pinned to a full commit hash**, with the version in a comment, and the workflow asks for `contents: read` and no more. A tag can be moved by whoever owns the action; a hash cannot. Safety is a floor in this project and the workflow is part of it.
- **No cache, no badge.** The gate takes seconds; a cache would add a way to fail. A badge tells a reader nothing the pull request does not.

## Out of scope

- Building or testing Rust. T-002 adds its own job to the same workflow.
- Checking that generated files are up to date. `SPELLINGS.md` has a header and a closing list written by hand around the table the script prints, so the committed file is not the script's output (MEASURED: `diff` of the two). Making tables regenerable belongs with the prelude data file (T-004), which has the same need.
- Changing what any check accepts, or making `run_probes.py` fail on a count.
- Releases, formatting of Markdown, spelling checkers, coverage.

## Steps

1. Branch from `main`. Run the four checks and the token count; confirm the figures under "What exists today". If any differs, correct this file first.
2. Add `tools/requirements.txt`. In a clean virtual environment, install from it and run `check_repo.py`.
3. Add `tools/package.json`; create the lock file with `npm install` in `tools/`; remove `node_modules`, run `npm ci`, run the three `.mjs` scripts from the root. `count_tokens.mjs` must print the figures above; the table printed by `measure_spellings.mjs` must equal the table inside the committed `SPELLINGS.md`.
4. Write the workflow. Look up the current release of each action used and pin its commit hash.
5. Update the texts of item 4. Run the four checks again: the links and section references of the edited files must still resolve.
6. Push the branch and open the pull request. Watch both jobs pass.
7. Show that the gate refuses: from the task branch, make a second branch whose only change breaks one `trama` block in a Markdown file; open it as a draft pull request; confirm that `checks` fails at the step `check_examples`; close it without merging and delete that branch. Put the link to the failed run in the first pull request.

## Done when

- On the pull request, `checks` and `tokens` are green, and `checks` takes under a minute.
- The run of the throwaway pull request is red at the right step, and it was never merged.
- From a fresh clone, these work with no other instruction, and print the figures of "What exists today":
  ```sh
  pip install -r tools/requirements.txt && python3 tools/check_repo.py .
  (cd tools && npm ci) && node tools/count_tokens.mjs
  ```
- `git status` is clean after both: nothing the installs create is tracked or left unignored.
- No document still tells a reader to run `pip install jsonschema` or `npm install --no-save`.

## Risks

- **The push is refused because it adds a workflow file.** GitHub asks for a separate permission (`workflow`) to create or change files under `.github/workflows`. If the session's access lacks it, do not look for a way round: push everything else, put the workflow's content in the pull request description, and ask the creator to add the file through the web interface or to grant the permission.
- **A pinned version cannot be installed** (withdrawn, or no build for the platform of the runner). Take the nearest version, rerun step 3, and if any figure moves say so in the pull request: the documents that quote it then need the same correction.
- **A check passes locally and fails in the runner**, most likely from line endings or the order of files. `.gitattributes` already forces `lf`. Fix the script so that it does not depend on the machine; do not special-case the runner.

## Needs the creator

After the merge, one setting only he can change: in the repository's settings, protect `main` and require the status check `checks` before merging. Until then the gate informs and does not block.

**Done, at his yes.** `main` is protected, with administrators included.
- Required before merging: the status checks `checks` and `tasks` (T-008's reference solutions, about 35 seconds).
- Not allowed: force pushes and deletion.
- Branches need not be up to date with `main`.

## Report

The pull request says: what was run and its output lines; the link to the green run and to the red one; the versions pinned; anything under "What exists today" that turned out different.
