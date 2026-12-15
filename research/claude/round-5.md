# Round 5: does passing the hidden vectors mean solving the task?

The census calls an answer solved when it "passes every hidden vector" ([docs/eval](../../docs/eval/README.md), "Solved"), and the only check written for the vectors themselves is that "reference solutions in every arm" pass them before sealing. That check shows a vector is right. It does not show that a wrong program fails some vector. The pilot kit's vectors were written by hand with no reference solution ([`prompts.py`](../../docs/eval/census/kit/prompts.py), line 4), and T-008 will take its vectors unchanged from exercism ("Do not edit vectors", [T-008](../../docs/tasks/T-008-the-task-set.md)). This round asks how many wrong programs each set lets through, and whether comparing several models' programs would find the edges a statement leaves unsaid.

**Short answer: the vectors are strong but not tight, and a cheap tool shows exactly where.** Of the single-point mistakes a program can have (one comparison, one constant, one operator), the kit's vectors and exercism's state cases catch nearly all of those that change behaviour. What slips through is the same few cases in every sample: three in the kit, five in the state exercises, each closed by one added vector or one line of a statement. (Corrected after review: see "Correction" at the end.) Comparing programs, on the other hand, found nothing: six programs per task from one model agreed on all 4,071 inputs, because they are often the same program.

## Method and limits

- **Programs.** The 144 kit programs and 30 state programs that three Opus 5.5 samples wrote in [round 4](round-4.md) (3 samples × Python and Rust). One vendor, one model, as in rounds 2 and 4: this is the main limit, and finding 2 is about it.
- **Comparing programs ([r5_kit_diff.sh](tools/r5_kit_diff.sh)).** For each of the 24 kit prompts, 100 random inputs inside the signature and biased to edges (empty, one element, negatives, the integer limits, unusual characters; [r5_gen_cases.py](tools/r5_gen_cases.py)), plus 171 inputs I chose by hand from the edges each statement leaves open ([r5_probe_cases.py](tools/r5_probe_cases.py)). All six programs run on each input ([r5_run_py.py](tools/r5_run_py.py); Rust through one generated file, [r5_gen_rs_main.py](tools/r5_gen_rs_main.py), built with `rustc --edition 2021 -C overflow-checks=on`, panics caught and recorded). [r5_compare.py](tools/r5_compare.py) lists every input where the six differ. For the five state exercises, 300 random operation sequences each, same six programs ([r5_state_diff.py](tools/r5_state_diff.py)).
- **Checking the harness.** A comparison that finds nothing proves little unless it can find something. A Rust midpoint changed to `(a + b).div_euclid(2)` panics on 29 of 100 random inputs, and the comparison reports all 29.
- **Mutants ([r5_mutants.py](tools/r5_mutants.py), [r5_mutants_state.py](tools/r5_mutants_state.py)).** Every single-point change of each Python program, by its syntax tree: `<` with `<=`, `>` with `>=`, `==` with `!=`, an integer constant plus or minus one, `+` with `-`, `and` with `or`. Each mutant runs on the hidden vectors (kit) or on exercism's canonical cases as T-008 will score them (state). A mutant that passes them all is then compared with the unchanged program on the random inputs above. If it agrees everywhere it is probably equivalent; if it disagrees, it is a different program that the vectors call solved. I read every surviving mutant that disagrees and sorted it by the statement: wrong, or an edge the statement does not decide.

## Results (MEASURED)

**Comparing programs.** 2,400 random kit inputs and 171 chosen ones: the six programs agree on every one, with no panic and no exception. 1,500 state sequences: the six agree on every one, and the outputs are varied (successes, errors and values in most sequences). On the edges I chose by hand, all six programs made the same choice every time: `rpn` accepts `"007"` as 7 and refuses `"+5"`, `" 1"` and digits outside ASCII; `parse_pairs` removes spaces and keeps tabs and newlines. These are choices the statements do not make.

**Why they agree.** Removing docstrings and comments, the three Python samples wrote the identical program for 9 of 24 kit prompts and only two distinct programs for 10 more. Rust: identical for 4, two distinct for 10. The state programs differ in all 30 cases, and still agree on every sequence.

**Mutants, kit.**

| Sample | Mutants | Fail a vector | Pass all, agree with the program | Pass all, differ |
|---|---|---|---|---|
| 1 | 167 | 153 | 11 | 3 |
| 2 | 159 | 145 | 11 | 3 |
| 3 | 166 | 150 | 13 | 3 |

The three that differ are the same in every sample:

| Prompt | Mutant | A case it gets wrong | Vector that would catch it |
|---|---|---|---|
| `caesar` | upper bound of the uppercase range `<=` becomes `<` | `("Z", -1)` gives `"Z"`, should give `"Y"` | `"Z"` with a negative shift |
| `format_cents` | sign test `< 0` becomes `< -1` | `-1` gives `"0.01"`, should give `"-0.01"` | `-1` |
| `apply_swaps` | bounds test `<` becomes `<=` | first position equal to the length raises instead of being refused | a swap whose first position is the length |

**Mutants, state (exercism's canonical cases, commit `81954f93`).**

| Sample | Mutants | Fail a canonical case | Pass all, agree | Pass all, differ: wrong | differ: 0 accepted (also wrong, see "Correction") |
|---|---|---|---|---|---|
| 1 | 128 | 102 | 17 | 5 | 4 |
| 2 | 128 | 106 | 14 | 4 | 4 |
| 3 | 103 | 92 | 5 | 2 | 4 |

The wrong programs the canonical cases accept:

| Exercise | Mutant | Why the cases miss it | Samples |
|---|---|---|---|
| `bank-account` | deposit refused unless more than 1 | the smallest amount deposited in any case is 25 | 1, 2, 3 |
| `bank-account` | withdrawal refused unless more than 1 | the smallest withdrawal is 20 | 1, 2, 3 |
| `split-second-stopwatch` | a minute or second of 59 refused as out of range (two mutants) | no case advances by a time with 59 in it | 1, 2 |
| `circular-buffer` | `overwrite` into an empty buffer of capacity 1 refused | the cases overwrite only buffers of capacity 2 or more | 1 |

The four survivors of the last column, in each sample, are one edge: a deposit or withdrawal of 0, which the mutants accept. I first called it an edge the statement leaves open. It is not: the statement the samples were given (round 4) says both are refused when n "is not greater than 0", so these mutants are wrong too, and no canonical case catches them. What stays true is that exercism decides nothing about 0, so T-008's statement, taken from exercism, would not either.

## Findings

**1. Hidden vectors can be checked without any model, and the check names the missing vector.** Counting kills and reading the few survivors took minutes per set and found every gap in a form one can act on: the mutant, a case it gets wrong, the vector that closes it. This is ADR-0010's mechanism ([decision 6](../../spec/adr/0010-examples-and-law-strength.md), mutants that no law kills) turned on the census's own vectors rather than on a TRAMA program's laws. T-008 already asks for one hand-made break per task ("break the reference solution in one line and confirm the driver says `not solved`"); the tool does every one-line break instead of one, and reports the few that pass. A survivor that agrees everywhere is set aside as probably equivalent, which is the honest limit ADR-0010 also states. (MEASURED.)

**2. Programs from one model cannot find the edges a statement leaves open.** Six programs per prompt, three of them in another language, never disagreed, and where a statement was silent they all made the same choice. They agree because the samples converge, often on the very same text, so a disagreement between them is not evidence that a statement is clear. Finding the silent edges this way needs programs from other vendors, which phase A will have, or a person reading each statement against its edges, which is what docs/eval's "Every edge is stated in neutral words" asks for. Round 2 found the same convergence in syntax. (MEASURED agreement and similarity; the reason is INFERRED.)

**3. Exercism's data has the gaps of any test set written for people, and T-008 cannot fill them by editing.** Five kinds of wrong program (four in the table above, and accepting 0) pass all the cases of three state exercises. Exercism's own tracks add tests of their own, so the gaps rarely matter there; in a census they decide what counts as solved. T-008 forbids editing vectors, for good reason: the data has been used by many tracks and is more likely right than a new solution. Adding a vector is not editing one, but it is a decision T-008 does not yet make. (MEASURED gaps; INFERRED consequence.)

**4. Exercism decides nothing about an amount of 0 in `bank-account`.** Its instructions say nothing about amounts at all, and its canonical cases only refuse negatives. Round 4's statement chose "greater than 0", and against it the canonical cases accept twelve wrong programs. T-008's statement, taken from exercism with nothing added, would leave 0 open, so either it may say what 0 does, in neutral words, or no vector may ever use 0. (MEASURED; corrected after review.)

## Proposals

| Proposal | For | Status |
|---|---|---|
| Before sealing, run every single-point mutant of one reference solution per task against the vectors and read the survivors that disagree with it | docs/eval "Solved"; T-008 verification step 7 | candidate |
| Add the three kit vectors: `caesar("Z", -1)`, `format_cents(-1)`, a swap whose first position equals the length | `docs/eval/census/kit/prompts.py` | candidate |
| T-008 decides whether a task may carry added vectors, kept in a separate file with their reason and never mixed with exercism's; the five state gaps above are the first case | T-008 rule on vectors | open question |
| T-008's statement for `bank-account` says whether 0 may be deposited or withdrawn, or no vector ever uses 0 | T-008 statements | candidate |
| Read silent edges with programs from at least two vendors, or by a person against each statement; programs from one model do not show them | docs/eval phase A | candidate |

## Reproducing

From the repository root; Rust and Python 3 needed, nothing else:

```sh
sh research/claude/tools/r5_kit_diff.sh        # comparison of the six programs, random and chosen inputs
python3 research/claude/tools/r5_gen_cases.py 1 100 > /tmp/random.json
python3 research/claude/tools/r5_probe_cases.py > /tmp/probes.json
python3 research/claude/tools/r5_mutants.py docs/eval/census/kit/prompts.json research/claude/data/round-4/kit/s1/py /tmp/random.json /tmp/probes.json
python3 research/claude/tools/r5_state_diff.py research/claude/data/round-4/state 1 300
# needs a clone of exercism/problem-specifications at 81954f93:
python3 research/claude/tools/r5_mutants_state.py PATH/problem-specifications/exercises research/claude/data/round-4/state/s1/py 1 300
```

## Correction (after review)

The [first judgement of this round](validation/round-5.md) found two things, both checked again here:

- **The edge of 0 was decided.** I counted twelve survivors (four per sample) as "statement silent". [Round 4's statement](data/round-4/state/tasks.md) for `bank-account` refuses a deposit or withdrawal when n "is not greater than 0", so those mutants are wrong programs that the canonical cases accept: 23 in all, not 11. Finding 4 and the tables above now say so.
- **The percentages are not a measure.** The first version gave the share of behaviour-changing mutants that the vectors catch (98% and 96%; with the correction, 96% would be about 93%). Those shares depend on the six kinds of mutation chosen, and the repository already chose not to use a mutation score (annex F §3; ADR-0010 decision 7 lists survivors with no score). The round's output is the survivors, each with a case it gets wrong and the vector that closes it; the shares are left out of the text above.
