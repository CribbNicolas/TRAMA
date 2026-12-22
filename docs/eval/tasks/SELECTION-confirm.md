# The confirmation set: how it was chosen

This file belongs to [T-027](../../tasks/T-027-the-cost-of-writing.md). The leaner TRAMA of part 3 was made by looking at the eleven fixed tasks; these are eleven others, to see whether its gain holds.

- **Source**: the one of [SELECTION.md](SELECTION.md), at the same commit.
- **Rule**: the walk of SELECTION.md, in its order. The exercises it passed over in both passes only because their family was full, and that are in neither set of [SELECTION-loop.md](SELECTION-loop.md): the first four of each family. Nothing is added or removed by hand.
- **Result**: `text` 4 (`word-count`, `house`, `rotational-cipher`, `pangram`); `numbers` 4 (`change`, `perfect-numbers`, `leap`, `largest-series-product`); `collections` 3 (`binary-search`, `saddle-points`, `dominoes`), which is all that is left of it. No `state`: the source has no more that can be compared by one result.
- **Taken in a session that works on the language.** Their statements were read while writing their Python solutions, after the variants they test were fixed. They are not a held-back set. Once a change to the language is made by looking at their answers, they stop confirming anything.
- **Results in any order** are accepted where the statement gives none: `change` and `saddle-points`.
- **One sentence is removed**, from `perfect-numbers`: the one that makes the task depend on "your language track".
- Reference solutions are in Python only; `check_tasks.py --solve --break` runs them.
