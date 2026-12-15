# Round 11, judged

[Round 11](../round-11.md): does ADR-0012's behaviour comparison catch the tie changes that the laws of `shop.top` miss, and what does generation have to do so that it can?

**In short: the output reproduces byte for byte, the proptest quote checks out in both versions, and the main result holds.** Under uniform generation, the comparison does not see one tie change. Under size-scaled generation, it sees every change within the budget. The round leaves out one generator, the design TRAMA-02 §6 actually follows (Hypothesis, choices decoded into values), and I ran it here. It lands in between: it sees every `uniq` change, but misses 11% to 31% of the `shop.top` tie changes within 200 inputs. That gives the first proposal its strongest reason: §6's own model, left free, does not fix the blindness. All three proposals advance, and the third replaces round 10's second.

The idea is new, with one precursor. ADR-0006 already lists, among its consequences, that generators need "a size distribution that is not trivial". That sentence says why, but not what for. No text in the repository links generation to equal values, and none says that the behaviour comparison inherits the generator's blind spots. ADR-0012 says it only in general ("generated inputs can miss the region that matters").

## What was rerun

- `tools/r11_collide.sh`: `data/round-11/out/collide.tsv` is byte-identical. So is round 10's `r10_names.sh` after this round's correction, whose new key tie-break row matches the 864 that the review measured.
- **The round 10 corrections** are carried into `round-10.md` as the review stated them: the `k_nearest` attribution, the fourth row, both tie cases written with the names against alphabetical order, hash order, and `sum` struck out.
- **The quotes.** ADR-0012 decision 5 ("both versions run on generated inputs, with a seed derived from the two hashes and a fixed budget", `behaviour same on 200 inputs`) and decision 2 (`from == to`, and "applies nothing" on a counterexample) are as quoted. TRAMA-02 §6 says inputs are "decoded from a sequence of choices" and that "two implementations need not agree". It also names "a size schedule" among the things it chose not to fix. proptest's `i64::ANY` says "Generates integers with completely arbitrary values, uniformly distributed over the whole range" in 1.5.0, and also in 1.12.0, the version the repository's references cite. I checked both crates. I could not reach Hackage from here, so the QuickCheck quote rests on the round alone. Census item M5 is in `docs/eval/census/kit/meaning/items.md`, marked UNDETERMINED.

## What the round left out: Hypothesis

§6 follows Hypothesis's design, and the round says it did not run it. I ran it with Hypothesis 6.174.1, on the round's own pairs of functions. `Int` was drawn as `integers(-2**63, 2**63 - 1)`, which is the full type, as a derived generator would draw it. Each seed got 200 examples with only the generate phase, and there were 100 seeds:

| Pair | Hypothesis: seen of 100 (median, largest first index) | Round's *wide* | Round's *sized* |
|---|---|---|---|
| `uniq`: first vs adjacent | 100 (23, 39) | 0 | 200 of 200 (8, 17) |
| `shop.top`: stable vs reverse | **89** (74, 199) | 0 | 200 of 200 (16, 40) |
| `shop.top`: stable vs key tie-break | **71** (91, 197) | 0 | 200 of 200 (22, 51) |
| `shop.top`: stable vs hash-order ties | **69** (83, 195) | 0 | 200 of 200 (22, 66) |

Hypothesis leans towards small values and repeats, so it is far from *wide*. But a tie in `shop.top` needs two customers whose sums are equal, and within 200 examples Hypothesis misses about one change in four. So round 11's finding 2, that the choice is between a uniform library (proptest) and a sized one (QuickCheck), is incomplete. The design §6 names is a third behaviour, and it misses too. This is a further reason for the first proposal, and it shapes how that proposal should be worded (below).

## Ideas

### TRAMA-02 §6: equal values must be common in generated inputs: advance

- **New?** Yes, as a rule. ADR-0006 asks for a non-trivial size distribution, but does not say what it must achieve.
- **Evidence.** Reproduced: 0 of 800 changes seen under *wide*, and 800 of 800 under *sized*, within 68 inputs. Adding limit values at 1 in 8 changes nothing. Hypothesis, run here, sees 69% to 89% of the `shop.top` changes.
- **Worth.** The behaviour comparison is what ADR-0012 offers in place of laws, and the laws of the flagship example cannot see ties. A comparison that cannot see equal values fails exactly where round 10 showed the laws fail. It costs one sentence, and it is compatible with §6's open proposal on limits.
- **To advance.** Word it as the property, not the mechanism. Write "two generated values of the same type are equal often enough that a change visible only on equal values is found within the budget". Do not write "values start small and grow". §6 deliberately leaves the size schedule free, and Hypothesis shows that a biased generator that is not size-scaled can still fall short. The second proposal is what checks the sentence. The creator decides.

### A self-test of the generator in the conformance corpus: advance

- **New?** Yes. ADR-0006 decision 5 reports "generator health" as the discard rate only.
- **Evidence.** The two `uniq` versions fail it at once under *wide* and pass it under every other generator, including Hypothesis. For it to reject the Hypothesis column as well, a `shop.top`-like pair with sums at the cut is needed too.
- **Worth.** It turns the first proposal from a wish into a test, and it is cheap. It also fits ADR-0016, which already makes the corpus the place where implementations are held to account.
- **To advance.** Two entries, a `uniq` pair and a `shop.top` tie pair, each of which must give `behaviour differs` within the budget. Implementations still need not agree on which input is found. Put it under ADR-0016 when the corpus is written.

### §7.1 class C: "checked by the behaviour comparison" in place of "checked by the laws": advance (replaces round 10's second proposal)

- **New?** It names mechanisms that already exist. A change proposed by `trama_bench` is a change of a pure definition, which ADR-0012 decision 5 already compares. A rewrite rule is already tested as `from == to` by decision 2. What is new is that §7.1 says "laws", the one check that cannot see this.
- **Evidence.** It holds under the first proposal. Without it, the measurements here say the comparison is no better than the laws (*wide*) or misses about a quarter (Hypothesis).
- **One gap.** Decision 5 "never blocks saving", while §7.1 means a check that rejects. For a rewrite rule, decision 2 already "applies nothing" on a counterexample. For a change proposed by `trama_bench`, the sentence should say that a `behaviour differs` result means the proposal is withdrawn, not saved with a note.
- **To advance.** The creator rewords §7.1 with that clause. The tie case, with the names against alphabetical order, becomes a corpus input, as the round says. It depends on the first proposal.

## Two small notes

- **`collide.py` labels `Pool` "the proposal of this round".** The round does not propose it (finding 3 says so). Only the docstring is wrong.
- **Overflow under *wide*.** With 64-bit totals, a customer with two paid orders often overflows `sum`, and both versions panic alike. That is "behaviour same" for a different reason. Customers rarely repeat under *wide*, so the counts do not move, but a real executor would report these as stops (§6's open item).

## Summary

| Idea | Verdict |
|---|---|
| §6: equal generated values are common (worded as a property, checked by the next idea) | advance |
| A generator self-test in the conformance corpus (a `uniq` pair and a `shop.top` tie pair) | advance |
| §7.1 class C checked by the behaviour comparison; "differs" withdraws a `trama_bench` proposal | advance (replaces round 10's second proposal) |
