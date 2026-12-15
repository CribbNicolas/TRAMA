# The task set: how it was chosen

This file belongs to [T-008](../../tasks/T-008-the-task-set.md). It fixes the rule and the order of the walk **before any exercise is read**; the columns of verdicts are filled in a later commit, as the walk goes.

## The source

- `exercism/problem-specifications` at commit `81954f93026566a011560c8ae3a9a58f18c6b0fd` (2 December 2026), https://github.com/exercism/problem-specifications. MIT licence, copyright Exercism (read in its `LICENSE`).
- MEASURED, `python3 -I tools/eval/list_tasks.py SOURCE` on a clone at that commit:
  - 152 exercises; 13 deprecated; 143 with canonical data; 135 with data and not deprecated.
  - Of those 135: 100 ask for one function; 81 of them have at least eight cases; 34 have a case that expects a failure; the median exercise has 13 cases.

## The rule

1. **Eligible**: canonical data, not deprecated, one function (one `property`), at least eight cases.
   - **Cases are counted after replacement.** A case that a later case reimplements (the field `reimplements` names its uuid) is replaced by it and not counted. Keeping both would give two expected values for the same call. This rule was fixed before the walk. It makes 81 exercises eligible, where counting replaced cases made 83 (T-008, "What exists today").
2. **Order**: the eligible slugs sorted by name, then shuffled with Python's `random.Random(1)`.
3. **Walk** from the top. For each exercise, in this order:
   - pass it over, with the reason, if it needs what the tasks exclude: randomness, the clock or dates of the real calendar, input or output, concurrency, or data the neutral types cannot hold; or if its data needs a judge of its own (several right answers that no `compare` rule covers);
   - give it a family by what its statement is mostly about, before looking at whether that family has room: `state`, `text`, `numbers` or `collections`;
   - take it if its family has room, else pass it over as `family full`.
4. **Room**: three per family for the fixed set; then three per family for the held-back set.
5. If the list ends before a family is full, that set is smaller in that family, and this file says so. Nothing is added by hand.

## The walk

| # | Exercise | Family | Verdict |
|---|---|---|---|
| 1 | `split-second-stopwatch` | | |
| 2 | `armstrong-numbers` | | |
| 3 | `circular-buffer` | | |
| 4 | `alphametics` | | |
| 5 | `pig-latin` | | |
| 6 | `ledger` | | |
| 7 | `meetup` | | |
| 8 | `sum-of-multiples` | | |
| 9 | `isogram` | | |
| 10 | `bob` | | |
| 11 | `react` | | |
| 12 | `food-chain` | | |
| 13 | `scrabble-score` | | |
| 14 | `word-search` | | |
| 15 | `parallel-letter-frequency` | | |
| 16 | `two-bucket` | | |
| 17 | `yacht` | | |
| 18 | `word-count` | | |
| 19 | `resistor-color-tolerance` | | |
| 20 | `grep` | | |
| 21 | `prism` | | |
| 22 | `dot-dsl` | | |
| 23 | `ocr-numbers` | | |
| 24 | `change` | | |
| 25 | `perfect-numbers` | | |
| 26 | `state-of-tic-tac-toe` | | |
| 27 | `camicia` | | |
| 28 | `sublist` | | |
| 29 | `house` | | |
| 30 | `rotational-cipher` | | |
| 31 | `bank-account` | | |
| 32 | `satellite` | | |
| 33 | `swift-scheduling` | | |
| 34 | `poker` | | |
| 35 | `flower-field` | | |
| 36 | `leap` | | |
| 37 | `save-the-cow` | | |
| 38 | `pangram` | | |
| 39 | `hamming` | | |
| 40 | `wordy` | | |
| 41 | `matching-brackets` | | |
| 42 | `line-up` | | |
| 43 | `largest-series-product` | | |
| 44 | `transpose` | | |
| 45 | `luhn` | | |
| 46 | `resistor-color-trio` | | |
| 47 | `kindergarten-garden` | | |
| 48 | `crypto-square` | | |
| 49 | `phone-number` | | |
| 50 | `isbn-verifier` | | |
| 51 | `simple-linked-list` | | |
| 52 | `twelve-days` | | |
| 53 | `pascals-triangle` | | |
| 54 | `reverse-string` | | |
| 55 | `space-age` | | |
| 56 | `all-your-base` | | |
| 57 | `game-of-life` | | |
| 58 | `sgf-parsing` | | |
| 59 | `binary-search` | | |
| 60 | `micro-blog` | | |
| 61 | `darts` | | |
| 62 | `rectangles` | | |
| 63 | `prime-factors` | | |
| 64 | `markdown` | | |
| 65 | `tree-building` | | |
| 66 | `acronym` | | |
| 67 | `roman-numerals` | | |
| 68 | `raindrops` | | |
| 69 | `anagram` | | |
| 70 | `secret-handshake` | | |
| 71 | `connect` | | |
| 72 | `killer-sudoku-helper` | | |
| 73 | `protein-translation` | | |
| 74 | `say` | | |
| 75 | `saddle-points` | | |
| 76 | `series` | | |
| 77 | `dominoes` | | |
| 78 | `linked-list` | | |
| 79 | `book-store` | | |
| 80 | `tournament` | | |
| 81 | `flatten-array` | | |
