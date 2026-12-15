# Round 5, judged

[Round 5](../round-5.md): does passing the hidden vectors mean solving the task?

**In short: the tool is the best idea of the five rounds, and every number reproduces; one classification is wrong, and fixing it makes the round's point stronger.** The "silent" edge of `bank-account` is decided by round 4's own statement, so those twelve survivors are wrong programs the canonical cases accept, and the state kill rate is about 93%, not 96%.

## What was rerun

- `r5_mutants.py` on all three kit samples: 167, 159 and 166 mutants; 153, 145 and 150 fail a vector; 11, 11 and 13 agree; 3 differ in each, the same three as the round (`caesar` upper bound, `format_cents` sign test, `apply_swaps` first bound).
- `r5_mutants_state.py` on all three state samples against exercism at `81954f93`: 128/102/17/9, 128/106/14/8 and 103/92/5/6 (mutants, killed, agree, differ). Same as the round.
- The smallest amounts in `bank-account`'s canonical cases: deposits 25, withdrawals 20 (and −50 for the refused ones). Same as the round.
- **Are the agreeing survivors really equivalent?** The round sets them aside as probably equivalent. I printed the 11 of kit sample 1 and read each: all are equivalent within the signature's domain (for example `(ord(ch) + 65 + k) % 26` against `(ord(ch) - 65 + k) % 26`, which differ by 130, a multiple of 26; a neighbour offset `r - dr` for `r + dr` over a symmetric set; a bound of `-1 <=` on positions the signature says are natural). The assumption holds on that sample.

## The correction

The round counts four survivors per sample as "statement silent": a deposit or withdrawal of 0, which "the exercise" leaves open. But the programs were written from round 4's statement, which says `deposit(n)` and `withdraw(n)` give `"error"` when "n is not greater than 0" ([state/tasks.md](../data/round-4/state/tasks.md), lines 93 and 94). Against the statement the samples had, a mutant that accepts 0 is wrong. Exercism's own `instructions.md` for `bank-account` says nothing about amounts at all, not even that negatives are refused; that comes only from its canonical cases.

So, for the state exercises: 359 mutants, 300 killed, 36 agree, and 23 wrong programs that pass every canonical case (11 the round lists plus these 12). The kill rate among mutants that change behaviour is 300 of 323, about 93%. Finding 4's proposal stands and becomes more pressing: the statement T-008 will take from exercism, with nothing added, does not decide 0 either.

## A caution on the percentages

The second research round rejected a mutation score as "inflated, depressed and unreliable in known ways" (annex F §3), and ADR-0010 decision 7 lists survivors with no score. The round's actionable output, the surviving mutant, a case it gets wrong and the vector that closes it, fits that rule. Its headline percentages are exactly the kind of score the repository chose not to use, and they depend on the mutation operators chosen (six kinds here). They are better left out of anything that decides.

## Ideas

### Before sealing, run every single-point mutant of one reference solution against the vectors and read the survivors: advance

- **New?** Yes for vectors. ADR-0010 applies mutants to TRAMA laws; T-008 step 7 does one hand-made break per task. Doing every one-line break and reading the few that pass is new and cheap.
- **Evidence.** Reproduced on six samples; it found the same gaps in each.
- **Worth.** Directly on what "solved" means in the census, at the cost of minutes per task.
- **To advance.** A step in T-008's verification, after step 7, reporting survivors only, with no score.

### Add three kit vectors (`caesar("Z", -1)`, `format_cents(-1)`, a swap whose first position equals the length): advance

- **Evidence.** Each closes a survivor seen in all three samples; each is decided by the prompt's own words.
- **Worth.** Small. T-008 sets the kit aside as material for the check of meaning in T-010, so these matter only if the kit is used.
- **To advance.** A one-line change to `docs/eval/census/kit/prompts.py` when the kit is next touched; not urgent.

### May a T-008 task carry added vectors, in a separate file?: refine

- **Evidence.** Four (now five, with 0) wrong behaviours pass exercism's cases.
- **To advance.** It is the creator's question. The round should state it with the corrected count and with the fact that T-008's statements add nothing to exercism's prose, so every edge exercism leaves open stays open.

### `bank-account`'s statement says what 0 does: refine

- The proposal is right; the reason given ("decided nowhere") is not. Restate it as: exercism decides nothing about amounts; round 4's statement chose "greater than 0"; T-008's statement, taken without additions, will choose nothing, so either T-008 allows that one line or no vector may use 0.

### Read silent edges with programs from several vendors or by a person: drop

- **New?** No. Phase B already uses three vendors, and docs/eval already asks that "every edge is stated in neutral words", which is the person reading each statement. The round's evidence, that one model's samples agree, is right and is the same as round 2's.
