# The reading study: derived data

The data of [T-007](../../../tasks/T-007-study-the-ceiling-of-reading-less.md), the ceiling of what reading less can save. No raw trajectory is kept here: only what the scripts in `tools/studies/reading/` derive from them.

## Source

- `nebius/SWE-rebench-leaderboard-trajectories`, subset `python_spring2026`, revision `ed7fa382d5a6bbdd1524a0fde184f76fc88982e8`, by Nebius, under CC BY 4.0: https://huggingface.co/datasets/nebius/SWE-rebench-leaderboard-trajectories. The tables below are adapted from it: they name its trajectories and count the tokens of their tool results. Nebius does not endorse this use.
- Two agent configurations of that subset, on the same model: `claude-code-cli/claude-opus-4-8/effort-xhigh` and `swelike-py/claude-opus-4-8-xhigh-tools-2026`.
- For the base commit of each task: `nebius/SWE-rebench-leaderboard`, split `2026_03`, revision `34d5a58864acf91613740a09ec5d205228dcfa39`, by Nebius, under CC BY 4.0: https://huggingface.co/datasets/nebius/SWE-rebench-leaderboard. The tasks' repositories are fetched from GitHub at those commits to find definitions; none of their code is kept here.

## Files

| File | What it is | Written by |
|---|---|---|
| [expectation.md](expectation.md) | What was expected, committed before any table here | by hand, before the first number |
| `draw.tsv` | The 100 runs drawn: 50 tasks, one resolved run of each configuration, seed 7007; whether a run was replaced for a cut tool result | `draw.mjs` |
| `read.tsv` | One row per run drawn: steps, tool results, tokens read, token-turns, tokens of each kind, tokens read again, and tokens not counted as read (`other`) | `read.mjs` |
| `ceiling.tsv` | One row per run drawn: read and token-turns again, needed and its parts (edited, referenced, callers, other files, test output), needed in token-turns, the two ceilings, and counts of items, changed signatures and parts not read as Python | `ceiling.mjs`, with `needed.py` |

Tokens are `o200k_base`, counted with `js-tiktoken` 1.0.21. The kinds and the rules that sort results into them are in `tools/studies/reading/events.mjs` and in T-007.

## Reproducing them

```sh
cd tools/studies/reading && npm ci && cd ../../..
node tools/studies/reading/fetch.mjs DIR          # network: the trajectories; DIR outside the repository
node tools/studies/reading/draw.mjs DIR --out docs/research/data/reading/draw.tsv
node tools/studies/reading/read.mjs DIR --out docs/research/data/reading/read.tsv
node tools/studies/reading/fetch_repos.mjs DIR    # network: the tasks and their repositories
node tools/studies/reading/ceiling.mjs DIR --out docs/research/data/reading/ceiling.tsv
```

`needed.py` runs under the `python3` on the path, with `-I`; the table here was made with Python 3.14.4, whose parser reads every file the changes touch.

`draw.mjs`, `read.mjs` and `ceiling.mjs` print the figures that T-007 and [annex K](../../annexes/K-The-ceiling-of-reading-less.md) quote, and the files they write come out identical on every run.
