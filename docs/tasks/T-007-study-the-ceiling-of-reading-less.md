# T-007: Study: the ceiling of what reading less can save

| | |
|---|---|
| Stage | 0.5 (a study with small scripts; nothing of TRAMA is built) |
| Depends on | T-001 (for the scripts' place in the checks); nothing else |
| Needs the creator | nothing |
| Size | medium: one session to find and verify the data, one to measure and write |

## Why

The direction of the project rests on a claim nobody here has measured: that in a repository most of what an agent spends goes on reading, and much of what it reads it did not need ([DIRECTION.md](../../DIRECTION.md); [ADR-0020](../../spec/adr/0020-a-code-first-tool-surface.md), "Context", where the supporting study is marked as not read at its source). If that is true, a surface that answers with signatures instead of files is where the gain is, and it deserves a large share of stage 1. If it is false, no surface can save what was never wasted, and the work belongs elsewhere.

The claim can be tested today, on trajectories of agents that others have published, without a line of TRAMA. The study gives a ceiling: what an ideal surface would have saved on work that was actually done. It is the fifth of the things still open in [TRAMA-00, "Decisions"](../../spec/TRAMA-00-Principles-and-Scope.md), and it decides "how much of the work goes to the tool surface".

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
- **Questions left for the creator**, none of which blocks step 4:
  1. The swelike-py run records no reasoning effort; that it ran at xhigh is read from its name. Enough, or should the pair be Claude Code at `effort-high` against swelike-py's default configuration (71 and 70 tasks; that pair was not counted together, and 61 tasks were resolved by all four configurations)?
  2. When public trajectories of Opus 5.5 appear, is the study rerun on them, or does it stand with Opus 4.8?
  3. DIRECTION.md still says the study of reading is to confirm the reviewer's reading. It stays until the result, unless the creator wants it changed now.
- **Notes for whoever takes step 4**: the task asks for a tokenizer pinned in T-001, which are the JavaScript packages. A Python script would need `tiktoken` at a pinned version with the same `o200k_base`, or the counting done in Node. Choose one and say so. The rows are large: one parquet file of the subset is read whole, not through the datasets server, whose row requests time out.
- **Leads that were not used**:
  - SWE-Pruner's own trajectories (Sonnet 4.5 and GLM-4.6, mini-SWE-agent, the 500 instances) are on Google Drive, linked from the README of https://github.com/Ayanami1314/swe-pruner (code under MIT). No licence is stated for the trajectories; not downloaded.
  - ContextBench (arXiv [2602.05892](https://arxiv.org/abs/2602.05892)): gold contexts judged by annotators for 1,136 tasks, 512 in Python, drawn from SWE-bench Verified and three other sets, at https://huggingface.co/datasets/Contextbench/ContextBench (the card states no licence; code under Apache-2.0 at https://github.com/EuniAI/ContextBench). It publishes no trajectories. Its gold context could check the mechanical "needed" of this task, which stays the definition.
- Public trajectories of coding agents exist: full records of what an agent read, ran and wrote on tasks whose correct change is known. Which collections are current, what their licences allow and what format they are in has not been checked by the project. That is the first step.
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
