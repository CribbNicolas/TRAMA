# T-009: The runner, and the first run of the yardsticks

| | |
|---|---|
| Stage | 0.5 |
| Depends on | T-008 (the tasks and the driver), T-001; T-016 part B before the first run, since vectors added after it would change the ruler |
| Needs the creator | nothing more: his answers and the size of the first run are below |
| Size | medium: one session to build, a second to run and report |

## Why

This is the instrument every later figure comes from, and its first use is on languages that already exist. One frontier model solves the tasks of T-008 in Python and in Rust, in a short loop of attempt and correction, and every call is recorded.

Running the yardsticks before TRAMA has three uses. It gives the numbers TRAMA will be divided by. It tests the instrument where the answer is roughly known: a published study has the same kind of model spending 1.16 to 1.36 times the output tokens in Rust that it spends in Python, and solving nearly everything in both ([docs/eval](../eval/README.md), "What the evidence predicts"); an instrument that finds something very different is suspect before it is trusted on a new language. And it measures how wide its own result is, which decides whether "only differences above a quarter are acted on" can be applied at this size at all.

## Decided by the creator: the calls go through Claude Code

The model is called through Claude Code in its non-interactive mode, under the creator's plan, and not through the API with a key. His reason: whatever instructions Claude Code adds are added to every call in every language, and the tests compare languages with each other.

What that holds for, so that no figure is read for more than it says:

- **It holds for tokens generated**, the measure that matters most: the model's output is counted the same way whatever surrounds the prompt.
- **It holds for what a correction adds**, because that is a difference between two calls of one conversation and the fixed part cancels.
- **It does not hold for a ratio of raw input tokens.** A fixed amount added to both sides pulls any ratio towards one. So input is never reported as a ratio between languages without the fixed part subtracted, and the fixed part, "the floor", is measured and written into the protocol.
- **It ties a run to a version of Claude Code.** What is added can change from one release to the next. Two runs are compared only if they were made with the same version, or if the floor measured in both is the same.

## Read first

- [docs/eval/README.md](../eval/README.md), "How measuring starts" and "What the evidence predicts".
- T-008, for the task files, `drive.py` and `protocol.json`.
- [TRAMA-00](../../spec/TRAMA-00-Principles-and-Scope.md), "How they are read" under the pillars: the second pillar is two numbers.
- Claude Code's own documentation, at the source and for the installed version: "Run Claude Code programmatically" and the CLI reference.

## What exists today

- **The runner is built** (steps 1 to 3, 5 and 6). It calls no model in its tests.
  - `tools/eval/run.py` has the commands `calibrate` and `cells`. It uses `tools/eval/cell.py` for one cell, `tools/eval/box.py` for the box, `tools/eval/providers/` for `claude_code` and `scripted`, and `tools/eval/summarise.py`.
  - The prompts are in `docs/eval/prompts/`, and the box, model, loop and size of a run are in `protocol.json`.
  - Inside the box, a program called the reporter runs the candidate and prints what came back. The box holds no expected value: the verdict is given outside it, by `drive.py`, which works the same way since. A candidate that prints a verdict, writes to the box's output or rewrites the reporter can only change the values reported, and never sees the ones they are compared with.
  - A wrong example is shown with the value it got, as each language's tests show it (`repr` in Python, `{:?}` in Rust). A Rust candidate's own `fn main` is renamed, since the reporter brings one.
  - `tools/eval/test_runner.py` checks, in the CI job `runner`, every item of "Done when" that needs no model. It also checks the provider `claude_code` against a stand-in for `claude`.
  - What is left is the creator's machine: the calibration (step 4), the expectation and the run (steps 7 to 9).
- After T-008: twenty tasks in two sets (eleven fixed, nine held back; [SELECTION.md](../eval/tasks/SELECTION.md) says why not twelve and twelve), a driver that judges a candidate file case by case without printing expected values, reference solutions in both languages, and a protocol file with the toolchains.
- No code that calls a model. No recorded run. No prompt texts for a plain conversation.
- The creator's decisions that bind this task ([TRAMA-00, "Decisions"](../../spec/TRAMA-00-Principles-and-Scope.md), "Measuring"): one frontier model to start, Opus 5.5 at high effort or Fable 5.2 at normal; Python and Rust first; the expectation written before each run; only differences above a quarter acted on.
- **A pilot that needs nothing built**: `tools/eval/pilot.py`. Twelve calls through Claude Code (four of calibration, then two small tasks in Python and Rust, a first attempt and one change each); it runs no code the model writes, so it needs no Docker. It prints what a call costs, whether usage on a continued conversation is per call or a running total, the floor, and the projection of the first run against its ceiling. The creator asked for it so that the size of the first run is decided on a measurement. It was tested against a stand-in for the command; it could not be run where this file was written, because Claude Code was not signed in there.
- What a call costs at those settings, as the pilot measured it on the creator's machine: about 1,000 output tokens for a first attempt and 1,450 for a correction, 11 seconds a call, a floor of 1,913 input tokens (see "The size of the first run"). The plan's figure of 1,500 output tokens per call was an assumption and is replaced by these.
- Read again for version 2.1.348 when the runner was written (step 3), at the same two pages and in `claude --help`:
  - **`--safe-mode`** starts with every customisation of the machine left out: CLAUDE.md, skills, installed plugins, hooks, MCP servers, custom commands and agents. The login, the model and the built-in parts work as usual. `claude_code` uses it, so that nothing of the user's own setup reaches the model.
  - **The pages do not say** whether CLAUDE.md, memory, hooks and plugins still load under `-p` with `--system-prompt` and without that flag.
  - `--tools ""` removes the built-in tools, but not tools from servers; `--strict-mcp-config` leaves those out.
  - `total_cost_usd` under `--resume` is the conversation's running total. The pages say nothing of `usage`. The calibration settles both by trial: a long answer, then a one-word answer that continues it. A figure of the second call alone is well below the first's, and a running total cannot be.
  - `--max-turns` is no longer listed in `claude --help`. The runner still passes it, as the pilot did; if the installed version refused it, the calibration's first call would fail, at no cost. It is then removed: with no tools the model has no way to take a second turn (the creator).
  - `--resume` finds a session by its id from any directory.
- About Claude Code, VERIFIED at `code.claude.com/docs/en/headless` and `code.claude.com/docs/en/cli-reference` when this file was written (version 2.1.347 was the one at hand):
  - `claude -p` runs one prompt without a terminal; `--output-format json` returns one object with the answer in `result`, the session's id, usage, and `total_cost_usd` with a breakdown per model. The cost is an estimate made by the client. **When a conversation is continued, the cost reported is the total of the whole conversation**, earlier calls included.
  - `--resume <session id>` continues a given conversation, from any directory.
  - `--model` takes an alias or a full name; `--effort` sets the effort level; `--tools ""` removes every built-in tool; `--strict-mcp-config` loads no configured server; `--system-prompt` replaces the whole default prompt; `--max-turns` limits the turns; `--setting-sources` chooses which settings are loaded.
  - **Without `--bare`, a run loads what an interactive session would**: hooks, skills, servers, memory and the `CLAUDE.md` of the working directory and of the user. **`--bare` does not use the plan's login**, so it is not available here.
  - A run exits with a code other than 0 when it fails, and prints the failure as its result.
  - If the variable `ANTHROPIC_API_KEY` is set, Claude Code uses that key and bills the API instead of the plan (`support.claude.com`, "Use Claude Code with your Pro, Max, or Ultra plan").

## What is measured

One **cell** is a task, a language and a sample number. A cell is one conversation:

1. The model is given the statement, the signature in that language and the three examples, and asked for one complete file.
2. The driver builds the file and runs the **examples** only. If they all pass, the loop ends.
3. Otherwise the same conversation is continued with the output of the toolchain or of the driver, cut to a fixed bound, and a request for the complete file again. At most four attempts.
4. Whatever the loop ended with is judged once by the **hidden vectors**. That verdict, `solved` or not, is never shown to the model. Two fixed tasks also carry added vectors (`docs/eval/tasks/added`, T-016 part B): `drive.py` runs them after the source's and prints `added: K of N ok`, which the runner records beside the verdict and never inside it.

From what Claude Code reports for every call, in the order of what leads the project:

| Measure | How it is taken |
|---|---|
| Attempts to pass the examples | counted per cell |
| What a correction adds to the context | all input of a call (new, written to cache, read from cache) minus all input of the call before it: the previous answer plus the feedback |
| Tokens generated | output tokens of every call of the cell, reasoning included |
| Solved | the hidden verdict, on the source's vectors; the added vectors' count beside it, reported apart |
| Cost | Claude Code's own estimate, beside the tokens and never instead of them; under a plan it is what the same calls would have cost, not what was paid |

**The first run is small on purpose**: the fixed set only, two languages, two samples. That is 44 cells, and about 59 calls if one cell in three needs a correction. See "The size of the first run".

## What to deliver

1. **`tools/eval/run.py`**: runs a list of cells and writes a run directory. It takes the set, the languages, the number of samples, a run id and a limit on calls for this sitting. It resumes: a cell already recorded is not called again; a cell that was interrupted is thrown away and started over, and counted as thrown away.
2. **`tools/eval/providers/`**: one module per way of calling a model, each with one function: model, effort, system text and the conversation so far in; the answer, the usage of **that call alone** and the model reported out. Two of them: `claude_code`, and `scripted`, which replays answers from a file and is what the tests use.
3. **How `claude_code` calls**, so that the model is in a plain conversation and can see nothing but the prompt:
   - every call starts from a new, empty directory outside the repository, so that no `CLAUDE.md`, skill or file of the project is loaded and nothing of the tasks, least of all the solutions and the hidden vectors, can be read;
   - no tools, no servers, one turn, the system text replaced by the protocol's;
   - the prompt is passed on standard input; a correction continues the session by its id;
   - the raw object of every call is stored as it came.
4. **The calibration**, a command of its own, run before any cell and whenever the version of Claude Code changes. It establishes by trial, and writes into the run directory: whether usage on a continued conversation is reported per call or as a running total (the documentation says the cost is a running total and does not say it of usage); the floor, which is the input of a call whose prompt is one word; that a second identical call reports the same floor.
5. **`docs/eval/prompts/`**: the system text and the two user texts (first attempt, correction), the same for every language but for its name. They are short, they do not mention TRAMA, and they are part of the protocol: a run records their hash.
6. **Candidates run in a box.** The runner executes model-written code only through `docker run --network none`, with a read-only root, a temporary working directory, limits on memory, processes and time, and an environment emptied of everything. The images are pinned by digest in `protocol.json`. There is no flag that turns this off.
7. **Three refusals built into the runner.** It does not start if `ANTHROPIC_API_KEY` is set; if `docs/eval/runs/<run id>/expectation.md` is not in the last commit, unchanged; or if Docker is not there. It stops if the version of Claude Code changes during a run.
8. **`tools/eval/summarise.py`**: from a run directory, `SUMMARY.md`: per language, the five measures; the ratio of Rust to Python per measure, as the geometric mean over tasks of the per-task ratio, **with its 95% interval and the number of tasks the spread asks for** (see "Reading the result"); the same ratio between samples of one language, as the run's own noise; the floor; for the held-back set, totals only.
9. **`docs/eval/protocol.json`, completed**: the way of calling, the version of Claude Code, the model and effort (Opus 5.5 at high), attempts, samples, the bound on feedback, image digests, the ceiling on output tokens and the calls per sitting, the URLs of the documentation read.
10. **The first run**, in `docs/eval/runs/<run id>/`: `expectation.md` committed before it; the calibration; `calls.jsonl` (one line per call: cell, attempt, the hash of what was sent, the raw object returned, the time taken); `verdicts.jsonl`; a copy of the protocol; `SUMMARY.md`.
11. **A section in [docs/eval/README.md](../eval/README.md)** with the result, in the plain terms of the report below, tagged MEASURED and naming the run.

## The controls

- **The known answer.** `expectation.md` states, before any call, what the published figures predict for the ratio of Rust to Python in tokens generated and for the solved rates, and what this run would have to show for the instrument to be doubted. It also states **the range a true ratio of 1.3 gives at 44 cells**, found by running `summarise.py`'s analysis on simulated cells with that known ratio, as the census protocol does. [Round 13](../../research/claude/round-13.md) gives 0.90 to 1.86 when a correction falls on a cell at random, and 0.84 to 1.99 when it belongs to the task. A result inside that range is the instrument working, not a finding.
- **A language against itself.** The ratio of sample 1 to sample 2 of Python, and of Rust, on tokens generated and on attempts. It is reported as the run's own noise, and it decides nothing. It cannot see the spread that blurs the ratio, which is how much the ratio changes from one task to another, and in round 4's programs that spread is more than four times the one between samples (round 13).
- **The floor is flat.** The calibration is repeated at the end of the run; if the floor moved, something in the surroundings changed during it and the report says so.
- **The scripted provider.** Fed the reference solutions, the runner reports every cell solved in one attempt; fed solutions with one line broken, it reports the corrections it was scripted to make. This runs in CI on every pull request and calls no model.

## Reading the result

Decided by the creator after [round 13](../../research/claude/round-13.md), which simulated this run from the pilot's figures and round 4's programs. It does not change the size or the ceiling of the run, only how its result is read.

- **The ratio is reported with an interval**, made from the same cells at no extra call. The interval is the geometric mean over tasks of the per-task ratios, times or divided by the factor that Student's t with ten degrees of freedom gives for their spread.
- **A difference of more than a quarter is acted on only when the interval lies wholly on one side of 1.**
- **When the interval is wider than a quarter either side**, the report says that this size does not resolve the creator's rule. It also says how many tasks the spread asks for: twice the standard deviation of the per-task log ratios, over the logarithm of 1.25, squared. `summarise.py` computes it with the same Student's t as the interval: the fewest tasks whose interval, at that spread, would be no wider than a quarter. This is the same figure for many tasks, and it never asks for fewer tasks than a run that did not resolve has.
- **More is bought with tasks, not samples.** A third sample would cost 22 cells and leave the interval almost where it was; nine more tasks narrow it clearly (round 13). Tasks are scarce, though: T-008 found 20 in all. So the first run may measure the instrument more than the languages. When it does, its report says so in those words, and a larger run is the creator's to approve.

## Choices made here, and why

- **The loop runs on the examples and the hidden vectors judge once.** A loop fed by the hidden verdict would measure how well a model searches against an oracle no agent has. A model with a statement and a few examples it can run is the situation an agent is actually in.
- **A plain conversation, with every tool removed.** Stage 0.5 asks whether a model can write the language and what a correction costs. Left with its tools, the model would run the code itself, a different number of times in each cell, and the runner could no longer say what a correction is. An agent with tools is stage 1, where one scaffold is fixed for every language.
- **The default system text is replaced, although the creator's point would allow keeping it.** It costs one flag, it makes the floor small, and a small floor is one that matters less when it moves between versions. What still surrounds the prompt after that is the same for every language, measured, and reported.
- **An empty directory outside the repository for every call.** This is not tidiness. The repository holds the reference solutions and the hidden vectors of every task, and a session started inside it loads the project's instructions and can be given its files. A result obtained that way would be worthless and would look fine.
- **Calibration by trial, not by reading.** Whether usage is per call or a running total decides every number in the report, and the documentation settles it for cost only. Two calls and a subtraction settle it for the installed version.
- **The complete file on every attempt.** At this size a patch format would be one more thing a model can get wrong, differently per language.
- **Feedback is the toolchain's own output, cut at sixty lines and four thousand characters**, with a last line saying how much was cut. What `rustc` or a Python traceback puts in front of a model is part of what those languages cost, and it is the thing TRAMA claims to do better; the bound keeps one runaway error from deciding a ratio, and is the same for every language.
- **Counts are the ones Claude Code reports.** They come from the provider's responses. An offline tokenizer is not the tokenizer of a current model, as every table in `docs/research/data/tokens` says.
- **Untrusted code gets no network and nothing of the machine, always.** A model asked for a word counter will almost certainly write one. But the runs now happen on the creator's own computer, logged in to his accounts, and "almost" is not enough there. The box costs a second per run; a flag to skip it would be used the first time Docker was slow.
- **A limit on calls per sitting, and a ceiling on output tokens for the run.** A plan has limits of use, and the creator uses the same plan for his work. The runner does a slice and stops cleanly; the next sitting continues. It never waits and retries on a limit: it stops and says where it is.
- **A pilot inside the run.** The first cell of each language is run alone; the runner prints the projected total against the ceiling and stops for a yes. The assumed cost per call is replaced by a measurement before most of the spending. If the projection is above the ceiling, the run stops there and the creator is told the figure; the session does not raise the ceiling.
- **The fixed set now; the held-back set with TRAMA.** The baseline of the held-back set has to exist before a candidate of the language is measured against it, and not before. Taking it in the same sittings as the TRAMA arm (T-010) halves this run and has a second merit: the two sides of that comparison are then made under the same version of Claude Code, which a baseline taken weeks earlier would not guarantee.
- **Records are committed.** A figure tagged MEASURED has to be recomputable from files in the repository. The project's licence covers them.

## Out of scope

- TRAMA in any form: T-010 adds the arm, its reference text and its judge.
- An agent scaffold, tools, repositories: stage 1.
- A second model, a second vendor, other effort settings: when a result is favourable, as the creator decided.
- Tests of significance beyond the interval of "Reading the result". This line first put intervals out of scope too; round 13 showed that the control between samples could not stand in for one.
- Speed of the solutions.

## Steps

1. Branch after T-008 is merged. Write `scripted` and the runner against it, with the box. Tests: the behaviours under "The controls", and that a candidate which opens a socket, reads the environment or looks outside its directory gets nothing.
2. Write the prompts. Keep each under a hundred words.
3. Read Claude Code's documentation again at the source for the version installed; correct "What exists today" if anything differs. Write `claude_code` and the calibration.
4. Run the calibration once: four calls of one word each. These are the only real calls before the run, and the pull request says so.
5. Write `summarise.py` and run it on a scripted run.
6. First pull request: the runner, reviewed and merged with no cell run.
7. Read "The size of the first run": it is accepted. If the pilot inside the run projects more than the ceiling, stop and tell the creator.
8. On a new branch, write `expectation.md` from the prior in docs/eval and commit it. Run the pilot; read its projection; continue in sittings.
9. Commit the run directory, run `summarise.py`, write the section in docs/eval. Second pull request.

## Done when

- With the scripted provider, `python3 tools/eval/run.py` on the fixed set reproduces a committed summary byte for byte.
- The test of the box passes: no network, an empty environment, nothing readable outside its directory, and a loop that never ends is stopped by the limit and reported as `crashed`.
- Each of the three refusals is shown to refuse.
- A call made by `claude_code` from inside a checkout of the repository still starts in an empty directory elsewhere; the test asks the model to list the files it can see and none is of the project. This is the calibration's context check. It asks the model for everything it was given besides the question, and the runner refuses a calibration whose answer names this project or this machine's setup.
- The calibration's file states, for the version used, how usage is reported on a continued conversation, and the floor.
- The run directory holds one line in `calls.jsonl` for every call made, and the sum of output tokens is under the ceiling.
- `SUMMARY.md` is regenerated from the committed files with one command and does not change.
- docs/eval states the result with the run id and the version of Claude Code, and says for each control whether it held.

## Answered by the creator

1. **The model**: Opus 5.5 at high effort.
2. **The answers of the model are committed** in the public repository.
3. **The machine**: his own, where Claude Code is logged in with his plan and Docker runs. The run is started there, by him or by a session he opens there.

## The size of the first run

Asked by the creator what would be prudent, so as to learn something and move on without a first run that is exhaustive for no reason, and without spending the capacity he iterates with. Proposed by the session, resized after his pilot, and accepted by him as it stands; it is looked at again as the work advances.

| | Value | Why |
|---|---|---|
| Sets | the fixed set, 11 tasks | the held-back set is taken with T-010. T-008 found only two `state` tasks, so the set has 11, not 12 |
| Samples | 2 | the least that lets a language be compared with itself; when more is needed, tasks are added before samples ("Reading the result") |
| Cells | 44 | 11 tasks, 2 languages, 2 samples |
| Calls expected | about 59 | 44 first attempts and a correction for one cell in three; at most 176 if every cell used its four attempts |
| Output per first attempt | about 1,000 tokens | measured by the pilot, below |
| Output per correction | about 1,450 tokens | measured by the pilot: the file is sent again, with the change |
| Output expected | about 67,000 tokens | 44 first attempts and 15 corrections at the measured cost |
| Time in calls | about 11 minutes | 11 seconds a call |
| **Ceiling on output tokens** | **150,000** | twice the projection, because two tasks and one sample fix a figure only within a factor of two. It leaves room for some seventy corrections where fifteen are expected |
| **Calls per sitting** | **35** | two sittings of about six minutes |

**The pilot was run first**, by the creator on his machine, so that this size rests on a measurement. MEASURED by `tools/eval/pilot.py` (twelve calls; two small tasks; Python and Rust; a first attempt and one change each):

```text
2.1.347 (Claude Code) · model opus · effort high
usage on a continued conversation is reported as: PER CALL  (output 22 then 22)
floor (input of a one-line call): 1913 and 1913 tokens
output per first attempt: 1030 tokens (Python 888, Rust 1172)
output per change in the same conversation: 1450 tokens
seconds per call: 11
this pilot: 12 calls, 9922 output tokens on the tasks, client estimate $0.34
projected first run of T-009: 64 calls, 72,648 output tokens = 24% of the ceiling of 300,000; about 12 minutes
```

The pilot's last line projected 12 tasks. With the 11 that T-008 fixed, the same measured costs give about 59 calls and 67,000 output tokens, and `pilot.py` now projects 11.

What it settles and what it does not:

- A call costs about a third of what this file first assumed (3,000 tokens), so the ceiling came down from 300,000 to 150,000 and the run fits in two short sittings.
- **The first run is about seven times the pilot** in tokens generated. Whatever the pilot took from the plan's meter, the run takes about seven times that; if that is too much, the run is cut, fewer samples before fewer tasks, since the interval is made from tasks ("Reading the result").
- Usage on a continued conversation is per call in this version, and the floor is 1,913 tokens and steady. The runner's calibration still checks both, since they belong to a version.
- Rust took 1.32 times the output of Python on first attempts. That is inside the 1.16 to 1.36 of the published study, and it is two tasks and one sample: an anecdote that does not contradict the prior, and nothing more.

The two numbers in bold are the ones the runner enforces. Every other row is an expectation and is corrected by the pilot: after its two cells the runner prints the projection, and the creator sees a real figure before the rest is spent.

## Risks

- **A limit of the plan is reached in the middle of a sitting.** The runner stops at the failed call, throws away the cell in progress and says what is left. Nothing is retried on its own.
- **`ANTHROPIC_API_KEY` is set on the machine** for some other tool. The runner refuses; unset it for that shell. Running with it would bill the API by surprise.
- **Claude Code updates itself between sittings.** The runner stops. Either pin the version for the length of the run, or rerun the calibration and continue only if the floor is the same; otherwise the run starts again.
- **The model answers as an assistant inside a coding tool and not as asked**: it says it cannot run code, or asks a question. With the system text replaced and one turn allowed this should be rare. Such an answer has no code block, which is an attempt that failed; count them per language and report them.
- **A session launched from inside another session of Claude Code behaves differently** from one launched from a plain shell. Run the calibration both ways once; if they differ, the run is launched from a plain shell.
- **The instrument disagrees with the published figures.** Look first at what differs in the setup: this loop gives examples and corrections, the study's may not; the tasks are known to the models. Report the difference as a finding about the instrument; do not tune the prompts until the numbers agree.
- **The interval is wider than a quarter either side.** Round 13 expects this at 44 cells: about 29 to 41 tasks, where there are 11. Then the first result of the project is that this run measures the instrument, and the report says how many tasks the spread asks for. That is a result, and the larger run it calls for is the creator's to approve.
- **An answer with no code block, or two.** Take the last complete block; if there is none, that attempt failed and the feedback says so in one line.

## Report

The second pull request says: the run id, the commit and the version of Claude Code; calls made and tokens generated against the ceiling; the floor at the start and at the end; the five measures per language and the ratios, each with its interval, and whether that size resolves a quarter; each control and whether it held; cells thrown away and answers with no code; what the pilot projected against what the run took; the one sentence the creator can act on, or that there is none yet.
