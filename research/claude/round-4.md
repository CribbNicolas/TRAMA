# Round 4: can the census see the update form it is waiting for?

Two decisions about updating in place are deferred to the census. The mark on a first parameter (`inout`) stays out of the grammar "until both forms are measured" ([T-012](../../docs/tasks/T-012-the-decided-syntax.md), item 5; [ADR-0019](../../spec/adr/0019-in-place-update-and-static-ownership.md), "Spec changes"). And the review record behind ADR-0019 names its strongest alternative, no updated parameter at all, as the better design "if the census shows that functions of the shape 'update and return' are rare in what models write" ([J3 §6](../../docs/review/_records/round-5/work/J3/adr-0019-rules.md)). This round asks whether the prompts the census would use can show either thing.

**Short answer: the pilot kit cannot; the state exercises T-008 will draw can, and on them "update and return" is not rare.** In 144 programs written for the 24 pilot prompts, no function the author defines updates a parameter. In 30 programs written for the five state exercises of T-008's source, every program defines a type with updating functions, and a quarter of those functions also return a value.

## Method and limits

- **Writers.** Three Opus 5.5 subagents per corpus, each writing every task once in Python and once in Rust, as a first attempt, standard library only, structure left to them. One vendor, one model: the same limit as round 2.
- **Corpus K (the pilot kit).** The 24 prompts of [`docs/eval/census/kit/prompts.json`](../../docs/eval/census/kit/prompts.json), prose and neutral signature as given ([kit/tasks.md](data/round-4/kit/tasks.md)). Every Python sample passes all 167 hidden vectors ([r4_judge_py.py](tools/r4_judge_py.py)); every Rust file compiles.
- **Corpus S (state).** The five exercises of `exercism/problem-specifications` (commit `81954f93`, the one T-008 pins) whose canonical data is a list of operations and that pass T-008's eligibility rule: `bank-account`, `circular-buffer`, `linked-list`, `simple-linked-list`, `split-second-stopwatch` ([r4_exercism_ops.py](tools/r4_exercism_ops.py) reproduces T-008's counts: 135 not deprecated, 100 with one function, 83 eligible). I wrote each as T-008 would: one function `run` over a list of operations, returning one result per operation ([state/tasks.md](data/round-4/state/tasks.md)). Every Python sample passes 105 of the 107 canonical cases ([r4_judge_ops.py](tools/r4_judge_ops.py)); the two misses are mine, not theirs: my statement says `to_list` goes from head to tail, and the exercise lists from tail to head. Every Rust file compiles.
- **Counting.** [r4_userdef_py.py](tools/r4_userdef_py.py) finds, by the Python syntax tree, every function the author defines that changes a parameter (`self` included) through a mutating method, an assignment to a path, or a heap call, and says whether it also returns a value. [r4_mutret_rs.py](tools/r4_mutret_rs.py) finds every Rust function whose first parameter is `&mut` and classifies its return type. Local updates (`xs.push(x)` on a local) are counted apart by [r4_shapes_py.py](tools/r4_shapes_py.py) and [r4_shapes_rs.py](tools/r4_shapes_rs.py); they need prelude functions with the mark, never a function the author writes. The Rust classifier is lexical; I read every line it reports.

## Results (MEASURED)

**Corpus K.** Updates of locals are common (Python, per sample: 7 to 8 assignments to a path, 4 to 7 mutating calls, 2 that also return, both `stack.pop()` in `rpn`). Functions the author defines that update a parameter: **0 in all 72 Python programs and 0 in all 72 Rust programs.** The kit's eight state prompts (`ledger`, `apply_swaps`, `life_step` and the rest) are all answered by one function over locals.

**Corpus S.** Every one of the 30 programs defines a type and functions that update it, then a loop in `run` that dispatches to them.

| Sample | Python: functions updating `self` | of which return a value | return a success flag | Rust: `&mut self` functions (trait methods aside) | return `()` | `Result<(), E>` | `bool` flag | a value | `&mut` into self |
|---|---|---|---|---|---|---|---|---|---|
| 1 | 19 | 3 | 4 | 24 | 6 | 6 | 5 | 6 | 1 |
| 2 | 19 | 2 | 0 | 24 | 7 | 9 | 1 | 6 | 1 |
| 3 | 19 | 3 | 4 | 24 | 7 | 5 | 5 | 6 | 1 |

The functions that update and return a value are the same in each Rust sample: four that the exercises force (`read` of the ring buffer, `pop` and `shift` of the doubly linked list, `pop` of the singly linked list) and two the authors chose (`unlink`, which returns the removed value, and `alloc`, which returns an index). The Python counts are lower because my rule counts only functions that change `self` directly: the linked list's `pop` and `shift` change it through `_unlink` and are not counted. Two Python samples return `True` or `False` from the stopwatch's commands; the third raises instead.

## Findings

**1. The pilot kit measures the updates of locals and nothing else.** Its prompts are single functions over values, so nothing in them makes an author write a function that changes its argument. Phase A could therefore pass with every model writing perfect TRAMA and still say nothing about the mark on a first parameter, which is the grammar change ADR-0019 waits for, or about J3 §6. Run on the kit alone, the J3 §6 test would read "update and return never appears" and choose the design without updated parameters on evidence that cannot show the alternative. (MEASURED counts; the consequence is INFERRED.)

**2. Tasks with operations make every author write the form, without being asked.** The five exercises were framed exactly as T-008 frames tasks, one function over a list of operations, and still all thirty programs define a type with updating functions. So the census does not need a new kind of prompt to see the form; it needs state tasks of this shape in phase A, and T-008's state family will contain them, since these five are the whole of it. (MEASURED.)

**3. On those tasks, "update and return" is not rare.** In Rust, 6 of 24 updating functions in each sample return a value, and 4 of the 6 are forced by the task (a read that removes, a pop). Under J3 §6 each of these must return a pair at every level of the call chain. Under J3 §8.4 the same definition gives `buf.read()` as a statement with a value and `read(buf)` as a pair. On this evidence §8 is the right choice for programs with state, and the condition in §6 is met only by programs without it. Whether TRAMA authors would write the same split is what phase A should count, on tasks like these. (MEASURED; the reading against J3 is INFERRED.)

**4. Failure is the most common thing an updating function returns, and TRAMA already has a place for it.** Counting `Result<(), E>` and `bool` together, 11 of 24 Rust updating functions in sample 1 return only whether the update happened (10 and 10 in the others). In TRAMA that is `fail E` beside the mark, not a returned value, so a census that counts "functions that return something" without separating failure would count nearly three times as many functions as the shape J3 §6 is about. The count should keep the two apart. (MEASURED.)

**5. Each Rust sample also wrote a function that returns a mutable borrow into its receiver** (`node_mut`, used to patch a neighbour's links in the doubly linked list). It is the shape round 3 finding 1 refuses in outside declarations. TRAMA has no references, so the same program needs updates through a path (`nodes[i].next = j`, ADR-0019 decision 4) on a list of records; all three samples already stored nodes in a vector linked by index, which is that form. (MEASURED; INFERRED for TRAMA.)

**6. A side note for T-008: the state family has five eligible exercises in total.** The fixed set takes three, so the held-back set can have at most two, and `SELECTION.md` will have to say so, as rule 5 of T-008 foresees. Four of the five are data structures written from scratch (two linked lists, a ring buffer), which a TRAMA author would write as records indexed by position. (MEASURED count; INFERRED reading.)

## Correction to round 3

Round 3 finding 2 said ADR-0019 does not yet answer three questions. That is true of the ADR's decisions, but its record already answers two of them: J3 §8.4 gives a value call on a function that updates and returns the pair `(T, R)`, which covers `insert`, `remove` and `take` alike, and J3 §8.1 and its table say that a second updated argument is not expressible in stage 1. What remains of that finding is the evidence that real APIs need these cases, not the questions. A note to that effect is now in [round-3.md](round-3.md).

## Proposals

| Proposal | For | Status |
|---|---|---|
| Phase A includes state tasks whose operations are applied to one value over several calls (as T-008's state family does), so that the mark on a first parameter and J3 §6 can be measured at all | docs/eval phase A; T-012 item 5; J3 §6 | candidate |
| The census counts updating functions the author defines in three classes: returns nothing, can fail, returns a value; J3 §6's "rare" refers to the third | docs/eval phase A; J3 §6 | candidate |
| Until phase A has such tasks, keep J3 §8 (one definition, pair from the value call) over §6 | ADR-0019 | candidate |

## Reproducing

```sh
python3 research/claude/tools/r4_judge_py.py docs/eval/census/kit/prompts.json research/claude/data/round-4/kit/s1/py
python3 research/claude/tools/r4_userdef_py.py -v research/claude/data/round-4/kit/s1/py/*.py
python3 research/claude/tools/r4_mutret_rs.py -v research/claude/data/round-4/state/s1/rs/*.rs
python3 research/claude/tools/r4_userdef_py.py -v research/claude/data/round-4/state/s1/py/*.py
# needs a clone of exercism/problem-specifications at 81954f93:
python3 research/claude/tools/r4_exercism_ops.py PATH/problem-specifications/exercises
python3 research/claude/tools/r4_judge_ops.py PATH/problem-specifications/exercises research/claude/data/round-4/state/s1/py
```
