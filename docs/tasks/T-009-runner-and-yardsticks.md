# T-009: The runner, and the first run of the yardsticks

| | |
|---|---|
| Stage | 0.5 |
| Depends on | T-008 (the tasks and the driver), T-001 |
| Needs the creator | four things, listed under "Needs the creator"; the task can be built and tested without them and cannot be run without them |
| Size | medium: one session to build, a second to run and report |

## Why

This is the instrument every later figure comes from, and its first use is on languages that already exist. One frontier model solves the tasks of T-008 in Python and in Rust, in a short loop of attempt and correction, and every call is recorded.

Running the yardsticks before TRAMA has three uses. It gives the numbers TRAMA will be divided by. It tests the instrument where the answer is roughly known: a published study has the same kind of model spending 1.16 to 1.36 times the output tokens in Rust that it spends in Python, and solving nearly everything in both ([docs/eval](../eval/README.md), "What the evidence predicts"); an instrument that finds something very different is suspect before it is trusted on a new language. And it measures its own noise, which decides whether "only differences above a quarter are acted on" can be applied at this size at all.

## Read first

- [docs/eval/README.md](../eval/README.md), "How measuring starts" and "What the evidence predicts".
- T-008, for the task files, `drive.py` and `protocol.json`.
- [TRAMA-00](../../spec/TRAMA-00-Principles-and-Scope.md), "How they are read" under the pillars: the second pillar is two numbers.

## What exists today

- After T-008: twenty-four tasks in two sets, a driver that judges a candidate file case by case without printing expected values, reference solutions in both languages, and a protocol file with the toolchains.
- No code that calls a model. No recorded run. No prompt texts for a session without tools.
- The creator's decisions that bind this task ([TRAMA-00, "Decisions"](../../spec/TRAMA-00-Principles-and-Scope.md), "Measuring"): one frontier model to start, Opus 5.5 at high effort or Fable 5.2 at normal; Python and Rust first; the expectation written before each run; only differences above a quarter acted on.
- What a call costs in tokens at those settings is not known. The figure in the plan (1,500 output tokens with reasoning) is an assumption its own text says must be replaced by the first calls.

## What is measured

One **cell** is a task, a language and a sample number. A cell is one conversation:

1. The model is given the statement, the signature in that language and the three examples, and asked for one complete file.
2. The driver builds the file and runs the **examples** only. If they all pass, the loop ends.
3. Otherwise the model is given the output of the toolchain or of the driver, cut to a fixed bound, and asked for the complete file again. At most four attempts.
4. Whatever the loop ended with is judged once by the **hidden vectors**. That verdict, `solved` or not, is never shown to the model.

From the provider's own `usage` on every call, in the order of what leads the project:

| Measure | How it is taken |
|---|---|
| Attempts to pass the examples | counted per cell |
| What a correction adds to the context | input tokens of a call minus input tokens of the call before it: the previous answer plus the feedback, as the provider counts them |
| Tokens generated | output tokens of every call of the cell, reasoning included |
| Solved | the hidden verdict |
| Cost | tokens under the provider's published prices, read at the source, beside the raw tokens and never instead of them |

Three samples per cell. For twenty-four tasks and two languages that is 144 cells.

## What to deliver

1. **`tools/eval/run.py`**: runs a list of cells against a provider and writes a run directory. It takes the set, the languages, the number of samples and a run id. It resumes: a cell already recorded is not called again.
2. **`tools/eval/providers/`**: one module per provider with one function: model, effort, system text and messages in; answer text, usage and the model identifier the response reports out. One real provider, written from its current documentation, and **`scripted`**, which replays answers from a file and is what the tests use.
3. **`docs/eval/prompts/`**: the system text and the two user texts (first attempt, correction), the same for every language but for its name. They are short, they do not mention TRAMA, and they are part of the protocol: a run records their hash.
4. **Candidates run in a box.** The runner executes model-written code only through `docker run --network none`, with a read-only root, a temporary working directory, limits on memory, processes and time, and an environment that holds no secret. The images are pinned by digest in `protocol.json`. There is no flag that turns this off.
5. **`.github/workflows/eval.yml`**: started by hand only (`workflow_dispatch`), with the run id as input. It reads the key from a repository secret, runs `run.py`, and uploads the run directory as an artifact. It does not push. It refuses to start unless `docs/eval/runs/<run id>/expectation.md` exists in the commit it runs on.
6. **`tools/eval/summarise.py`**: from a run directory, `SUMMARY.md`: per language, the five measures; the ratio of Rust to Python per measure, as the geometric mean over tasks of the per-task ratio; the same ratio between samples of one language (see "The controls"); for the held-back set, totals only.
7. **`docs/eval/protocol.json`, completed**: provider, model identifier, effort, the cap on output tokens per call, attempts, samples, the bound on feedback, image digests, the ceiling on spending, the prices with the URL they were read at.
8. **The first run**, in `docs/eval/runs/<run id>/`: `expectation.md` committed before it; `calls.jsonl` (one line per call: cell, attempt, the messages' hash, the answer, the usage, the model reported, the time taken); `verdicts.jsonl`; a copy of the protocol; `SUMMARY.md`.
9. **A section in [docs/eval/README.md](../eval/README.md)** with the result, in the plain terms of the report below, tagged MEASURED and naming the run.

## The controls

- **The known answer.** `expectation.md` states, before any call, what the published figures predict for the ratio of Rust to Python in tokens generated and for the solved rates, and what this run would have to show for the instrument to be doubted.
- **A language against itself.** The ratio of sample 1 to sample 2 of Python, and of Rust, on tokens generated and on attempts. If either is outside 0.8 to 1.25, three samples do not support the creator's rule at this size, and the report says how many would.
- **The scripted provider.** Fed the reference solutions, the runner reports every cell solved in one attempt; fed solutions with one line broken, it reports the corrections it was scripted to make. This runs in CI on every pull request, with no key.

## Choices made here, and why

- **The loop runs on the examples and the hidden vectors judge once.** A loop fed by the hidden verdict would measure how well a model searches against an oracle no agent has. A model with a statement and a few examples it can run is the situation an agent is actually in.
- **A plain conversation, not an agent with tools.** Stage 0.5 asks whether a model can write the language and what a correction costs; an agent's scaffold adds its own instructions and tool traffic to every count, and belongs to stage 1, where one scaffold is fixed for every language. The loop here is the smallest thing that has a correction in it.
- **The complete file on every attempt.** At this size a patch format would be one more thing a model can get wrong, differently per language.
- **Feedback is the toolchain's own output, cut at sixty lines and four thousand characters**, with a last line saying how much was cut. What `rustc` or a Python traceback puts in front of a model is part of what those languages cost, and it is the thing TRAMA claims to do better; the bound keeps one runaway error from deciding a ratio, and is the same for every language.
- **Counts come from the provider.** An offline tokenizer is not the tokenizer of a current model (every table in `docs/research/data/tokens` says so), and the provider's count is what is billed.
- **The run happens in GitHub Actions, and the session that builds the runner never holds the key.** The creator puts the key in the repository's secrets himself. An agent session then has nothing to leak, the environment of a run is the same every time, and code a model wrote runs on a machine that is thrown away. A run from a laptop was set aside for those three reasons.
- **Untrusted code gets no network and no secrets, always.** A model asked for a word counter will almost certainly write one. The box costs a second per run and makes "almost" unnecessary; safety is a floor here, and a flag to skip it would be used the first time Docker was slow.
- **The provider's own library, pinned**, in `tools/eval/requirements.txt`, apart from the gate's. Calls with long reasoning need streaming, retries and patience with rate limits; that is where a hand-written client fails, and a run that dies at call 150 costs more than a dependency.
- **The ceiling is in tokens, and the runner enforces it.** It stops before the call that would pass it. Prices change and are only needed for the second number.
- **A pilot inside the run.** The first cell of each language is run alone; the runner prints the projected total and stops if it is above the ceiling. The plan's assumed cost per call is replaced by a measurement before most of the spending.
- **Both sets are run.** The yardsticks do not shape TRAMA, so nothing is spent by running the held-back set now, and its baseline has to exist before the first candidate of the language is measured against it. Its results are stored and summarised as totals.
- **Records are committed.** A figure tagged MEASURED has to be recomputable from files in the repository. The project's licence covers them.

## Out of scope

- TRAMA in any form: T-010 adds the arm, its reference text and its judge.
- An agent scaffold, tools, repositories: stage 1.
- A second model, a second vendor, other effort settings: when a result is favourable, as the creator decided.
- Intervals and tests of significance. At this size the rule is the quarter, and the control says whether even that holds.
- Speed of the solutions.

## Steps

1. Branch after T-008 is merged. Write `scripted` and the runner against it, with the box. Tests: the three behaviours under "The controls", and that a candidate which opens a socket or reads the environment gets nothing.
2. Write the prompts. Keep each under a hundred words.
3. Read the provider's documentation at the source for: the model identifier, the parameter that sets effort, where reasoning tokens appear in `usage`, the cap on output, streaming. Write the provider module and record the URLs in `protocol.json`.
4. Write `summarise.py` and run it on a scripted run.
5. Write the workflow. Open the pull request for the runner; it is reviewed and merged with no real call made.
6. Ask the creator for the four things below.
7. On a new branch, write `expectation.md` from the prior in docs/eval, commit it, and start the workflow. Read the pilot's projection before letting it continue.
8. Download the artifact, commit the run directory, run `summarise.py`, write the section in docs/eval. Second pull request.

## Done when

- With the scripted provider, `python3 tools/eval/run.py` on the fixed set reproduces a committed summary byte for byte.
- The test of the box passes: no network, no secret in the environment, a loop that never ends is stopped by the limit and reported as `crashed`.
- The workflow cannot start on a pull request or a push, and fails at once without `expectation.md`.
- The run directory holds one line in `calls.jsonl` for every call the provider billed, and the sum of their output tokens is under the ceiling.
- `SUMMARY.md` is regenerated from the committed files with one command and does not change.
- docs/eval states the result with the run id, and says for each control whether it held.
- No file in the repository or in the artifact contains the key. The pull request says how that was checked.

## Needs the creator

1. **The model and its effort**: Opus 5.5 at high, or Fable 5.2 at normal.
2. **The key, as a repository secret** that he creates himself in the repository's settings. The task proposes the name `EVAL_PROVIDER_KEY`. No session is given the key.
3. **A ceiling on output tokens for the first run.**
4. **A yes to committing the answers of the model** in a public repository.

## Risks

- **The push is refused because it adds a workflow** (as in T-001): the same remedy.
- **The instrument disagrees with the published figures.** Look first at what differs in the setup: this loop gives examples and corrections, the study's may not; the tasks are known to the models. Report the difference as a finding about the instrument; do not tune the prompts until the numbers agree.
- **The control between samples fails.** Then the first result of the project is that three samples are too few, and the report says how many the spread asks for. That is a result.
- **A cell cannot finish**: the provider refuses, times out, or cuts the answer at the cap. Record it as its own outcome, never as `not solved`, and report the count; more than one in twenty makes the run's ratios unusable.
- **An answer with no code block, or two.** Take the last complete block; if there is none, that attempt failed and the feedback says so in one line. Count these per language: they are a cost of the prompt, and the report shows them.

## Report

The second pull request says: the run id and the commit it ran on; calls made and tokens billed against the ceiling; the five measures per language and the ratios; each control and whether it held; the outcomes that were neither solved nor unsolved; what the pilot projected against what the run cost; the one sentence the creator can act on, or that there is none yet.
