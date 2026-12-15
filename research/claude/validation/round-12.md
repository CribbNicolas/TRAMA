# Round 12, judged

[Round 12](../round-12.md): is a definition's card, as review round 5 proposed it, shorter than the definition it stands for?

**In short: every output reproduces byte for byte, every citation checks out, and the measurement is new.** One result stands on its own. Review round 5's card ("the law statements verbatim and one filled example; target 60 to 80 tokens") cannot hold its own target on the flagship example: `shop.top`'s card is 158 tokens. That should be known before anyone builds the card. Finding 1 needs one correction, which changes how the proposals should be read. A card with the laws verbatim is longer than the definition, but it is never longer than what a reader who wants the laws reads without a card. Whether names are enough is the question of the ablation, the third proposal. So that proposal advances. Listing laws by name and the length fallback are refined: the first waits on the ablation, and the second as written drops the laws when it fires.

The idea is new. No text compares a card's size with its definition's. One limit in the repository bears on the first proposal: TRAMA-00 and ADR-0020 both describe the card as showing "its laws as written". So changing that is a change to the creator's description, not only to a review idea.

## What was rerun

- `tools/r12_cards.sh`: `trama.tsv` and `summary.tsv` are byte-identical, including the 382 TRAMA functions and the 13,001 functions of the standard library, whose SHA-256 matches.
- **The round 11 corrections** are carried into `round-11.md` as the review stated them: the property wording, the `shop.top` tie pair, the withdrawal clause, Hypothesis, and the `Pool` docstring.
- **The quotes.** R5-DA item 1 has the card with "the law statements verbatim and one filled example; target 60 to 80 tokens", and its week 2 ablates "plus laws and example". ADR-0020 has "its laws as written", and so does TRAMA-00. ADR-0010 decision 5 has the example rule, "under a token limit" with no value. Annex F §8.2 says that `top([], 3) == []` "teaches nothing". Annex G's budgets section says that a budget in tokens depends on the tokenizer. TRAMA-02 §9 has `trama_view` detail `laws` ("its laws, with the state of each one"), and `sig` shows only a count (`laws 4/4`). T-006 question 4 is the card. All are there.
- **Law names.** I listed every `law` name in the repository's `.trama` files outside this folder. Nearly all are statements. `l` and `mean_is_mean` are the exceptions the round names, and `u` is in the same file as `l`.

## One correction: what the card should be compared with

Finding 1 says a card with the laws verbatim "is mostly a second copy of the code". It is not. A law states a relation the body does not state. The definition alone does not tell a reader what is checked, so it is a fair baseline only for a reader who does not need the laws. For a reader who does, the alternative to the card is the definition plus its laws. Against that, the verbatim card always saves exactly the body, which for `shop.top` is 50 of 208 tokens. So the round measures the price of the laws, not a fault of the card. Whether a reader needs the laws to use the function is the question the round itself says only the ablation can answer (its last limit). The proposals should be ordered by that.

What does hold without any baseline is the conflict inside R5-DA. Its field list and its 60-to-80 target cannot both hold for `shop.top` (158 tokens), for its four-law review copies (163 to 170 tokens) or for `settings.parse` (126 tokens). One of the two has to give, and the round's data says which way each choice costs.

## Ideas

### The ablation's laws arm is run twice, with law names and with laws verbatim, each reporting tokens against what it replaced: advance

- **New?** Yes. R5-DA's week 2 has one arm, "plus laws and example".
- **Evidence.** Reproduced. With the laws verbatim, the card on the five spec examples is 12% longer than the definitions. With names, it is 48% shorter. A single arm would mix the value of the laws with their cost.
- **Worth.** It costs one more arm in an experiment that is already planned, and it decides the next two ideas. It is also the measurement that pillar 2's claim waits on.
- **To advance.** Add it to IDEAS row 252, or to wherever the two-week study is written down when it is scheduled. Each arm reports tokens shown against both baselines: the definition, and the definition plus its laws.

### The card lists laws by name, with their state; statements stay under detail `laws`: refine

- **New?** Yes. Nothing in the repository proposes it.
- **Evidence.** Reproduced: every spec example card is at 57 tokens or less, inside R5-DA's target. The law names in the repository are nearly all statements.
- **Why refine.** It contradicts "its laws as written" in TRAMA-00 and ADR-0020, and it gives up the information the laws carry. That is fine if the ablation shows that names do as well, and wrong if it does not. Until then it is a candidate for the card, not a decision.
- **To advance.** The ablation's two arms. If names do as well, the creator revises the sentence in TRAMA-00 and ADR-0020. The round's note that a name which says nothing costs a call (`l`, `u`, `mean_is_mean`) goes with it, as a possible diagnostic for law names that are not statements.

### When the card is no shorter than the definition, show the definition: refine

- **Evidence.** Reproduced. With names, it fires for 1 of 17 functions (`bucket`, a card of 17 tokens against a definition of 16) and saves 0.1 point. With the laws verbatim, it turns −23.7% into 10.3%.
- **Why refine.** When it fires, the view shows the definition, which carries no laws, so the reader loses the very field that made the card longer. Showing the definition plus the law lines would keep them. Comparing bytes rather than tokens, as the round says, keeps the rule free of a tokenizer.
- **To advance.** Reword it as "show the definition, with the card's law lines, when that is shorter than the card". Decide it with the first idea, after the ablation, since with names it almost never fires.

## Summary

| Idea | Verdict |
|---|---|
| Split the ablation's laws arm in two, each with tokens against both baselines | advance |
| The card lists laws by name, with their state | refine: waits on the ablation; conflicts with "its laws as written" in TRAMA-00 and ADR-0020 |
| Show the definition when the card is no shorter | refine: keep the law lines when it fires; decide with the first |
