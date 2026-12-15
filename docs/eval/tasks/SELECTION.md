# The task set: how it was chosen

This file belongs to [T-008](../../tasks/T-008-the-task-set.md). The rule and the order of the walk were committed before any exercise was read; the families and verdicts were added after, in a later commit.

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
   - two reasons were made precise during the walk, at the first exercise each one met, and are applied to every exercise alike:
     - **no result of its own**: the case's `expected` is empty and the checks sit inside a list of operations. There is no single result to compare without reshaping the data (first met at #1).
     - **code to refactor**: the statement asks to rewrite code that each track supplies in its own language, and says nothing of what the code does. The behaviour is in the vectors only (first met at #6);
   - give it a family by what its statement is mostly about, before looking at whether that family has room: `state`, `text`, `numbers` or `collections`;
   - take it if its family has room, else pass it over as `family full`.
4. **Room**: three per family for the fixed set; then three per family for the held-back set.
   - **Two passes.** The first pass walks the whole list for the fixed set. The second walks the same list again for the held-back set, skipping what the first took or passed over for a reason of its own. The creator chose this when the walk showed that the fixed set could not reach twelve: there are only two `state` exercises, so the original wording ("when the fixed set has its twelve, the walk goes on") would have left the held-back set empty.
5. If the list ends before a family is full, that set is smaller in that family, and this file says so. Nothing is added by hand.

## The result

- **Fixed, 11 tasks**: `state` 2 (`camicia`, `save-the-cow`); `text` 3 (`pig-latin`, `isogram`, `bob`); `numbers` 3 (`armstrong-numbers`, `alphametics`, `sum-of-multiples`); `collections` 3 (`yacht`, `state-of-tic-tac-toe`, `sublist`).
- **Held back, 9 tasks**: `state` 0; `text` 3 (`food-chain`, `scrabble-score`, `word-search`); `numbers` 3 (`two-bucket`, `resistor-color-tolerance`, `prism`); `collections` 3 (`poker`, `flower-field`, `game-of-life`).
- **Smaller than planned**: of the 81 eligible exercises, only two are a structure changed step by step that can be compared by one result. Both went to the fixed set, so `state` has two fixed tasks and no held-back ones. Five more `state` exercises were passed over: four have no result of their own, and one requires concurrency.
- Families are given by what the statement is mostly about. Where it could be read two ways, the column "Why" says what decided it: a board or grid of cells is `collections`; words and letters in a grid are `text`.

## The walk

| # | Exercise | Family | Why | First pass | Second pass |
|---|---|---|---|---|---|
| 1 | `split-second-stopwatch` | state | excluded: no result of its own (`expected` is empty; the checks are inside the operations) | passed over | passed over |
| 2 | `armstrong-numbers` | numbers | digits and powers | **fixed** | taken already |
| 3 | `circular-buffer` | state | excluded: no result of its own (`expected` is empty; the checks are inside the operations) | passed over | passed over |
| 4 | `alphametics` | numbers | digits assigned to letters so that a sum holds | **fixed** | taken already |
| 5 | `pig-latin` | text | rules over the letters of words | **fixed** | taken already |
| 6 | `ledger` | text | excluded: the statement is code to refactor, given only in each track's language; it does not state the task | passed over | passed over |
| 7 | `meetup` | numbers | excluded: dates of the real calendar | passed over | passed over |
| 8 | `sum-of-multiples` | numbers | multiples below a limit | **fixed** | taken already |
| 9 | `isogram` | text | repeated letters | **fixed** | taken already |
| 10 | `bob` | text | classifying a sentence | **fixed** | taken already |
| 11 | `react` | state | excluded: no result of its own (`expected` is empty; the checks are inside the operations); its cells carry code as strings | passed over | passed over |
| 12 | `food-chain` | text | generating verses | family full | **held back** |
| 13 | `scrabble-score` | text | letters to values | family full | **held back** |
| 14 | `word-search` | text | words found in a grid of letters | family full | **held back** |
| 15 | `parallel-letter-frequency` | text | excluded: asks for parallel computation (concurrency) | passed over | passed over |
| 16 | `two-bucket` | numbers | measures reached by pouring | family full | **held back** |
| 17 | `yacht` | collections | patterns in a list of dice | **fixed** | taken already |
| 18 | `word-count` | text | words in a sentence | family full | family full |
| 19 | `resistor-color-tolerance` | numbers | colour bands to a value and a tolerance | family full | **held back** |
| 20 | `grep` | text | excluded: reads files (input and output) | passed over | passed over |
| 21 | `prism` | numbers | geometry of a beam and its angles | family full | **held back** |
| 22 | `dot-dsl` | text | parsing a small language | family full | family full |
| 23 | `ocr-numbers` | text | characters of a grid read as digits | family full | family full |
| 24 | `change` | numbers | the fewest coins for a sum | family full | family full |
| 25 | `perfect-numbers` | numbers | aliquot sums | family full | family full |
| 26 | `state-of-tic-tac-toe` | collections | rules over a board | **fixed** | taken already |
| 27 | `camicia` | state | decks and a pile changed round by round until the game ends | **fixed** | taken already |
| 28 | `sublist` | collections | relations between two lists | **fixed** | taken already |
| 29 | `house` | text | generating verses | family full | family full |
| 30 | `rotational-cipher` | text | shifting letters | family full | family full |
| 31 | `bank-account` | state | excluded: the statement requires access from several threads in parallel (concurrency) | passed over | passed over |
| 32 | `satellite` | collections | excluded: a tree of any depth, which the neutral types cannot hold | passed over | passed over |
| 33 | `swift-scheduling` | text | excluded: dates of the real calendar | passed over | passed over |
| 34 | `poker` | collections | ranking hands of cards | family full | **held back** |
| 35 | `flower-field` | collections | counts of neighbours on a board | family full | **held back** |
| 36 | `leap` | numbers | divisibility of a year number | family full | family full |
| 37 | `save-the-cow` | state | a game changed guess by guess | **fixed** | taken already |
| 38 | `pangram` | text | letters of a sentence | family full | family full |
| 39 | `hamming` | text | differences between two strands of letters | family full | family full |
| 40 | `wordy` | text | parsing a question | family full | family full |
| 41 | `matching-brackets` | text | brackets in a string | family full | family full |
| 42 | `line-up` | text | formatting an ordinal | family full | family full |
| 43 | `largest-series-product` | numbers | products of digits | family full | family full |
| 44 | `transpose` | text | rows of text turned into columns | family full | family full |
| 45 | `luhn` | numbers | a checksum over digits | family full | family full |
| 46 | `resistor-color-trio` | numbers | colour bands to a value | family full | family full |
| 47 | `kindergarten-garden` | text | decoding a diagram of letters | family full | family full |
| 48 | `crypto-square` | text | encoding a text | family full | family full |
| 49 | `phone-number` | text | cleaning and validating a number written as text | family full | family full |
| 50 | `isbn-verifier` | numbers | a checksum over digits | family full | family full |
| 51 | `simple-linked-list` | state | excluded: no result of its own (`expected` is empty; the checks are inside the operations) | passed over | passed over |
| 52 | `twelve-days` | text | generating verses | family full | family full |
| 53 | `pascals-triangle` | numbers | rows of sums | family full | family full |
| 54 | `reverse-string` | text | reversing a string | family full | family full |
| 55 | `space-age` | numbers | ratios of orbital periods | family full | family full |
| 56 | `all-your-base` | numbers | changing the base of a number | family full | family full |
| 57 | `game-of-life` | collections | one generation of a grid of cells | family full | **held back** |
| 58 | `sgf-parsing` | text | excluded: a tree of any depth, which the neutral types cannot hold | passed over | passed over |
| 59 | `binary-search` | collections | searching a sorted list | family full | family full |
| 60 | `micro-blog` | text | truncating a post | family full | family full |
| 61 | `darts` | numbers | distance from the centre | family full | family full |
| 62 | `rectangles` | collections | rectangles on a board of characters | family full | family full |
| 63 | `prime-factors` | numbers | factoring | family full | family full |
| 64 | `markdown` | text | excluded: the statement is code to refactor, given only in each track's language; it does not state the task | passed over | passed over |
| 65 | `tree-building` | collections | excluded: the statement is code to refactor, given only in each track's language; it does not state the task; a tree of any depth, which the neutral types cannot hold | passed over | passed over |
| 66 | `acronym` | text | initials of words | family full | family full |
| 67 | `roman-numerals` | numbers | numbers to numerals | family full | family full |
| 68 | `raindrops` | numbers | divisibility | family full | family full |
| 69 | `anagram` | text | rearranged letters | family full | family full |
| 70 | `secret-handshake` | numbers | bits of a number | family full | family full |
| 71 | `connect` | collections | paths across a board | family full | family full |
| 72 | `killer-sudoku-helper` | numbers | combinations of digits with a sum | family full | family full |
| 73 | `protein-translation` | text | codons to names | family full | family full |
| 74 | `say` | text | numbers spelled in words | family full | family full |
| 75 | `saddle-points` | collections | maxima and minima in a matrix | family full | family full |
| 76 | `series` | text | substrings of a string | family full | family full |
| 77 | `dominoes` | collections | chaining pairs | family full | family full |
| 78 | `linked-list` | state | excluded: no result of its own (`expected` is empty; the checks are inside the operations) | passed over | passed over |
| 79 | `book-store` | numbers | the cheapest grouping of discounts | family full | family full |
| 80 | `tournament` | text | tallying results into a formatted table | family full | family full |
| 81 | `flatten-array` | collections | excluded: a list nested to any depth, with nulls, which the neutral types cannot hold | passed over | passed over |
