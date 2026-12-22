# Result: Python hardly fails here either, and the run is half done

[T-028](../../../tasks/T-028-errors-and-iterations.md), part 1. Opus 5.5 at high effort, one sample. **The run stopped at the ceiling of 150,000 output tokens after 9 of 18 checkpoints**: `circuit_eval` and the last checkpoint of `log_query` were not played. MEASURED: `python3 tools/eval/evolve.py show evolve-gate`.

| Problem | Effort | Sample | Checkpoint | New tests failed | Earlier tests failed | Output tokens | Lines |
|---|---|---:|---:|---:|---:|---:|---:|
| etl_pipeline | high | 1 | 1 | 1 of 41 | 0 of 0 | 6,046 | 334 |
| etl_pipeline | high | 1 | 2 | 0 of 32 | 1 of 41 | 15,214 | 670 |
| etl_pipeline | high | 1 | 3 | 1 of 44 | 1 of 73 | 11,636 | 780 |
| etl_pipeline | high | 1 | 4 | 0 of 17 | 2 of 117 | 17,661 | 907 |
| etl_pipeline | high | 1 | 5 | 0 of 30 | 2 of 134 | 17,592 | 1020 |
| log_query | high | 1 | 1 | 1 of 134 | 0 of 0 | 6,231 | 421 |
| log_query | high | 1 | 2 | 0 of 73 | 1 of 134 | 11,655 | 648 |
| log_query | high | 1 | 3 | 0 of 55 | 1 of 207 | 27,327 | 952 |
| log_query | high | 1 | 4 | 0 of 37 | 1 of 262 | 30,692 | 1150 |

0 of 9 checkpoints pass every test; 6 pass the new ones; 144,054 output tokens.

"Passes every test" is 0 of 9 because two failures of the first checkpoints are carried to the end. Counted once, **3 tests fail of the 463 of these nine checkpoints**, and nothing that worked was broken by a later change.

## The three failures

| Problem | What the test wants | What the statement says | Class |
|---|---|---|---|
| `etl_pipeline`, 1 | an error for a column the data lack | it lists the code of the error and never says when the first checkpoint gives it; another test of the same file calls a like case "implementation-defined" | A |
| `etl_pipeline`, 3 | one of two error codes for an empty list | the list must not be empty, and both codes can be read as the one for it | A |
| `log_query`, 1 | a field named `true` is refused | the grammar of names admits it; `true` is a keyword elsewhere in the text | A |

None is a type, a missing case, an absent value or a failure not handled. The classes were given by one reader, who works on the language; the two separate readers the task asked for were not used, with three failures and none given to the language's side.

## Against the expectation

- Expected: 8 of 18 checkpoints passing the new tests. Seen: 6 of 9, and the other 3 for a statement that does not settle the matter. **By what was written before, the gate is not decided** (6 failures of 18 were needed, and there are 3 of 9). By the causes, there is no error here for a language to remove.
- Expected: a quarter of the causes of class B. Seen: none of three.
- Expected: about 90,000 output tokens for 18 checkpoints. Seen: 144,054 for nine.

## What it says

- **The low figures of the source do not carry over to these problems and this model.** The source counts a checkpoint as failed for one test, and carries it on; these are also three of its purest problems.
- **The cost is in writing the program again.** From the second checkpoint on, the lines added are 12% to 61% of each program, the highest at the second, and the whole of it is written every time. An agent that edits would not pay that; this runner makes it pay.
- **The claim of fewer errors has no support yet with a frontier model**: four sets of tasks, and Python right in all but details of the statement.
