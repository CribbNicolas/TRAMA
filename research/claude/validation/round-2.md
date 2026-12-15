# Round 2, judged

[Round 2](../round-2.md): what models write for TRAMA's meaning with no syntax.

**In short: the counts reproduce, but the brief named several of the forms the samples then "agreed" on, so the agreement rows say little; the disagreement rows are the useful part.** Two proposals are good evidence for items TRAMA-01 §12 already lists, and the others are already in ADR-0015 or the census plan.

## What was rerun

- `zero_tokens.mjs`: A 2,425, B 2,265, C 2,526, TRAMA 2,613, Python 2,075, Rust 3,249. Same as the round.
- `zero_first_error.py`: 2 of 48 parse; 85% of the characters follow the first error. Same as the round.
- Every first error read by hand. The round counts `let` as the cause of 7 stops; three more (`t15` in all three samples, "the left side of `=` must be a name") are `let (tx, ty) = target`, so `let` causes 10 and "other" is 7, not 10. Only the first error of each program is counted, so the table says which form fails first, not how many forms would fail.

## The method

The brief ([semantics.md](../data/round-2/semantics.md)) is described as "meaning only, no syntax", but it uses words that are TRAMA's spellings: optional values are "Some(x) or None", failures are handled "in an explicit catch expression", programs contain "laws", mutation is on variables "declared as variables", and it says return types are written. So the rows for `catch`, `law`, `var`, `Some`/`None` and the written return type measure whether the model kept the brief's words, not what it would invent. The rows that differ from TRAMA (records, local types, ranges, maps, `??`) are where the model chose freely, and they are the informative part.

One detail strengthens the round: the brief says local types are inferred, and the samples still wrote a type on 18 local bindings, mostly on empty collections.

All three samples are the model that runs the research. That is the limit the round states; [round 5](../round-5.md) later shows the samples often write identical text.

## Ideas

### No leading `|` for a single variant with a payload: advance, to the spelling round

- **New?** Yes: nothing before the research proposed it.
- **Evidence.** The grammar itself confirms there is no ambiguity: TRAMA-01 §11 says that after a type name, `(` means a sum, and `tools/check_examples.py` already reads `type E = V(T)` as a sum and then refuses it with the message "needs a leading `|`". The rule is a style rule, not a parsing need. 8 of 48 first errors.
- **Worth.** Small, sure, cannot silently mean something else.
- **To advance.** TRAMA-01 §12 freezes the grammar until the census and forbids fixing gaps one at a time, so it goes into the list of spellings the census decides (T-012 or the rule 4 round), not into the grammar alone.

### The tolerant reader learns the convergent forms: drop

- **New?** No. ADR-0015 is that mechanism, and the habit probes in `docs/research/data/census` already include brace records (`a-13`), ranges (`b-03`), Rust closures (`a-15`) and `??` (`b-29`). The round does not cite them.
- **What it adds.** A first count of how often one model writes these forms with no reference, which the probes explicitly do not give. Useful as data for the census; no separate idea.

### An optional type on a local binding: advance, as evidence for TRAMA-01 §12 item 13

- **New?** No. Item 13 already lists "the type of a binding (`name: T = expr`)", and TRAMA-02 says the fix for T3011 (an empty collection whose type is needed too early) is the annotation that item 13 has yet to spell.
- **Evidence.** Good: 10 of 46 first stops, and written against a brief that said local types are inferred.
- **To advance.** Attach the count and the spelling the samples used (`var x: [T] = []`) to item 13.

### Measure the repair cost of integer `/`: drop

- **New?** No. ADR-0015 decision 1 already records every diagnostic by code, and phase A has one round of repair, so the repair rate of that diagnostic falls out of the census without a new rule.

### `opt ?? default`: refine

- **New?** Not as a need. TRAMA-01 §12 item 22 already covers taking a value out of an `Option` with a fallback, spelled `expr else fallback`, and the probe `b-29` already shows models write `??`. What is new is `??` as the candidate spelling, with a count: 12 lines in 48 programs, including `?? fail E`.
- **To advance.** Put `??` beside `else` in item 22 for the rule 4 comparison. It passes rule 4's first test: in C#, Swift, JavaScript and PHP it means the same fallback, so it does not silently mean something else.

(Proposal 6, repeat across vendors, needs no verdict: phase B already runs three vendors.)
