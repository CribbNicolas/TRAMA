# The task set of the coarse tests

Made by [T-008](../../tasks/T-008-the-task-set.md). Every figure of the coarse tests is a ratio against these tasks ([docs/eval](../README.md), "How measuring starts").

| Path | What it is |
|---|---|
| [SELECTION.md](SELECTION.md) | The source, the rule, and the whole walk: every exercise looked at, its family and its verdict |
| `fixed/` | The eleven tasks the language is measured on, version after version |
| `held-back/` | Nine tasks kept apart so that the language is not shaped to the fixed set. **A session that works on the language does not open this folder**; the runner reports this set as totals only |
| `solutions/` | One reference solution per task in Python and in Rust; `--solve` proves the vectors with them |
| [task.schema.json](task.schema.json) | The form of a task file |
| [LICENSE-exercism](LICENSE-exercism) | The licence of the source (MIT) |

A task file holds:
- the statement, with whole sentences or blocks removed and nothing added (`prose_removed` keeps each removal);
- the function, in neutral types (`tools/eval/tasklib.py`);
- the cases a model is shown (`examples`) and the cases never shown (`vectors`);
- how results are compared;
- any case left out, and why.

```sh
python3 tools/eval/build_tasks.py SOURCE            # writes the task files from a clone of the source at the pinned commit
python3 tools/eval/check_tasks.py .                 # every task file is valid
python3 tools/eval/check_tasks.py . --solve --break # the reference solutions solve every task; one-line breaks are caught
python3 tools/eval/render.py TASK python|rust       # the header a solution starts from
python3 tools/eval/drive.py TASK python|rust FILE   # one verdict per case, then solved or not solved
```
