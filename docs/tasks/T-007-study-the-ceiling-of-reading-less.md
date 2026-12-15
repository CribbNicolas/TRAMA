# T-007: Study: the ceiling of what reading less can save

| | |
|---|---|
| Stage | 0.5 (a study with small scripts; nothing of TRAMA is built) |
| Depends on | T-001 (for the scripts' place in the checks); nothing else |
| Needs the creator | nothing |
| Size | medium: one session to find and verify the data, one to measure and write |

## Why

The direction of the project rests on a claim nobody here has measured: that in a repository most of what an agent spends goes on reading, and much of what it reads it did not need ([DIRECTION.md](../../DIRECTION.md); [ADR-0020](../../spec/adr/0020-a-code-first-tool-surface.md), "Context", where the supporting study is marked as not read at its source). If that is true, a surface that answers with signatures instead of files is where the gain is, and it deserves a large share of stage 1. If it is false, no surface can save what was never wasted, and the work belongs elsewhere.

The claim can be tested today, on trajectories of agents that others have published, without a line of TRAMA. The study gives a ceiling: what an ideal surface would have saved on work that was actually done. It was the fifth of the things still open in [TRAMA-00, "Decisions"](../../spec/TRAMA-00-Principles-and-Scope.md), and it decides "how much of the work goes to the tool surface". The creator has since decided it; his answer is under "What was done".

## Read first

- [docs/eval/README.md](../eval/README.md), "How measuring starts": the paragraph on a study with nothing built.
- [ADR-0020](../../spec/adr/0020-a-code-first-tool-surface.md), "Context" and "Consequences and risks".
- Annex [G](../../docs/research/annexes/G-Edits-context-and-code-actions.md) §4.3 and §5: what is already known about full contexts, repository maps and tool output.

## What exists today

- No measurement of reading in this repository.
- **Step 1 is done.** The reviewer's source (`docs/review/_records/round-5/DA.md`, F5) is Wang et al., *SWE-Pruner: Self-Adaptive Context Pruning for Coding Agents*, arXiv [2601.16746](https://arxiv.org/abs/2601.16746), read at source in its v4 (7 May 2026, CC BY 4.0). VERIFIED in the body:
  - Fig. 2: mini-SWE-agent with Claude Sonnet 4.5 on SWE-bench Verified; actions classed as read, execute or edit; reads take 76.1% of tokens, execute 12.1%, edit 11.8%. Appendix A, Fig. 5: GLM-4.6, reads 67.5%. A read is "file and directory inspection operations such as cat, grep, and head"; no full list, and appendix D classes `sed` as editing although the case studies use `sed -n` to read. The paper does not say whether the share is of input, output or all tokens, how many instances it covers, or whether it is the run of Table 1.
  - Table 1 (500 instances, mini-SWE-agent, average per instance): Sonnet 4.5, 51.0 rounds, 0.911M tokens, 70.6% solved; GLM-4.6, 49.3 rounds, 0.791M, 55.4%. With the pruner, tokens fall 23.1% and 38.3%, with success up 1.4 and 1.2 points; that is pruning together with a changed prompt, end to end, not a measure of what reads return. Appendix E, Fig. 7 gives other reductions (39.2% and 43.6%) that the paper does not reconcile with Table 1.
  - ADR-0020's sentence now says what was read. The reviewer's figures matched, except that the 76.1% is in Fig. 2, not Table 1.
- **Step 2 is done.** The creator chose one collection, and one pair of scaffolds on the same model. A cross-check on a second collection is left until the project is more solid.
  - Used: `nebius/SWE-rebench-leaderboard-trajectories`, config `python_spring2026`, revision `ed7fa382d5a6bbdd1524a0fde184f76fc88982e8`, CC BY 4.0 (VERIFIED, card and API). It has 110 Python tasks from 2026 and 36 agent configurations. Every tool call keeps its input, and each trajectory carries `resolved` and `model_patch`; the gold patch joins by `instance_id` to `nebius/SWE-rebench-leaderboard`. The publisher cuts tool results over 64 KB to the first and last 32 KB and flags the trajectory. Built-in CLI system prompts are not recorded; this study does not count them.
  - The pair: `claude-code-cli/claude-opus-4-8/effort-xhigh` (139 of 220 runs resolved, 76 tasks) against `swelike-py/claude-opus-4-8-xhigh-tools-2026` (311 of 550, 74 tasks). **67 tasks were resolved by both** (MEASURED, `python3 tools/studies/reading/tasks_resolved.py` with the two names).
  - Why Opus 4.8: the creator asked for the newest Opus. There are no public trajectories of Opus 5.5; the collection's newest Claude are Opus 5 (in swelike-py only) and Fable 5 (in the subset `multilingual_2026_07`, which the creator set aside for now). Opus 4.7 was considered first and dropped for this reason.
  - The draw is paired, a deviation from "fifty of each": 50 tasks from the 67, with one resolved run of each scaffold per task, so that the two agents are compared on the same tasks.
  - Set aside, after a survey checked at source: `SWE-bench/experiments` (mini-swe-agent and OpenHands on SWE-bench Verified; no licence at all; the cross-check the creator deferred); `nebius/SWE-agent-trajectories` and `nebius/SWE-rebench-openhands-trajectories` (CC BY 4.0, older models); `SWE-Gym/OpenHands-Sampled-Trajectories` (no licence on the data); `SWE-bench/SWE-smith-trajectories` (synthetic bugs, empty patches among resolved rows); a JetBrains collection whose steps were routed by a model that saw the gold patch.
- **Step 3 is done.** The expectation is [docs/research/data/reading/expectation.md](../research/data/reading/expectation.md), with the creator's thresholds: below 25% by token-turns the surface is a side matter, above 50% it is the main work of stage 1.
- **Step 5 is done.** `draw.mjs` draws as the expectation fixed: seed 7007, the generator mulberry32 written out in the script, 50 of the 67 tasks, paired. Two runs were replaced for a cut tool result, and one task for having no whole run left (MEASURED, `node tools/studies/reading/draw.mjs DIR`). The list is [docs/research/data/reading/draw.tsv](../research/data/reading/draw.tsv). `read.mjs` writes one row per run to [read.tsv](../research/data/reading/read.tsv); both files come out identical when run again.
  - **Read** counts every tool result except `other`: views, searches, command output, mixed commands and what edits printed back. Edits count because swelike-py's editor prints part of the file back, and that text enters the context. `other` (submit, cd, echo, failed Reads, the scaffold's own errors) is 6,544 tokens over the 100 runs.
  - Per run, as median, quartiles and range (MEASURED, `node tools/studies/reading/read.mjs DIR`; `o200k_base`):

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

  - Paired by task, Claude Code reads more than swelike-py in 21 of the 50 tasks, and the median of its read over swelike-py's is 0.84. Command output is larger than code viewed in 7 of the 100 runs (MEASURED, the same command).
  - **Against the expectation**:
    - Code viewed is the largest kind for both scaffolds, as expected. For Claude Code it is above the expected range of 45% to 65%; for swelike-py it is at its bottom.
    - Search is at the bottom of its expected range of 10% to 20% (10.3% and 9.1%). Command output, about 12% for both, is below its expected 20% to 35%.
    - Content read again is within the expected range for swelike-py, but near nothing for Claude Code. Claude Code tells the model, after an edit, that the file is already in its context.
    - What swelike-py's editor prints back after each edit, a fifth of what it reads, was not foreseen.
    - The expectation that Claude Code reads more in total was wrong.
    - Of the two outcomes that would have surprised, command output above code viewed did not happen: its median is far below. The other, a ceiling below 50%, waits for step 6.
- **Step 6 is done.** Three scripts compute needed and the ceilings; the table is [ceiling.tsv](../research/data/reading/ceiling.tsv). Running them again writes it identically.
  - `fetch_repos.mjs DIR` fetches the tasks of `nebius/SWE-rebench-leaderboard` (CC BY 4.0, revision `34d5a58864acf91613740a09ec5d205228dcfa39`, checked by SHA-256). It then fetches each drawn task's repository from GitHub at its base commit, one commit without history: 2.4 GB for the 50 tasks.
  - `needed.py REPO PATCH` lists what was needed, with Python's own `ast` (run with `python3 -I`; Python 3.14.4 here).
  - `ceiling.mjs DIR` counts its tokens and computes the ceilings; `--run ID` prints one run item by item.
  - **"The final change"** is the agent's own patch (`model_patch`): the change that trajectory made. The reference patch of the task is not used.
  - **The rules of needed**, as `needed.py` states them:
    - **Edited**: the full text of the innermost function that a removed line or an insertion falls in, with the signatures of the functions and classes around it. Nested classes and functions count as definitions.
    - **Edited, outside functions**: a change inside a class but outside its methods needs the class's signature and the lines removed. A change at the top of a module needs the lines removed.
    - **Added code** is written, not read. It needs the signature of the existing class it lands in.
    - **Referenced**: the signature and docstring of every definition of the starting code named by an edited function or by the code added (outside functions, only on the lines added). Names are resolved through the same module, the repository's imports, module aliases, `import *` and `self.`/`cls.` methods, up to three hops.
    - **Callers**: the signature of every function that calls, by name, an edited function whose signature changed. A constructor's callers are found by its class's name; other special methods have none. Callers inside an edited function are already counted.
    - **Other files**: in a file that is not Python, the lines removed.
    - **Tests**: the agent's last test run, cut to its failures, or to its summary line when nothing failed. A run sent to the background is followed to the output the agent last read.
  - **Token-turns of needed**: the code needed is counted as shown at the first step, where an ideal surface that knows the change would show it. It is therefore sent once for every later step. The test output counts at the step of that last run. This placement gives the lowest ceiling by token-turns that the definition allows, and is why that ceiling comes out below the one by tokens.
  - **Hand checks**: three runs, each list read beside the agent's patch and the starting code, definition by definition. The question was the task's: is every edited definition in needed, and is anything there that should not be?
    - The three: Claude Code's run 1 on `pypa__build-1027`; swelike-py's `c7f33ea6-6628-41c4-882f-62a3b64798db` on `tobymao__sqlglot-7187` (nested classes); Claude Code's run 1 on `pgmpy__pgmpy-3137` (a signature changed, so callers count, and a test run sent to the background).
    - The extremes of the table were also read: `apache__iceberg-python-3295`, `oemof__tespy-921`, `youssofal__mtplx-21`, `stanfordnlp__dspy-9478_interface`, `pandas-dev__pandas-64796`.
    - Faults found and fixed before this commit:
      - A change that only added code needed nothing, so references from added code and the signature of the class it lands in were added to the rules.
      - Nested classes counted whole: 22,674 tokens for one sqlglot method.
      - A nested function counted as its outer one: 10,468 tokens of a FastAPI factory.
      - An insertion after a blank line was missed.
      - Every line of an added block was placed by its own indentation, so a new method's body fell inside the method before it.
      - The test output's last line was not its summary.
      - Test output sent to the background was not followed.
      - Names re-exported through a package, a module alias or `import *` were not resolved.
      - One added entry in a large literal at module level pulled in the references of the whole literal: 53 classes in dspy.
      - A caller inside an edited function was counted twice, and so was a decorated class's signature.
    - Left as limits of the rules, for the annex: calls through `super()` and class attributes are not followed, so needed is lower and the ceiling higher. Docstrings of large libraries dominate some runs: `date_range` of pandas is 2,477 tokens.
  - **Result** (MEASURED, `node tools/studies/reading/ceiling.mjs DIR`; `o200k_base`; per run, median, quartiles and range):

    | | Claude Code | swelike-py |
    |---|---|---|
    | Needed, tokens | 1,653 (489 to 2,481; 139 to 7,177) | 719 (343 to 1,812; 32 to 7,149) |
    | of which edited | 721 | 454 |
    | of which referenced | 519 | 108 |
    | of which test output | 12 | 13 |
    | Ceiling by tokens read once | 92.9% (84.7% to 96.0%; 52.4% to 99.0%) | 95.9% (91.2% to 97.6%; 65.4% to 99.8%) |
    | Ceiling by token-turns | 89.1% (77.4% to 94.5%; 33.6% to 98.5%) | 93.2% (87.1% to 96.2%; 47.8% to 99.8%) |

    No run needed more than it read, and every change was read as Python.
  - **The rule of the expectation**: the median ceiling by token-turns is above 50% for both scaffolds. The expectation's rule therefore recommends that the tool surface be the main work of stage 1. The decision is the creator's.
  - **Against the expectation**:
    - Both ceilings are higher than the 80% and 85% expected.
    - The ceiling by token-turns is lower than the one by tokens, not higher, because of where needed is placed.
    - Claude Code's ceiling is 3 to 4 points below swelike-py's, not above. One visible reason: swelike-py's prompt forbids adding or changing tests (VERIFIED, its system prompt in the trajectories), while Claude Code's patches add them. The code they add names more of the repository: the median of referenced is 519 tokens against 108.
    - Read the number with the expectation's warning in mind: it bounds what a surface knowing the change in advance would save on reading, for Python repositories. It is not a saving TRAMA will bring.
- **Step 7 is done.** The report is [annex K](../research/annexes/K-The-ceiling-of-reading-less.md).
  - The paragraph in [docs/eval](../eval/README.md) gives the result.
  - [ADR-0020](../../spec/adr/0020-a-code-first-tool-surface.md), "Context", says what was measured.
  - Row 5 of TRAMA-00's "Still open" table is marked answered. The decision it leads to stays the creator's.
  - DIRECTION.md, AGENTS.md and before-implementation.md no longer call the study pending.
  - `ceiling.mjs` also prints three things for the annex: the runs below the expectation's thresholds, the comparison paired by task, and how many changes touch a test file.
  - From a fresh clone, `draw.mjs`, `read.mjs` and `ceiling.mjs` write the three tables byte for byte.
- **The creator's answers**, after step 6. He asked for "whatever is most comfortable to scale".
  - The pair stays as measured: Claude Code at xhigh against swelike-py named xhigh. Changing the pair is a change of `CONFIGS` and a rerun.
  - The change measured against stays the agent's own patch. That works for any trajectory, with or without a reference patch.
- **Questions left for the creator, and his answers**:
  1. When public trajectories of Opus 5.5 appear, is the study rerun on them, or does it stand with Opus 4.8?
     - **It stands with Opus 4.8, and it is rerun when public trajectories of Opus 5.5 exist.**
     - His reason: a result of 89% and 93% will not cross the threshold of 50% by a change of model, so the rerun cannot change the decision.
  2. The decision the rule recommends: how much of stage 1 goes to the tool surface.
     - **The main work of stage 1, with two limits.** It is recorded in [TRAMA-00, "Decided by the creator"](../../spec/TRAMA-00-Principles-and-Scope.md) and in [ADR-0020](../../spec/adr/0020-a-code-first-tool-surface.md).
     - **The figure is a ceiling, not a saving.** It says where to put the effort; it promises no number.
     - **The surface cannot come first.** It answers questions about definitions and names, so it needs the tree (T-003) and the resolution of names (T-005). Then the smallest surface (search, show the card, read a definition) is measured before it grows.
     - His reason for it: code viewed is the largest part of what is read (70% and 45% by scaffold), and command output about an eighth, so the surface aims at the large part.
- **Step 4 is done.** The scripts are in Node, because the tokenizer pinned in T-001 is the JavaScript one and `hyparquet` reads the parquet files without native code. What they import is pinned in `tools/studies/reading/package.json` and its lock, apart from the tools of the checks. For step 6, the definitions in Python files can be found with Python's own `ast` module, run with `python3 -I`, while the counting stays in Node.
  - `fetch.mjs DIR` downloads the 37 parquet files of the subset at the pinned revision, about 500 MB, into a directory outside the repository; it refuses one inside. Each file is checked against the size and SHA-256 that the Hub lists for that revision. It then writes the pair's 770 runs to `DIR/pair.jsonl`. It reproduces the counts of step 2: 139 of 220, 311 of 550, and 67 tasks resolved by both (MEASURED).
  - `events.mjs DIR --run ID` prints the table of events of one trajectory (step, steps after it, tool, kind, file, lines, tokens, tokens read again). `--survey` runs the rules over every run and prints the checks below. `events.test.mjs` holds 27 cases for the rules on shell commands; all pass.
  - **A step** is one response of the model. It starts at the first event of the assistant after a tool result, so parallel calls share a step. Every check passes: in all 550 swelike-py runs the steps equal the model calls the scaffold reports, and in all 220 Claude Code runs the tool calls equal its `num_turns` minus one, per finished attempt (MEASURED, `--survey`). Claude Code's `num_turns` counts calls, not steps, so it cannot check the steps. Claude Code's `final_message` repeats its last message after the attempt ends and is not a step. swelike-py's `final_message` comes with its call to `submit` and is part of that step. A second attempt of Claude Code (5 of 220 runs) resumes the same session when a background command ends, and stays in the same trajectory.
  - **Kinds**, for a shell command:
    - Kinds come from the tool. For a shell command they come from its programs.
    - A pipeline takes the kind of its first command, unless a later command is more than a filter.
    - A compound command whose parts are of different kinds is `mixed`, reported apart instead of guessed.
    - Silent file operations do not decide the kind: `rm`, `sed -i`, `tar`, or a redirect into a file.
    - The output file of a background command is `run`, whether read with Read or with `tail`.
    - What an edit prints back is `edit`. swelike-py's editor prints a window of up to 100 lines after each edit; Claude Code prints one line.
  - **Kinds**, for swelike-py and for errors:
    - swelike-py runs the `command` argument whatever the tool is called. The model sometimes calls tools that do not exist, such as `open` or `edit_file`; their commands are sorted like any other.
    - A failed command of swelike-py is counted by the output its error quotes.
    - Errors of the scaffold itself, and failed Reads, are `other`. One result in 770 runs has no call: swelike-py refusing several calls in one step. It is in a run that was not resolved.
  - **Read again**: a line of a file counts as read again when the same text was already shown for that file. Lines are counted with multiplicity, so a line moved by an edit still counts, and a blank line counts again only as often as it was shown before.
  - **Hand checks**: three trajectories, chosen to cover the rules rather than drawn. Each table was read beside the raw record, row by row: kind, file, lines, tokens read again and steps.
    - The three: Claude Code's run 0 on `pypa__build-1027`; swelike-py's run `35ca7fd0-c57b-453d-8a66-693d03fc769c` on the same task; Claude Code's run 0 on `ultraplot__ultraplot-696`, which has parallel calls, two attempts, a monitor and output read from the background.
    - They found seven faults, all fixed before this commit:
      - `final_message` counted as a step;
      - `num_turns` taken for steps;
      - unpacking with `tar` counted as running;
      - a failed Read counted as a view;
      - `cd X && sed -n …` lost its file;
      - background output read with `tail` counted as a view;
      - the publisher's redaction `<home>` parsed as a redirect.
    - A fourth look found nothing: swelike-py's windows (`goto`) and failed commands, in other runs.
  - **What the table cannot see**, for the annex:
    - Whether a context was compacted. No event records it, and token-turns assume nothing left the context.
    - The built-in system prompts of Claude Code.
    - How a `mixed` command's output divides between its parts. Over all 770 runs, resolved or not, `mixed` is 3.2% of the tokens of results for Claude Code and 7.9% for swelike-py (MEASURED, `--survey`). That is a check of the rules, not a figure of the study, which counts the drawn runs.
- **Leads that were not used**:
  - SWE-Pruner's own trajectories (Sonnet 4.5 and GLM-4.6, mini-SWE-agent, the 500 instances) are on Google Drive, linked from the README of https://github.com/Ayanami1314/swe-pruner (code under MIT). No licence is stated for the trajectories; not downloaded.
  - ContextBench (arXiv [2602.05892](https://arxiv.org/abs/2602.05892)): gold contexts judged by annotators for 1,136 tasks, 512 in Python, drawn from SWE-bench Verified and three other sets, at https://huggingface.co/datasets/Contextbench/ContextBench (the card states no licence; code under Apache-2.0 at https://github.com/EuniAI/ContextBench). It publishes no trajectories. Its gold context could check the mechanical "needed" of this task, which stays the definition.
- The project's rule for acting on a number: only differences above a quarter.

## The question, made exact

For one trajectory that ended in a correct change:

- **Read** is every token that entered the context as the content of the repository or as the output of a command: views of files, results of searches, listings, logs of tests and builds. The agent's own writing and the task statement are not counted.
- **Needed** is what an ideal surface, knowing the final change in advance, would have had to show: the full text of every definition the change edits; the signature and documentation, not the body, of every definition those edited definitions refer to; the signature of every definition that refers to an edited one whose signature changed; and the output of the last run of the tests, cut to the failures.
- **The ceiling** is one minus needed over read.

It is a ceiling and not an estimate: a real surface does not know the change in advance, and an agent has to look before it knows where to look. The study says so wherever it gives the number.

Three numbers are reported, because they answer different things:

| Number | What it says |
|---|---|
| Ceiling by tokens read once | How much less would have entered the context |
| Ceiling by token-turns: each token read counted once for every later turn of the trajectory | How much less would have been re-sent. A token read early is paid for at every turn after it, at whatever a provider charges for repeated input |
| Share of read tokens by kind: code viewed, search results, command output, and the same content read again | Where the reading goes, and so which part a language can touch. A language's surface can replace views and searches; it does not shorten the log of someone else's test suite |

## What to deliver

1. **`docs/research/annexes/K-The-ceiling-of-reading-less.md`**, in the form of the other annexes: the sources with their licences and revisions; the definitions above; the three numbers with their spread across trajectories; what the study cannot see; every statement tagged.
2. **The study the reviewer cited, read at its source**, with its figures stated as it states them, and ADR-0020's sentence corrected to say what was verified.
3. **`tools/studies/reading/`**: a script that fetches a pinned revision of each collection into a directory outside the repository; one that turns a trajectory into a table of events (turn, kind, file, lines, tokens); one that computes needed and the three numbers. Each prints what it did, so that a figure in the annex is MEASURED by a command the annex gives. What they depend on is pinned in a requirements file of their own, apart from the gate's.
4. **`docs/research/data/reading/`**: the derived tables (one row per trajectory), the list of trajectories drawn with the seed, and `expectation.md`, committed before the first number is computed. No raw trajectories.
5. **One paragraph in [docs/eval/README.md](../eval/README.md)** replacing the description of the study with its result, and the row of TRAMA-00's "Still open" table marked as answered, with the annex. The decision that follows stays the creator's.

## Choices made here, and why

- **Trajectories that succeeded, from at least two different agents, fifty of each, drawn by a seed.** A failed trajectory has no known change to measure need against. Two agents, because how much is read is partly a property of the scaffold: a number from one would be a fact about that scaffold. Fifty each is coarse on purpose; the rule is the quarter, and the spread across trajectories will say whether fifty supports it.
- **"Needed" is defined by the change, mechanically.** The alternative is to judge, view by view, whether the agent could have done without it; that is a reader's opinion and would not come out the same twice. The definition used errs towards a high ceiling, which is why it is called one.
- **Signatures for what is referred to, bodies for what is edited.** That is exactly the promise of ADR-0020 ("signatures before bodies"), so the ceiling measures that promise and not some other.
- **Token-turns beside tokens.** The leading pillar is what each iteration adds to the context and how many iterations there are; a token that enters at turn three of forty costs far more than one that enters at turn thirty-nine. Counting only once would hide the part of the saving that grows with the length of the work.
- **One named offline tokenizer for everything**, one of those pinned in T-001. The study compares shares within a trajectory, which no reasonable tokenizer changes much; the annex names it with every figure.
- **Finding definitions with a syntax-tree library for the language of the repositories**, not with a model. The measurement has to be reproducible by a command.
- **Raw data stays out of the repository.** It is large, it belongs to others, and a pinned revision with a fetch script reproduces it. What is derived is small and is the project's.
- **The expectation is written first**, as for every measurement here. For this study it should say what share would make the tool surface the main work of stage 1 and what share would make it a side matter, before either is known.

## Out of scope

- Building any part of the surface, or simulating an agent with one.
- Explaining why agents read what they read.
- Repositories in TRAMA: there are none. The ceiling is for the languages of the public tasks, which will mostly be one dynamic language; the annex says what that does and does not carry over.

## Steps

1. Find the reviewer's source in `docs/review/_records` and read it at its origin.
2. Find the public collections of trajectories. For each candidate confirm, at the source: the licence; that full tool outputs are present and not truncated; that the outcome of each task and the correct change are available; which agents and models produced them. Choose two agents. Record what was set aside and why.
3. Write and commit `expectation.md`.
4. Write the fetch script and the event table. Check the event table by hand on three trajectories, reading the raw record beside it.
5. Draw the hundred trajectories. Compute read and its shares by kind first: these need no notion of "needed" and are a result on their own.
6. Compute needed, then the ceilings. Check three trajectories by hand again: for each, is every edited definition in "needed", and is anything there that should not be?
7. Write the annex, the paragraph in docs/eval and the correction in ADR-0020. Run the checks.

## Done when

- The annex states the three numbers with the median and the range across trajectories, per agent, and gives the command that prints each.
- Running the scripts from a fresh clone, with only the fetch step touching the network, reproduces the derived tables exactly.
- `expectation.md` is in a commit older than the commit that adds the first derived table.
- The six hand checks are described in the annex, including anything they found.
- The sentence in ADR-0020 marked as not read at source is gone, replaced by what was read and what was measured.
- The annex has a section "What this cannot see" with at least: the agent's need to look before it knows; one language; tasks of one kind; scaffolds that already limit what a view returns.
- The checks pass.

## Risks

- **No collection has untruncated tool outputs under a licence that allows this use.** Then measure what can be measured (the shares by kind and the re-reading, which need less) and say that the ceiling could not be computed and what data would allow it. Do not estimate it.
- **The scaffold already shows files in windows of a fixed number of lines**, so "read" is lower than for an agent that opens whole files. Report per agent; do not pool.
- **The ceiling comes out low**, below a quarter. That is the most useful result this study can have: by the project's own rule, even a perfect surface would be within noise, and the creator should hear it before stage 1 is planned around ADR-0020. Report it as plainly as a high one.
- **The ceiling comes out very high**, and it is tempting to quote it as the saving TRAMA will bring. It is an upper bound on one part of the cost for another language. The annex's first paragraph says so.

## Report

The pull request says: the collections used and set aside; the three numbers per agent; what the hand checks found; the expectation against the result; the one sentence for the creator about how much of stage 1 the surface deserves, or that the data does not say.
