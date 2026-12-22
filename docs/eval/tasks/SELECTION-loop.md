# The task set where the loop appears: how it was chosen

This file belongs to [T-017](../../tasks/T-017-a-task-set-where-the-loop-appears.md). The rule and the order below were committed before any of these exercises was read for this set; the walk is added after, in a later commit.

## The sources

- `exercism/problem-specifications` at commit `81954f93026566a011560c8ae3a9a58f18c6b0fd`, the one of T-008. MIT licence, copyright Exercism.
- `exercism/python` at commit `09b1577f459f1bbdd6a4d460c87456d813dd9012` (21 December 2026), https://github.com/exercism/python, for the length of its example solutions and for nothing else. MIT licence, copyright Exercism (read in its `LICENSE`).

## The rule

1. **Candidates**: canonical data, not deprecated, at least eight cases (counted after replacement, as in [SELECTION.md](SELECTION.md)), and in neither set of T-008. The number of functions does not matter.
2. **Order**: by the tokens (o200k_base) of the example solution in the Python track, longest first; equal lengths by name. An exercise with no example there comes last, by its number of cases: there is one.
3. **Walk** from the top. An exercise is passed over only for one of these reasons, the first that applies:
   - **excluded need**: randomness, the clock or dates of the real calendar, input or output, concurrency;
   - **data**: a value that the neutral types cannot hold, such as a tree of any depth or a function;
   - **code to refactor**: the statement does not say what the code does;
   - **no mechanical comparison**: several right answers that no `compare` rule covers, or checks that are neither the result of a call nor the result or failure of one step in a list of operations.
   "No result of its own", which excluded lists of operations in T-008, excludes nothing here.
4. **Take twenty-four.** Ranks are counted among the exercises taken: the first, third, fifth and so on go to the fixed set, the others to the held-back set.
5. Nothing is added or removed by hand. The twenty-four are committed before any model is called.

**The order of the work.** The twelve fixed tasks are written first, with their Python solutions, because the gate needs nothing else. Their Rust solutions and the held-back tasks are written if the gate passes, the held-back ones by a session that does not work on the language. The gate, its threshold and what it decides do not change.

**What a model is shown.** Of a task's cases, in the source's order, the first, third, fifth and so on are examples, and the others are hidden; a case that is the first to call some function or operation, or the first to show it failing, is an example too. T-008 shows three at most. The loop corrects only what a shown example gives away, so with the plainest case of each function there would be nothing to correct whatever the program did. This was changed on seeing the prompts, before any call.

## The order

`python3 -I tools/eval/list_loop.py SOURCE PYTHON_TRACK`, on clones at the commits above (MEASURED):

| # | Exercise | Tokens of the example | Cases | Functions |
|---|---|---|---|---|
| 1 | `palindrome-products` | 896 | 13 | 2 |
| 2 | `rectangles` | 817 | 14 | 1 |
| 3 | `bowling` | 798 | 31 | 2 |
| 4 | `sgf-parsing` | 761 | 23 | 1 |
| 5 | `complex-numbers` | 710 | 40 | 9 |
| 6 | `ledger` | 608 | 11 | 1 |
| 7 | `rest-api` | 596 | 9 | 2 |
| 8 | `markdown` | 580 | 17 | 1 |
| 9 | `go-counting` | 559 | 11 | 2 |
| 10 | `linked-list` | 553 | 19 | 1 |
| 11 | `swift-scheduling` | 509 | 17 | 1 |
| 12 | `connect` | 484 | 12 | 1 |
| 13 | `split-second-stopwatch` | 476 | 29 | 1 |
| 14 | `pov` | 440 | 15 | 2 |
| 15 | `say` | 438 | 19 | 1 |
| 16 | `forth` | 426 | 55 | 2 |
| 17 | `phone-number` | 411 | 18 | 1 |
| 18 | `simple-linked-list` | 386 | 27 | 1 |
| 19 | `rational-numbers` | 372 | 43 | 8 |
| 20 | `circular-buffer` | 363 | 14 | 1 |
| 21 | `dot-dsl` | 343 | 19 | 1 |
| 22 | `ocr-numbers` | 335 | 17 | 1 |
| 23 | `parallel-letter-frequency` | 330 | 13 | 1 |
| 24 | `grep` | 323 | 25 | 1 |
| 25 | `react` | 319 | 14 | 1 |
| 26 | `wordy` | 316 | 27 | 1 |
| 27 | `robot-simulator` | 310 | 18 | 2 |
| 28 | `binary-search-tree` | 305 | 10 | 2 |
| 29 | `tournament` | 304 | 12 | 1 |
| 30 | `tree-building` | 301 | 16 | 1 |
| 31 | `affine-cipher` | 288 | 16 | 2 |
| 32 | `protein-translation` | 273 | 30 | 1 |
| 33 | `custom-set` | 260 | 40 | 9 |
| 34 | `zipper` | 259 | 14 | 2 |
| 35 | `bank-account` | 255 | 17 | 1 |
| 36 | `twelve-days` | 254 | 15 | 1 |
| 37 | `house` | 252 | 14 | 1 |
| 38 | `change` | 250 | 13 | 1 |
| 39 | `kindergarten-garden` | 242 | 17 | 1 |
| 40 | `meetup` | 235 | 95 | 1 |
| 41 | `dominoes` | 224 | 13 | 1 |
| 42 | `baffling-birthdays` | 221 | 17 | 3 |
| 43 | `satellite` | 218 | 9 | 1 |
| 44 | `perfect-numbers` | 211 | 14 | 1 |
| 45 | `resistor-color-trio` | 203 | 10 | 1 |
| 46 | `book-store` | 201 | 18 | 1 |
| 47 | `grade-school` | 197 | 20 | 3 |
| 48 | `queen-attack` | 190 | 13 | 2 |
| 49 | `variable-length-quantity` | 189 | 31 | 2 |
| 50 | `all-your-base` | 188 | 21 | 1 |
| 51 | `list-ops` | 182 | 23 | 8 |
| 52 | `clock` | 181 | 52 | 4 |
| 53 | `simple-cipher` | 173 | 12 | 3 |
| 54 | `crypto-square` | 163 | 8 | 1 |
| 55 | `space-age` | 160 | 9 | 1 |
| 56 | `largest-series-product` | 155 | 15 | 1 |
| 57 | `luhn` | 143 | 22 | 1 |
| 58 | `roman-numerals` | 142 | 27 | 1 |
| 59 | `dnd-character` | 138 | 19 | 3 |
| 60 | `triangle` | 131 | 21 | 3 |
| 61 | `allergies` | 125 | 50 | 2 |
| 62 | `saddle-points` | 125 | 9 | 1 |
| 63 | `killer-sudoku-helper` | 117 | 13 | 1 |
| 64 | `line-up` | 117 | 25 | 1 |
| 65 | `atbash-cipher` | 112 | 14 | 2 |
| 66 | `darts` | 108 | 13 | 1 |
| 67 | `rotational-cipher` | 107 | 10 | 1 |
| 68 | `series` | 102 | 11 | 1 |
| 69 | `isbn-verifier` | 101 | 21 | 1 |
| 70 | `run-length-encoding` | 97 | 13 | 3 |
| 71 | `grains` | 96 | 11 | 2 |
| 72 | `binary-search` | 95 | 11 | 1 |
| 73 | `flatten-array` | 93 | 11 | 1 |
| 74 | `raindrops` | 93 | 18 | 1 |
| 75 | `matrix` | 86 | 8 | 2 |
| 76 | `difference-of-squares` | 85 | 9 | 3 |
| 77 | `pascals-triangle` | 84 | 8 | 1 |
| 78 | `matching-brackets` | 80 | 20 | 1 |
| 79 | `transpose` | 80 | 12 | 1 |
| 80 | `secret-handshake` | 71 | 11 | 1 |
| 81 | `high-scores` | 66 | 12 | 8 |
| 82 | `hamming` | 58 | 9 | 1 |
| 83 | `prime-factors` | 54 | 12 | 1 |
| 84 | `anagram` | 51 | 18 | 1 |
| 85 | `word-count` | 50 | 14 | 1 |
| 86 | `micro-blog` | 45 | 12 | 1 |
| 87 | `acronym` | 44 | 9 | 1 |
| 88 | `strain` | 37 | 14 | 2 |
| 89 | `leap` | 32 | 9 | 1 |
| 90 | `pangram` | 29 | 10 | 1 |
| 91 | `reverse-string` | 11 | 9 | 1 |
| 92 | `intergalactic-transmission` | none | 26 | 2 |

## The walk

Made by an agent that worked on nothing else, from the statements and the data of the source, so that the session building the fixed tasks does not read the held-back ones. It stops at #36, with twenty-four taken and twelve passed over.

| # | Exercise | Verdict | Why |
|---|---|---|---|
| 1 | `palindrome-products` | **fixed** | several functions; numbers |
| 2 | `rectangles` | **held back** | one function; collections |
| 3 | `bowling` | **fixed** | operations on one value; state |
| 4 | `sgf-parsing` | passed over | data: a tree of any depth |
| 5 | `complex-numbers` | **held back** | several functions; numbers; 12 cases left out, 28 remain |
| 6 | `ledger` | passed over | code to refactor, given only in each track's language |
| 7 | `rest-api` | **fixed** | several functions; state; 1 case left out, 8 remain |
| 8 | `markdown` | passed over | code to refactor; the statement does not say what is translated to what |
| 9 | `go-counting` | **held back** | several functions; collections |
| 10 | `linked-list` | **fixed** | operations on one value; state |
| 11 | `swift-scheduling` | passed over | excluded need: dates of the real calendar |
| 12 | `connect` | **held back** | one function; collections |
| 13 | `split-second-stopwatch` | **fixed** | operations on one value; state |
| 14 | `pov` | passed over | data: a tree of any depth |
| 15 | `say` | **held back** | one function; text |
| 16 | `forth` | **fixed** | several functions; state |
| 17 | `phone-number` | **held back** | one function; text |
| 18 | `simple-linked-list` | **fixed** | operations on one value; state; one of two contradictory groups left out |
| 19 | `rational-numbers` | **held back** | several functions; numbers |
| 20 | `circular-buffer` | **fixed** | operations on one value; state |
| 21 | `dot-dsl` | **held back** | one function; text; 3 cases left out, 16 remain |
| 22 | `ocr-numbers` | **fixed** | one function; text |
| 23 | `parallel-letter-frequency` | passed over | excluded need: concurrency |
| 24 | `grep` | passed over | excluded need: reads files |
| 25 | `react` | passed over | data: functions as values |
| 26 | `wordy` | **held back** | one function; text |
| 27 | `robot-simulator` | **fixed** | several functions; state |
| 28 | `binary-search-tree` | passed over | data: a tree of any depth in five of ten cases |
| 29 | `tournament` | **held back** | one function; text |
| 30 | `tree-building` | passed over | data: a tree of any depth |
| 31 | `affine-cipher` | **fixed** | several functions; text |
| 32 | `protein-translation` | **held back** | one function; text |
| 33 | `custom-set` | **fixed** | several functions; collections |
| 34 | `zipper` | passed over | data: a tree of any depth |
| 35 | `bank-account` | passed over | excluded need: concurrency |
| 36 | `twelve-days` | **held back** | one function; text |

**The fixed set**: state 8, text 2, numbers 1, collections 1. **The held-back set**: text 7, collections 3, numbers 2, state 0. The alternation was fixed before the walk and gave this split by chance: the two sets have the same spread of sizes and not the same kinds of task, so a figure of one is not a check of the other on tasks with state.

**Verdicts that could be read otherwise**, each settled by the rule's own words and before any model was called. Changing one would swap the two sets from that rank on.

- `split-second-stopwatch` needs no clock: time is an operation of the data that advances by an amount.
- `go-counting` has one right answer, part of it a set; the comparison without order has to reach inside a result, which is one of the extensions of the driver.
- `tournament`: the statement speaks of a file, and the data holds lines in and lines out.
- `rest-api`: every argument and response is a plain value.
- `dot-dsl`: the values of mixed types are in three cases only.
