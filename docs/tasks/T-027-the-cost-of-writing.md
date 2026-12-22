# T-027: The cost of writing TRAMA: measure it better, then bring it down

| | |
|---|---|
| Stage | 0.5 |
| Depends on | T-010 (the fixed set is run) |
| Needs the creator | a yes before each batch of calls to a model; the reading of each result. He asked for this work and approved its plan |
| Size | large: part 1 one session, part 2 one, part 3 one per change |

## Why

In run `trama-first` TRAMA generated 2.73 times the tokens of Python, and 79% of the excess was thinking ([docs/eval](../eval/README.md), "The first time a model writes TRAMA"). Fewer tokens is the second pillar. **The target of this task is 1.25 times Python in tokens generated on the fixed set, without losing correct programs.** A quarter is what the project acts on, and it is a target of this task, not a threshold of the project.

## What the language has to show

Decided by the creator ([TRAMA-00, "Decisions"](../../spec/TRAMA-00-Principles-and-Scope.md)): at least one of the two, and better both, before the tool surface is worked on. The state is MEASURED on the eleven fixed tasks, against Python.

| | Topic | State | What would show it |
|---|---|---|---|
| Fewer tokens | The text | Not shown: 1.61 times as written, 1.12 (0.90 to 1.39) without the laws nobody asked for | Less than Python, with the interval below 1 |
| | The thinking | Not shown: 4.1 times at high effort | All that is generated, at most 1.25 times Python (proposed) |
| More quality | Errors | **Cannot be seen here**: the final answers in Python, Rust and TRAMA are all right | Tasks on which Python's answers fail often enough to do better |
| | Iterations | **Cannot be seen here**: Python needs no correction | The same tasks |

So the second half needs other tasks before it needs a better language. The twelve longer ones of [T-017](T-017-a-task-set-where-the-loop-appears.md) did not provide them either: 12 of 12 at the first attempt.

**Hebra** (decided by the creator): the lighter language of part 3 is named Hebra and is the one that goes on. TRAMA, as specified, stays as it is and is reviewed later; both are kept for now. Hebra differs from it by what the trials took away or accepted, and exists in the evaluator and in its reference until its changes are settled. The creator asked that the two topics of the text and the thinking be worked on without stopping to ask, and without either language losing what it is worth: clear errors, types in signatures, failures that show, one stored form.

## Part 1: measure better, with no model (done)

1. **A judge that runs TRAMA** (`tools/evaluator`): the types by TRAMA-02 §3, then every case of the task. It is an instrument, like the evaluator the census plans; it is not the checker nor the engine of the language, and nothing is built on it.
   - `judge.py RUN` gives a verdict for each answer: solved, wrong, ill typed or unsupported.
   - Where the specification is open it takes what `spec/cases` proposes, marked CHOICE in the code. A result that depends on one says so.
   - It does not cover tools, plans, Json, times, maps with floats as keys, or the rule that a pipeline of `map` and `filter` runs element by element, which shows only when two stages could stop the program.
   - `test_evaluator.py`: the laws of `spec/cases` that the prelude can express, 31 programs with the diagnostic they deserve or none, 18 with their value, panic or failure, and 226 copies of the answers of `trama-first` broken in one place, of which 200 are caught (MEASURED). At least 80% must be.
2. **The break-even** (`tools/studies/reading/breakeven.mjs`): how much of its reading TRAMA must make unnecessary, on the 100 runs of annex K, to pay for what writing it costs.
3. **Where the tokens go** (`tools/measure_run.mjs`): thinking, program and laws, apart.

### What part 1 found

MEASURED by the three scripts, on run `trama-first` and the trajectories of [annex K](../research/annexes/K-The-ceiling-of-reading-less.md).

- **The 22 answers are right**: the types hold and every case passes, the added ones included. Of their 83 laws, the 80 without parameters hold.
- **Two of the workarounds are unnecessary by the rules as they are.** With `to_int(0)` written `0`, and a list started with `[]` instead of `take(xs, 0)`, the five answers that had them still type and still pass. TRAMA-02 §3 gives a literal and an empty list the type the rest of the body needs. **The reference does not say so.** That is a fault of the reference, and needs no decision. Converting a count (`to_int(len(xs))`) is needed, since `Nat` does not become `Int` by itself.
- **The break-even**, per change, at the prices of Opus 5.5:

| Reading that TRAMA must save, median (quartiles) | Claude Code | Generic scaffold |
|---|---|---|
| Today, if only the code written costs more | 45% (32% to 58%) | 27% (19% to 35%) |
| At 1.25, the same | 24% (17% to 29%) | 18% (13% to 24%) |
| Today, if everything generated costs more | 337%: impossible | 172%: impossible |
| At 1.25, the same | 75% (61% to 101%) | 43% (32% to 56%) |
| The ceiling of annex K, which no real surface reaches | 89% | 93% |

- **The reference alone takes 16% to 18% of the reading** at the median, in both. A shorter one, or one served in parts, is worth as much as a change of syntax.
- **Reading was 17% and 28% of what those runs cost; output, 33% and 26%** (medians). So an ideal surface that removed all unnecessary reading would have saved at most about a sixth to a quarter of the cost directly. What the agent generates weighs as much as what it reads. The rest is what every call carries: instructions, tools, and the agent's own past text. This bears on "the gain is in the input" (DIRECTION.md): it holds for tokens, where reading is sent again at every step, and much less for cost.

**What the break-even assumes.** That the excess found on small tasks holds, token for token, inside a repository; that is INFERRED and may be wrong in either direction. The first line spreads the excess over the code written, the third over everything the agent generates, and the truth is expected between them. It leaves out fewer failures and fewer steps, which TRAMA claims and nothing has measured. The trajectories are of Opus 4.8 at extra high effort.

## Part 2: find the cause (done)

**Result: [run `cost-cause`](../eval/runs/cost-cause/RESULT.md).** Effort, doubts the reference leaves open, drafting the program in the thinking, and lack of habit each cost; the length of the system text does not. All 77 answers in TRAMA are right. No arm reaches 1.25 times Python: the nearest is 1.72, at low effort. With less thinking the model writes by habit, and 11 first answers were refused, 8 of them for `var total: Int = 0`.

The candidate causes, with what was found about each, are in [annex M](../research/annexes/M-What-makes-a-model-think-more.md), §4. That the language is unfamiliar is one of six, and the growth of the excess with the task speaks against it as the only one.

Ten arms of the eleven fixed tasks, one sample each, against the two samples of `trama-first`. One sample shows a change of about 15% or more in tokens generated, by the noise of that run; the effects looked for are larger, and an arm that decides something is repeated. Every answer is judged by the examples and the hidden cases, TRAMA's by `tools/evaluator`: an arm that thinks less and gets programs wrong has not saved anything. The expectation of each is committed before the first call.

| Arm | Against | Asks about |
|---|---|---|
| TRAMA and Python at `medium` (2 arms) | the same at `high` | C1, effort |
| TRAMA and Python at `low` (2) | the same at `high` | C1 |
| Python with a reference of Python as long as TRAMA's | Python | C2, the long system text |
| TRAMA, told that a parser and the examples will check the answer and that errors come back | TRAMA | C3, no verifier |
| TRAMA with a reference that settles the doubts seen (below), shows them by example, and forbids less; 74 tokens longer | TRAMA | C4, rules against habit and rules left unsaid |
| TRAMA, told not to draft the program while thinking, with the provider's line for less thinking | TRAMA | C7, the program written twice |
| TRAMA and Python, the eleven tasks in one conversation (2) | the same apart | C6, habit |

C5, the decisions the language asks for, is tested in part 3, since it changes what the model is told of the language.

**What the thinking says.** Claude Code gives a summary of it with `--thinking-display summarized`, an option its help does not list. Five answers in TRAMA were read this way before the arms were fixed (`armstrong-numbers`, `camicia`, `alphametics`, `pig-latin`, `sublist`: 5 calls, 11,060 output tokens). A summary is the provider's text and not the thinking itself. Two things stand out, and changed two arms:

- **C7, a cause annex M did not have: the program is drafted whole in the thinking and written again in the answer.** Most lines of the summaries are of this kind: "still writing the game loop", "still writing the search function's body".
- **Doubts about what the reference leaves unsaid**, each of which the language already answers: whether a `match` takes texts; which type `0`, `[]` and `[:]` have; how one element of a list is replaced; whether a function can be passed by its name; whether `range(0, n)` works with a `Nat`. The model wrote around each to be safe.

The settled reference answers these doubts, seen in five of the eleven tasks it is then tried on. So a gain there is partly made to measure, and it counts only once it holds on the twelve tasks of T-017 (part 3).

## Part 3: try changes, one at a time (needs a yes: about 22 calls and up to 31,000 output tokens each)

**First, from part 2**: the settled reference, the line against drafting and the type of a variable accepted on input, together, at high and at low effort (22 calls, up to about 25,000 output tokens). In the trial the judge takes the type out before parsing and checks it against the value; the grammar does not change yet.

**Decided by the creator, to enter the specification if the trial holds**: a type on a `let` or a `var` is optional; one that is written is checked, and a wrong one is an error; one that is not is inferred, as today. The formatter keeps one form: the type stays on an empty list or map and is dropped where the value shows it. That last part is the least supported, since whether types on variables help a model read or change code has not been measured.

A gain has then to hold on tasks the reference was not made with. The twelve of T-017 all ask for an interface, which the TRAMA arm cannot play yet: either it learns to, or new tasks of one function are written.

- **A**: the reference asks for a law only when the task does.
- **B**: the reference says that a literal and an empty list take their type from their use.
- **D**: one type for whole numbers in what the reference teaches, `Int` everywhere, so that no conversion is written. It is a trial of a decision of the creator's and changes nothing in the language.
- **C**: two complete programs in the reference, in place of part of its explanation.

A change is kept when it lowers the total by at least 10% and loses no correct program. The samples of `trama-first` put the noise of such a comparison near 10% at two samples. Those kept are joined and confirmed on the twelve tasks of T-017, which are not used for choosing.

**Variants are accepted and not taught** (decided by the creator). The reference shows one form of each thing. Another form that habit brings, with a single meaning, is taken as right and stored in the one form. Teaching it would make the reference longer and give the model one more choice. A variant enters when it is seen more than once in the measurements.

**Second trial, `trama@lean`: what TRAMA writes that Python does not.** Counted over the 88 programs of `trama-first` and `cost-cause`, and by task on the 22 of `trama-first` (o200k_base; the ratio is the geometric mean over tasks):

| What | How much | In the trial |
|---|---|---|
| Laws nobody asked for | the text goes from 1.61 times Python to 1.12 without them (`tools/measure_run.mjs`) | written only when the task asks |
| Conversions between `Int` and `Nat` | 87, and 36 more `to_int(0)` to fix a type | one type for whole numbers, `Int` |
| `pow` and `abs`, which the prelude lacks | written by hand in 7 of 8 answers to `armstrong-numbers` and 5 of 8 to `alphametics` | in the prelude |
| `if c { return x }` spread over three lines | 192 `if` of this kind | the reference shows it on one line |
| An empty list as `take(xs, 0)` | 14 | already settled in the first trial |
| `return` as an arm of a `match`, and `+` between texts: habits that cost a whole second answer | 4 and 3 first answers refused, in `cost-cause` and the first 14 cells of `combined` | both accepted |

Without laws TRAMA's text is shorter than Python's in 5 of 11 tasks. What is left is in the other six: `armstrong-numbers` (2.2 times), and `alphametics`, `camicia`, `yacht`, `pig-latin` and `sum-of-multiples` (1.2 to 1.35).

The trial exists in the evaluator only (`TRAMA_TRIAL=lean`, `tools/evaluator/check.py`). One type for whole numbers would change a decision of the creator's, `Nat` and `Int` apart, and it loses something: a negative count or position is then a panic and not a type error. It keeps the rest of the first trial, so that it is compared with it.

**Results**: the first trial, [`combined`](../eval/runs/combined/RESULT.md), gave 1.98 and 1.68 times Python at high and low effort, no better than its parts. The second, [`lean`](../eval/runs/lean/RESULT.md), gave **1.20 and 1.22**, with every first answer accepted and every program right. The target is met on the tasks the changes were made from, against a Python that was not told to draft less.

**Next, before any of it enters the specification** (88 calls): the eleven tasks of the [confirmation set](../eval/tasks/SELECTION-confirm.md), with four arms at each effort: Python, Python with the same line against drafting, `trama@hebra` (`lean` under its own name), and `trama@hebra-nat`, with `Nat` and `Int` apart. What each result decides is in its [expectation](../eval/runs/confirm/expectation.md). That settles at once whether the gain holds, whether it is of the language, and whether one type for whole numbers is worth its price.

**Result of the confirmation**: [run `confirm`](../eval/runs/confirm/RESULT.md). Hebra holds, at 1.18 and 1.21 times Python, all right and none refused; Python gains nothing from the line against drafting; `Nat` and `Int` stay apart.

**Third trial, `trama@hebra-lib`: the library.** Counted in 94 example solutions of Exercism's Python track, none of them of a task used here (`tools/studies/library/used.py`): what short programs use most and the prelude lacks is `zip` (11), powers (10), sets (10), the position of an element (8), `replace` (5), `sqrt` (4), `ord` and `abs` (3 each), and slicing, in 25, which `slice` gives for texts only. The trial adds `zip`, `index_of`, `replace`, `sqrt`, `ord`, `chr`, and `slice` of a list, over `hebra-nat`. Sets are left open: `Set` has no way to be built, and what it should be is a design and not a name.

**Result of the third trial, and close of the stage** (closed by the creator): [run `library`](../eval/runs/library/RESULT.md). On 22 tasks and two samples Hebra generates **1.28 times Python at high effort and 1.22 at low**, and as much as Rust. Every answer is right. The text and the thinking are where they can be left; errors and iterations come next, and need tasks on which Python fails.

What Hebra is, at the close: the settled reference of `docs/eval/variants/hebra-lib.md`; `Nat` and `Int` apart; laws only when asked for; `pow`, `abs`, `sqrt`, `zip`, `index_of`, `replace`, `ord`, `chr` and `slice` of a list; and, accepted and not taught, a type on a variable, `=> return x` and `+` between texts. It lives in the evaluator. Its own specification and parser are still to be written.

## What follows from each result

- **The cost falls with habit or with less effort**: it is a cost of starting. That way of working is fixed and T-026 goes on.
- **What costs is having nothing to check the answer**: the checker and its fast answers come first, before any change of spelling.
- **The unfamiliar syntax is what costs**: bring it nearer to Python or Rust, construct by construct, by measurement (T-011).
- **It stays above 1.25**: writing costs more and that is accepted; the break-even becomes the condition T-026 has to meet.
- **It cannot be paid even so**: the foundations are reviewed with the creator, by the stopping rule of TRAMA-00.
- **Two rounds of changes at most.** After them the decision is made with what was measured.

## Out of scope

- Any change to the grammar or to the meaning of the language.
- Using the evaluator to run programs for anyone but the measurements.
