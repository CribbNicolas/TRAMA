# Research K — The ceiling of what reading less can save

Target: TRAMA, a typed language whose programs AI agents write and people review. This annex is the report of [T-007](../../tasks/T-007-study-the-ceiling-of-reading-less.md).

**This number is a ceiling, not a saving.** It says how much of what two agents read an ideal surface could have left out, if that surface had known the final change before the agent began. No surface knows that: an agent has to look before it knows where to look. The figures bound one part of the cost, reading, for Python repositories and tasks of one kind. They are not an estimate of what TRAMA will save, and should never be quoted as one.

Claims are tagged **VERIFIED** (source fetched, URL in the list at the end), **MEASURED** (printed by a script in `tools/studies/reading/`, whose command is given) or **INFERRED**. Every count of tokens is `o200k_base`, through `js-tiktoken` 1.0.21. Figures per run are given as the median, then the quartiles, then the range, per agent; the two agents are never pooled.

---

## 1. The question

For one trajectory that ended in a correct change:

- **Read** is every token that entered the context as content of the repository or as output of a command: views of files, results of searches, the output of runs, and what an edit printed back. The agent's own writing, the task statement and system prompts are not counted.
- **Needed** is what an ideal surface, knowing the final change, would have had to show:
  - the full text of every definition the change edits;
  - the signature and documentation, not the body, of every definition those edits refer to;
  - the signature of every caller of an edited definition whose signature changed;
  - the output of the agent's last test run, cut to its failures.
- **The ceiling** is one minus needed over read. It is given two ways:
  - **by tokens read once**: how much less would have entered the context;
  - **by token-turns**: each token counted once for every later step of the trajectory. This says how much less would have been sent again, which is what an agent pays for at every turn.

Beside the ceiling goes the share of read by kind, which needs no notion of "needed". A language's surface can replace views and searches. It does not shorten the log of someone else's test suite.

The rule that turns the result into a recommendation was written and committed before any number was computed ([expectation.md](../data/reading/expectation.md), in a commit older than the first derived table). It reads the **median ceiling by token-turns**, per agent:

- below 25% for both, the tool surface is a side matter;
- above 50% for both, it is the main work of stage 1;
- otherwise, it shares stage 1 with the checker and the loop.

## 2. The data

- **Trajectories**: `nebius/SWE-rebench-leaderboard-trajectories`, subset `python_spring2026`, revision `ed7fa382d5a6bbdd1524a0fde184f76fc88982e8`, by Nebius, CC BY 4.0 (VERIFIED [1]).
  - It holds 110 Python tasks from 2026 and 36 agent configurations.
  - Every tool call keeps its input and its result. Results over 64 KB are cut to their first and last 32 KB, and the trajectory is flagged.
  - Each run carries `resolved` and the agent's own patch, `model_patch`.
- **Tasks**: `nebius/SWE-rebench-leaderboard`, split `2026_03`, revision `34d5a58864acf91613740a09ec5d205228dcfa39`, CC BY 4.0 (VERIFIED [2]). It gives each task's repository and base commit; the repositories were fetched from GitHub at those commits.
- **The pair**: one model, Claude Opus 4.8, in two scaffolds.
  - `claude-code-cli/claude-opus-4-8/effort-xhigh`: Claude Code, two runs per task, 139 of 220 resolved.
  - `swelike-py/claude-opus-4-8-xhigh-tools-2026`: the collection's own generic scaffold, five runs per task, 311 of 550 resolved. It records no effort; xhigh is read from its name.
  - 67 tasks were resolved by both (MEASURED, `python3 tools/studies/reading/tasks_resolved.py` with the two names).
  - Opus 4.8 is the newest Opus with public trajectories; there are none of Opus 5.5. The creator chose the newest Opus, and chose to keep this pair and the agent's own patch because both carry over unchanged to other models and collections.
- **The draw**: 50 of the 67 tasks, by seed 7007, with one resolved run of each scaffold per task, so the two agents are compared on the same tasks. A run with a cut result was replaced by another resolved run of the same task: two runs were replaced, and one task that had no whole run left (MEASURED, `node tools/studies/reading/draw.mjs DIR`). The list is [draw.tsv](../data/reading/draw.tsv).
- **Set aside**, after checking each at its source: SWE-bench's own experiments (no licence), older Nebius collections (older models), SWE-Gym (no licence on the data), SWE-smith (synthetic bugs), and a collection whose steps were routed by a model that had seen the reference patch. T-007, step 2, gives the reasons.

## 3. How it was measured

**The table of events** (`events.mjs`):

- **A step** is one response of the model, so parallel calls share a step. In all 550 swelike-py runs the steps equal the model calls the scaffold reports. In all 220 Claude Code runs the tool calls equal its `num_turns` minus one, per finished attempt (MEASURED, `node tools/studies/reading/events.mjs DIR --survey`).
- **Each tool result is given a kind** from its tool, and for a shell command from its programs:
  - `view`: code viewed;
  - `search`;
  - `run`: command output;
  - `edit`: what an edit printed back;
  - `mixed`: a compound command of several kinds, kept apart rather than guessed;
  - `other`: errors of the scaffold and failed reads, which do not count as read.
- **Read again**: a line of a file counts as read again when the same text was already shown for that file, with multiplicity.
- `events.test.mjs` holds 27 cases for the rules on shell commands; all pass.

**Needed** (`needed.py`, Python's own `ast`, run with `python3 -I`). Each rule is stated in the script and in T-007, step 6.

- **Edited**: the innermost function or method that a removed line or an insertion falls in, in full, with the signatures of the functions and classes around it.
- **Code outside functions**: a change inside a class but outside its methods needs the class's signature and the lines removed; at module level, the lines removed.
- **Added code** is written, not read. It needs the signature of the existing class it lands in.
- **Referenced**: the signature and docstring of every definition in the starting code that an edited function or the added code names. Names are resolved through:
  - the module itself;
  - imports, including re-exports, module aliases and `import *`;
  - `self.` and `cls.` methods;
  - up to three hops in all.
- **Callers**: the signature of every function that calls, by name, an edited function whose signature changed.
- **Tests**: the last test run, cut to its failures, or to its summary line when everything passed. A run sent to the background is followed to the output the agent last read of it.

**Placing needed in time** (`ceiling.mjs`): the code needed counts as shown at the first step, where a surface that knew the change would show it. It is therefore paid again at every later step. The test output counts at the step of the last test run. This gives the lowest ceiling by token-turns that the definition allows.

## 4. What the agents read

MEASURED, `node tools/studies/reading/read.mjs DIR`. Per run: median (quartiles; range). The shares are medians of each run's share, so they do not add up to 100%.

| | Claude Code | swelike-py |
|---|---|---|
| Steps | 48 (34 to 63; 15 to 101) | 43 (31 to 70; 15 to 114) |
| Tokens read | 16,705 (11,533 to 23,086; 3,989 to 48,456) | 18,039 (12,304 to 26,327; 3,780 to 62,821) |
| Token-turns | 497,635 (250,609 to 787,972) | 448,600 (215,299 to 1,084,550) |
| Code viewed | 70.1% (58.0% to 76.5%) | 45.5% (36.8% to 54.7%) |
| Search results | 10.3% (6.4% to 17.2%) | 9.1% (5.7% to 13.0%) |
| Command output | 12.4% (8.8% to 16.3%) | 11.1% (7.0% to 16.4%) |
| Mixed commands | 2.3% (0.8% to 5.1%) | 6.5% (0.9% to 14.2%) |
| Printed back by edits | 1.3% (0.9% to 1.8%) | 18.8% (11.2% to 28.1%) |
| Read again (overlaps the rest) | 2.1% (0.8% to 3.6%) | 22.2% (12.5% to 26.6%) |

- **Code viewed is by far the largest kind** for both agents. Command output is larger than code viewed in 7 of the 100 runs.
- **The scaffold decides much of the rest.**
  - swelike-py's editor prints a window of the file back after every edit, and its viewer shows windows of up to 100 lines (VERIFIED, its results in [1]), so the same lines come back again and again.
  - Claude Code's edit answers in one line and tells the model the file is already in its context.
  - The same model therefore reads again 2% of what it reads in one scaffold and 22% in the other.
- **Paired by task**, Claude Code reads more than swelike-py in 21 of the 50 tasks; the median ratio of the two is 0.84.

## 5. Needed, and the ceilings

MEASURED, `node tools/studies/reading/ceiling.mjs DIR`, which writes [ceiling.tsv](../data/reading/ceiling.tsv).

| | Claude Code | swelike-py |
|---|---|---|
| Needed, tokens | 1,653 (489 to 2,481; 139 to 7,177) | 719 (343 to 1,812; 32 to 7,149) |
| of which edited | 721 (265 to 1,347) | 454 (246 to 968) |
| of which referenced | 519 (92 to 962) | 108 (48 to 594) |
| of which test output | 12 (8 to 17) | 13 (8 to 18) |
| **Ceiling by tokens read once** | **92.9%** (84.7% to 96.0%; 52.4% to 99.0%) | **95.9%** (91.2% to 97.6%; 65.4% to 99.8%) |
| **Ceiling by token-turns** | **89.1%** (77.4% to 94.5%; 33.6% to 98.5%) | **93.2%** (87.1% to 96.2%; 47.8% to 99.8%) |

- **No run needed more than it read.** No run's ceiling by token-turns is below 25%, and 2 runs of each agent are below 50%.
- **Every Python file the changes touch was parsed.** Changes to files that are not Python (documentation, configuration) count as the lines they remove: at most 104 tokens in one run.
- **Callers rarely count.** A signature changed in 9 of Claude Code's runs and 6 of swelike-py's, and callers counted in 5 of each (the columns `signatures_changed` and `needed_callers` of `ceiling.tsv`). The most any run needed for callers is 529 tokens.
- **Test output is tiny**: the last run had almost always passed, and its summary line is a dozen tokens.
- **Paired by task**, Claude Code's ceiling by token-turns is lower than swelike-py's in 36 of the 50 tasks, by a median of 3.3 points.
  - swelike-py's prompt forbids adding or changing tests, in all 550 of its runs (VERIFIED, the prompts in [1]). Claude Code's prompt does not.
  - Claude Code's change touches a test file in 48 of its 50 runs, swelike-py's in none (MEASURED, the same command).
  - New tests name more of the repository: referenced is 519 tokens against 108.
- **The four runs below 50%** say where the floor comes from:
  - Both agents on `pgmpy__pgmpy-3137` edited two near-identical functions of over 2,000 tokens each, in two files: 5,341 tokens edited.
  - swelike-py on `youssofal__mtplx-21` edited inside large functions: 6,543 tokens edited.
  - Claude Code on `pandas-dev__pandas-64796` named library functions whose docstrings are long; `date_range` alone is 2,477 tokens.
  - **INFERRED**: the floor is set by large definitions. Where the edited unit is itself large, showing "the definition and not the file" saves little.

**The rule**: both medians by token-turns are above 50%. By the rule of the expectation, **the tool surface is the main work of stage 1**. The decision is the creator's.

## 6. The hand checks

The six hand checks are three for the table of events and three for needed. Each compared the script's output with the raw record, line by line. The checks were chosen to cover the rules, not drawn.

**The table of events** (T-007, step 4). Each table was read beside the raw record: kind, file, lines, tokens read again, steps.

- The runs checked:
  - Claude Code's run 0 on `pypa__build-1027`;
  - swelike-py's `35ca7fd0-c57b-453d-8a66-693d03fc769c` on the same task;
  - Claude Code's run 0 on `ultraplot__ultraplot-696`, which has parallel calls, two attempts, a monitor and output read from the background.
- They found seven faults, all fixed before the tables were computed:
  - `final_message` was counted as a step;
  - `num_turns` was taken for steps;
  - unpacking with `tar` was counted as running;
  - a failed read was counted as a view;
  - `cd X && sed -n …` lost its file;
  - background output read with `tail` was counted as a view;
  - the publisher's redaction `<home>` was parsed as a redirect.

**Needed** (T-007, step 6). Each list was read beside the patch and the starting code, definition by definition. The question was whether every edited definition is in needed, and whether anything is there that should not be.

- The runs checked:
  - Claude Code's run 1 on `pypa__build-1027`;
  - swelike-py's `c7f33ea6-6628-41c4-882f-62a3b64798db` on `tobymao__sqlglot-7187`, which has nested classes;
  - Claude Code's run 1 on `pgmpy__pgmpy-3137`, where a signature changed and the tests ran in the background.
- The extremes of the table were also read: iceberg, tespy, mtplx, dspy and pandas.
- They found eleven faults, all fixed before `ceiling.tsv` was written:
  - a change that only added code needed nothing;
  - nested classes counted whole;
  - a nested function counted as its outer one;
  - an insertion after a blank line was missed;
  - an added block was placed line by line;
  - the last line of test output was taken for its summary;
  - background tests were not followed;
  - names re-exported through a package, a module alias or `import *` were not resolved;
  - one entry added to a large module-level literal pulled in the references of the whole literal;
  - a caller inside an edited function was counted twice;
  - a decorated class's signature was counted twice.
- Single runs moved a lot with these fixes: one nested class had counted 22,674 tokens, and a dspy run's needed fell from 9,458 tokens to 188.

**Reproduction.** From a fresh clone, with only `fetch.mjs` and `fetch_repos.mjs` touching the network, `draw.mjs`, `read.mjs` and `ceiling.mjs` write the three tables byte for byte.

## 7. Against the expectation

| Expected | Found |
|---|---|
| Ceiling by tokens about 80%, median between 65% and 90% | 92.9% and 95.9%: higher |
| Ceiling by token-turns higher than by tokens, about 85% | 89.1% and 93.2%, but lower than by tokens, because needed is placed at the first step |
| The surface is the main work, by the rule | Yes |
| Code viewed 45% to 65% | 70.1% and 45.5%: above the range and at its bottom |
| Command output 20% to 35% | About 12% for both: below |
| Search 10% to 20% | 10.3% and 9.1%: at the bottom |
| Read again 10% to 25% | 22.2% for swelike-py, 2.1% for Claude Code |
| Claude Code reads more in total | Wrong: it reads more in 21 of 50 tasks |
| Claude Code's ceiling up to 10 points above swelike-py's | It is 3 to 4 points below, because its patches add tests |
| Surprises would be a ceiling below 50%, or command output above code viewed | Neither, for the medians |

Not foreseen: what swelike-py's editor prints back after each edit, about a fifth of what it reads.

## 8. What this cannot see

- **The agent's need to look before it knows.** Needed knows the change in advance. Part of what is read is the search that finds where to change, and an agent cannot skip it. A real surface can make that search cheaper, but not free. This is why the number is a ceiling.
- **One language.** All tasks are Python. A typed language with resolved names may need less to be shown, because signatures say more. It may also need more, because types must be read. The study cannot tell which.
- **Tasks of one kind**: issues of public repositories, resolved in a single change, mostly small. Long work inside one repository, where the same code is read across many tasks, is not measured.
- **Scaffolds that already limit what a view returns.** swelike-py shows windows of up to 100 lines, so its read is lower than if it opened whole files. Its ceiling is a ceiling over a scaffold that already saves.
- **Two scaffolds and one model**, at one effort. A second collection is deferred by the creator ([IDEAS](../../review/IDEAS.md)).
- **Contexts that were compacted.** No event records it, and token-turns assume that nothing left the context.
- **The built-in system prompts** of Claude Code are not in the records and are not counted.
- **The limits of the rules of needed**:
  - Calls through `super()` and class attributes are not followed. That makes needed lower and the ceiling higher.
  - The definitions are found with a parser, not with a type checker, so a name bound at run time is missed.
  - Modules are looked for at the root, in `src/` and in `lib/`.
- **Docstrings count as documentation in full.** In libraries with long docstrings that raises needed, and so lowers the ceiling.
- **The test run is found by its command** (pytest, tox, nox, unittest, `manage.py test`). A run by another name is missed, and needed loses its output: a dozen tokens when it passed.
- **The agent's own patch is the change.** Another correct patch would need other definitions. The reference patch was not used, so that the study can run on any trajectory, with or without one.

## 9. What it says for TRAMA

All of this section is INFERRED from the figures above.

- **Reading is where the room is, for these agents and these tasks.** The space between what was read and what the change needed is wide. Even at the low quartile, a surface that knew the change would have left out three quarters of the reading.
- **Views are the part a surface can touch, and they are the largest part.**
  - Claude Code's reading is 70% views of code. A surface that answers with signatures and single definitions works on that part.
  - Search results are a tenth of the reading. A surface that answers who calls what, or where a name is defined, works there.
  - Command output is about an eighth, much of it from the project's own tests. The language touches it only through what its tests print.
- **Answers that do not repeat matter as much as answers that are short.** In one scaffold, a fifth of the reading is the file printed back after an edit, and a fifth is text read again. ADR-0020 already says that what was shown is answered as unchanged. These figures say that this is not a detail.
- **The floor comes from large definitions.** Where the change edits a function of thousands of tokens, the definition as the unit saves little. That argues for small definitions, which is an idea already noted from other research ([IDEAS](../../review/IDEAS.md), "A soft size limit per definition").
- **SWE-Pruner** measured a different thing [3]:
  - With mini-SWE-agent on SWE-bench Verified, inspection took 76.1% of the tokens for Claude Sonnet 4.5 and 67.5% for GLM-4.6 (VERIFIED).
  - It does not say whether it counts input, output or all tokens. It counts how much goes on reading, not how much of the reading was needed.
  - This study does the second and finds that most was not. The two measures agree in direction and cannot be compared in size.

## 10. How to reproduce

```sh
cd tools/studies/reading && npm ci && cd -                           # the pinned dependencies
node tools/studies/reading/fetch.mjs DIR                             # network: about 500 MB of trajectories
node tools/studies/reading/fetch_repos.mjs DIR                       # network: the tasks and their repositories, 2.4 GB
node tools/studies/reading/draw.mjs DIR --out docs/research/data/reading/draw.tsv
node tools/studies/reading/read.mjs DIR --out docs/research/data/reading/read.tsv        # section 4
node tools/studies/reading/ceiling.mjs DIR --out docs/research/data/reading/ceiling.tsv  # section 5
node tools/studies/reading/ceiling.mjs DIR --run TRAJECTORY_ID                         # one run, item by item
```

`DIR` must be outside the repository. On a machine where Node's fetch stalls on IPv6, set `NODE_OPTIONS=--no-network-family-autoselection` for the two fetches. The table here was made with Python 3.14.4.

**To repeat the study for other agents**, change `CONFIGS` in `fetch.mjs`: another model or scaffold of the same subset needs nothing else. For another subset, also change `SUBSET` and `REVISION` there, and `TASKS_FILE` in `fetch_repos.mjs`. The expectation is written again before the first number, as for this one.

## Sources

1. Nebius. "SWE-rebench-leaderboard-trajectories" (dataset), subset `python_spring2026`, revision `ed7fa382d5a6bbdd1524a0fde184f76fc88982e8`. CC BY 4.0. https://huggingface.co/datasets/nebius/SWE-rebench-leaderboard-trajectories
2. Nebius. "SWE-rebench-leaderboard" (dataset), revision `34d5a58864acf91613740a09ec5d205228dcfa39`. CC BY 4.0. https://huggingface.co/datasets/nebius/SWE-rebench-leaderboard
3. Wang et al. "SWE-Pruner: Self-Adaptive Context Pruning for Coding Agents." arXiv 2601.16746 v4, 7 May 2026, Fig. 2 and appendix A. https://arxiv.org/abs/2601.16746
