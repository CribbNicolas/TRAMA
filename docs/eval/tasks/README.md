# The task set of the coarse tests

Made by [T-008](../../tasks/T-008-the-task-set.md). Every figure of the coarse tests is a ratio against these tasks ([docs/eval](../README.md), "How measuring starts").

| Path | What it is |
|---|---|
| [SELECTION.md](SELECTION.md) | The source, the rule, and the whole walk: every exercise looked at, its family and its verdict |
| `fixed/` | The eleven tasks the language is measured on, version after version |
| `confirm/` | Eleven tasks more, to confirm a gain on tasks it was not made from: [SELECTION-confirm.md](SELECTION-confirm.md) |
| `held-back/` | Nine tasks kept apart so that the language is not shaped to the fixed set. **A session that works on the language does not open this folder**; the runner reports this set as totals only |
| `solutions/` | One reference solution per task in Python and in Rust; `--solve` proves the vectors with them |
| `added/` | Vectors added to a fixed task where mutants of its reference found a gap the statement decides (below); [added.schema.json](added.schema.json) is their form |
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
python3 tools/eval/check_tasks.py . --mutants       # by hand: wrong programs the vectors accept (held-back: totals only)
python3 tools/eval/render.py TASK python|rust       # the header a solution starts from
python3 tools/eval/drive.py TASK python|rust FILE   # one verdict per case, then solved or not solved
```

## The set where the loop appears

`loop/` holds the set of [T-017](../../tasks/T-017-a-task-set-where-the-loop-appears.md): longer exercises, with several functions or with operations on one value. How it was chosen is in [SELECTION-loop.md](SELECTION-loop.md), its form in `loop.schema.json` and `tools/eval/shapes.py`, and `tools/eval/build_loop.py` builds it. So far it is the twelve fixed tasks, in Python.

## Added vectors

A task's vectors are the source's and are never edited. Mutants of the reference solutions (`--mutants`, T-016 part B) show where they accept a wrong program. The creator decided what such a gap allows:

- **A vector is added only where the statement decides the answer**, in `added/<id>.json`, each with the sentence that decides it and the mutant it refuses. It runs after the source's cases. It is reported apart: `drive.py` prints `added: K of N ok`, and the verdict `solved` is judged on the source's cases alone.
- **Where the statement is silent, nothing is invented.** The edge is written below as open, and no vector uses it.
- **Vectors are added before the first run of T-009**, so the yardsticks are measured against the ruler the later runs use.

What the first pass found:

| Set | Mutants | Fail a case | Survive, refused by an added vector | Survive, and differ on an input | Survive, and agree |
|---|---:|---:|---:|---:|---:|
| fixed | 268 | 247 | 6 | 2 | 13 |
| held-back | 397 | 371 | 0 | 10 | 16 |

All MEASURED with Python 3.14.4.

- **Added:** four vectors, in two tasks.
  - `alphametics` gains three: a solution that needs the largest digits, which catches a bound that prunes too early; a one-letter word equal to zero; and a two-letter word whose first letter could take a zero.
  - `pig-latin` gains one: a word of consonants only, which catches a scan that reads past the end of the word.
  - The two reference solutions pass all four. Each puzzle was checked by trying every assignment, and has exactly one solution.
- **Open, and no vector:** `yacht` with a category that is not one of the twelve. The two survivors that differ return 1 or -1 where the reference returns 0, and only on such names. The statement lists the categories and says nothing of any other.
- **Agree:** the thirteen were read one by one. Each is the same program written differently: the weights negated, a looser bound for pruning, initial values overwritten before use, a slice that runs past the end.
- **Held-back:** ten survivors differ from the reference. By the rule of this folder they are not read in a session that works on the language, so no vector was added there. **They are resolved before T-010**, which is the first run to use this set. The work is done by a session the creator opens for it alone, which does not work on the language. Its brief is narrow:
  - read only those survivors and their tasks' statements;
  - add vectors under the same two conditions, where the statement decides and in a file of their own;
  - report counts and nothing more.

  The creator does not read them either, since he decides on the syntax and the prelude.
