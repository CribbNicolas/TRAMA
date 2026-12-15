# The prompts of the coarse tests

The texts a model is given in a run of [T-009](../../tasks/T-009-runner-and-yardsticks.md), the same for every language but for its name. They are part of the protocol: a run records the SHA-256 of each, and a run whose prompts change between sittings stops.

| File | What it is | Fields |
|---|---|---|
| `system.txt` | the system text, which replaces Claude Code's own | `{language}` |
| `first.txt` | the first attempt | `{statement}` the task's prose; `{header}` the file to start from (`tools/eval/render.py`); `{examples}` one line per example, in the language's literals; `{notes}` how results are compared, when it is not plain equality; `{fence}` and `{language}` |
| `correction.txt` | every later attempt, in the same conversation | `{feedback}` what running the examples gave, cut at sixty lines and four thousand characters; `{language}` |

The system text is the one `tools/eval/pilot.py` measured. None of them mentions TRAMA.
