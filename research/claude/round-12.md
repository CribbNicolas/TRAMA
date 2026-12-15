# Round 12: is a card cheaper than the definition it stands for?

**Question.** The card raised in review (R5-DA) is what `trama_view` would show of a definition so that its body need not be opened: "the signature, effects and failure types, in-place parameters, cost class when above linear, the doc line, the law statements verbatim and one filled example; target 60 to 80 tokens" (`docs/review/_records/round-5/DA.md`, item 1). TRAMA-00 names it as the design question behind the second pillar, and it is in ADR-0020 ("What a definition shows so that its body is not opened"), T-006 question 4 and [IDEAS](../../docs/review/IDEAS.md) row 251. A card only saves reading if it is shorter than what it replaces. How does it compare with the definitions TRAMA has, and with the definitions of a large codebase?

**New, as far as the repository goes.** No document compares the size of a card with the size of the definition (searched for card with body, longer, shorter, smaller; laws with tokens and cost). Annex K's "needed" counts the signature and docstring of a referenced definition, with no laws. Round 1 measured how long TRAMA definitions are, not how long their cards would be.

**Short answer.** With the laws written out, the card is longer than the whole definition for two of the five functions with laws in `spec/examples`, and for 11 of the 17 in the repository. Over the five, showing the cards costs 12% more tokens than showing the definitions. With the laws listed by name instead (`law top_is_bounded`), every card is shorter than its definition and the cards save 48%. Short definitions are not the problem: the doc lines and header alone save 76% over all TRAMA functions, close to what a header and docstring save in Python's standard library. The laws are.

## Method and limits

- **TRAMA definitions** (`data/round-12/trama_defs.py`): every `fn` in the `.trama` files of the repository outside `research/claude`, `spec/` first, a definition with the same text counted once. That is 382 functions.
  - A function's laws are the laws in the same file that call it by its short name. 17 functions have one or more. Five are in `spec/examples`: `kernel.norm2`, `kernel.histogram`, `settings.parse`, `settings.port` and `shop.top`. The other 12 are in review records, and five of those are copies or variants of `shop.top`.
  - The split into doc lines, header and body is by lines and brackets, not by the grammar.
- **Cards**, each against the **definition** (doc lines, header and body: the canonical text that `body` returns):
  - *floor*: the doc lines and the header (name, parameters, return type and effect row as written). It is what every card variant starts from.
  - *law names*: the floor and one line `law <name>` per law.
  - *laws verbatim*: the floor and the text of each law, as R5-DA proposes.
  - *law names and example*: law names, plus the example ADR-0010 decision 5 would pick: the shortest law without parameters whose calls of the function have no empty literal. The decision's token limit has no value in the specification, so none is applied.
- **Python 3.13 standard library** (`data/round-12/py_defs.py`, Python's own `ast`): 13,001 functions and methods, not nested in another function, with folders named `test` or `tests` skipped, each dedented. Card: the header with the whole docstring, or with its first line. 42 one-line definitions keep their body on the header line, so their card equals the definition.
- **Tokens**: `o200k_base` through `js-tiktoken`, the copy already installed in `research/claude/tools`. Every number is MEASURED with `tools/r12_cards.sh`, which writes `data/round-12/out/trama.tsv` and `summary.tsv`. Two runs gave byte-identical output.
- **Limits.**
  - The TRAMA set with laws is tiny and repeats `shop.top`, so its figures are counts of these files, not a distribution.
  - The standard library is one codebase written by people over decades. Most TRAMA here was written by models in review.
  - This measures tokens shown. It does not measure whether a reader needs the laws to use the function, which only the card ablation proposed in review can say.

## Results

The five functions with laws in `spec/examples`, in tokens:

| Function | Laws | Definition | Floor | Law names | Laws verbatim | Law names and example |
|---|---|---|---|---|---|---|
| `kernel.norm2` | 1 | 33 | 21 | 28 | **45** | 28 |
| `kernel.histogram` | 1 | 50 | 18 | 23 | 41 | 23 |
| `settings.parse` | 2 | 152 | 40 | 54 | 126 | 96 |
| `settings.port` | 1 | 67 | 31 | 37 | 63 | 37 |
| `shop.top` | 4 | 84 | 34 | 57 | **158** | 57 |

Bold: longer than the definition. Only `settings.parse` has a law that qualifies as an example.

Tokens saved by showing cards in place of definitions:

| Set | Floor | Law names | Laws verbatim | Law names and example | Cards no shorter than the definition, laws verbatim |
|---|---|---|---|---|---|
| `spec/examples`, 5 functions | 62.7% | 48.4% | −12.2% | 37.6% | 2 of 5 |
| Whole repository, 17 functions | 59.9% | 44.6% | −23.7% | 40.8% | 11 of 17 |

If the view showed the definition whenever the card is no shorter, laws verbatim would save 10.1% and 10.3%. That rule changes nothing for the other variants.

Doc lines and header against the whole definition, for every function:

| | Functions | Median definition | 80 tokens or fewer | Saved by doc and header |
|---|---|---|---|---|
| TRAMA | 382 | 26 | 85.3% | 76.1% |
| Python 3.13 standard library | 13,001 | 57 | 61.9% | 72.5% (whole docstring), 86.4% (its first line) |

## Findings

**1. Laws as written cost about as much as the body they describe, and often more.** A law is a call of the function with inputs and an expected relation, written in the same words as the body. The four laws of `shop.top` take 124 tokens. Its body takes 50 and its whole definition 84, so its card with the laws verbatim is 158 tokens, twice the review's own upper target of 80. Across the repository, that card is no shorter than the definition for 11 of 17 functions. Even with a rule that shows the definition when it is shorter, laws verbatim save about a tenth. A card built this way is mostly a second copy of the code, in another form.

**2. Law names carry most of what fits in the target.** The laws of the examples are named as statements: `top_is_bounded`, `top_ignores_unpaid`, `parse_skips_blanks_and_comments`, `port_has_a_default`. Listing them by name keeps every card in `spec/examples` at 57 tokens or less, inside the 60-to-80 target, and saves 48% against the definitions. A reader who wants a statement asks `trama_view` with detail `laws`, which TRAMA-02 §9 already has. Nearly all law names in the repository's `.trama` files are statements. A few are not: `mean_is_mean`, `l`, `u`. Once names are on the card, a name that says nothing costs the reader a call.

**3. The example rule of ADR-0010 seldom fires on these laws.** Only `settings.parse` has a law without parameters whose call has no empty literal, and it adds 42 tokens. `shop.top`'s only law without parameters is `top([], 3) == []`, which annex F §8.2 already says teaches nothing, so its card shows no example. This is not a fault of the rule. It says that a filled example has to be written on purpose, with a non-trivial input, for the card to have one.

**4. Short definitions do not remove the saving; the laws do.** TRAMA's short definitions might be expected to leave a card little to save: the median here is 26 tokens, and round 1 found 52 on R4-J2's solutions. They do not. The header is short too, so the doc lines and header save 76% over all 382 functions, against 72.5% for a header with its whole docstring in the standard library. In the standard library the saving comes mostly from long functions (15% of them are above 200 tokens and hold 55% of the tokens); in TRAMA it comes from many small ones. So the soft size limit per definition (IDEAS rows 299 and 311) and the card do not work against each other. What does work against the card is adding a field written in the same words as the body.

## Proposals

For the creator, each a yes or no. Nothing in `spec/` is edited.

1. **The card lists laws by name, with their state, and the statements stay under detail `laws`.** For R5-DA's card in ADR-0020 and IDEAS row 251. It keeps every example card inside the review's own target, where laws verbatim exceed the definition on two of five.
2. **When a card would be no shorter than the definition, the view shows the definition.** The server compares lengths it already holds. Comparing bytes keeps the rule free of a tokenizer, the concern annex G raises about budgets in tokens. With proposal 1 it rarely fires, but it bounds the cost of any field added to the card later.
3. **The card ablation proposed in review splits its laws arm in two.** IDEAS row 252 and R5-DA's week 2 ablate "plus laws and example". That arm should be run twice, with law names and with laws verbatim, and each arm should report its tokens against the definitions it replaced. Otherwise a gain or a loss from the laws cannot be told apart from their cost.

## Reproducing

```
research/claude/tools/r12_cards.sh
```

It needs Python 3 and Node with `research/claude/tools/node_modules` already installed. It reads the `.trama` files of the repository and the standard library of the Python that runs it. `versions.txt` records the versions, the library's path and the SHA-256 of the extracted definitions.

## Correction (after review)

The [judgement of round 12](validation/round-12.md) found one error and refined two proposals.

- **Finding 1 compared the wrong things for a reader who needs the laws.** A law states a relation that the body does not state, so for that reader the alternative to the card is the definition plus its laws, not the definition alone. Against that baseline, the card with the laws verbatim always saves exactly the body: 50 of 208 tokens for `shop.top`. ~~A card built this way is mostly a second copy of the code, in another form.~~ What finding 1 measures is the price of the laws, not a fault of the card. What holds without any baseline is the conflict inside R5-DA: its field list and its 60-to-80 target cannot both hold for `shop.top` (158 tokens), its four-law review copies (163 to 170) or `settings.parse` (126).
- **Proposal 1 (laws by name) waits on the ablation.** It contradicts "its laws as written" in TRAMA-00 and ADR-0020 and gives up what the laws say. It is a candidate until the ablation shows that names do as well; then the creator revises those sentences. A diagnostic for law names that are not statements (`l`, `u`, `mean_is_mean`) goes with it.
- **Proposal 2 is reworded**: show the definition with the card's law lines when that is shorter than the card. As first written, it dropped the laws when it fired. With law names it fires once in 17 functions (`bucket`, 17 tokens against 16), so it is decided with proposal 1.
- **Proposal 3 advances**, with one addition: each arm reports tokens shown against both baselines, the definition and the definition plus its laws.
