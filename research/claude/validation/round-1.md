# Round 1, judged

[Round 1](../round-1.md): where a new language loses tokens, and five ideas.

**In short: the round's direction is right and its two measurements reproduce, but two of its ideas were already in the repository and one rests on a number that compares two different experiments.** The streaming check is the idea worth keeping, once it is measured on attempts made with the reference.

## What was rerun

- `plumbing.mjs` on R4-J2's Rust: 467 of 3,249 tokens (14.4%; 8.9% without boilerplate). Same as the round.
- `defsize.mjs` on R4-J2's TRAMA: 33 definitions, median 52, 90th percentile 178, largest 311. Same as the round.
- The four sources, read at arXiv (abstract and HTML full text).

## The sources

| Claim in the round | What the source says | Verdict |
|---|---|---|
| Tokenmaxxing: median output tokens close between Rust and Python (Sonnet 1,324 and 1,348; GPT-5.5 834 and 643) | Both pairs are in Table 17 as quoted. GPT-5.5's pair is 1.30×, which is not "close"; the paper's own summary is that token cost varies sharply by language. The authors are three (Wu, Anderson, Guha), not "et al." | numbers right, one reading too strong |
| 92% of failed snapshots were compile errors | §4.3, for Gemma on OCaml | right |
| Gemma spent about 41% of its work recovering on OCaml against 13% on Python | Not stated in the paper. It is the sum of four labels in Table 12 (token-weighted); the span counts of Table 4 give 59% and 14% for the same labels | the round's own sum, tagged VERIFIED; should be INFERRED, with the table named |
| EAGER: errors at a median of about 35% of the code; up to 75% less latency on failing runs; repair from the prefix +2.1 to +44.3 points | All three in the paper (§V-D, RQ2, Table III). The range covers the three data-centric benchmarks; on GitChameleon the change is −15.0 to 0, and the paper calls the measure an error resolution rate | right, but the negative result is left out |
| Babbling Suppression: up to 65% of energy saved | Up to 65% for Python, 62% for Java; 3B to 7B models | right |
| Wang et al.: 0.061 ms per token of prefill against 45 ms per token of decode, about 700 times apart | The 0.0612 ms is the slope of a linear fit over prefill-only runs; the 45.12 ms is the latency per token of an end-to-end chat workload (64 in, 128 out) on one GPU, and the paper does not label it decode-only. The two numbers come from different experiments | the ratio does not hold as stated |

## Ideas

### Streaming check with early stop: refine

- **New?** Yes. Nothing in the repository checks tool input while it streams; docs/eval uses streaming only for timestamps.
- **Evidence.** EAGER supports early interruption for run-time errors in Python, with a negative result on one benchmark the round omits. The round's own test of the share after the first error (85%, in round 2) used programs written with no syntax at all, so nearly every program fails at its first lines; it is an upper bound that says little about attempts made with the reference. Whether cancelling a stream stops billing is still unchecked.
- **Worth.** Pillars 1 and 2, on failing attempts only. It needs the harness and the single-pass parser, both stage 1 work.
- **To advance.** Two checks: the share of text after the first unabsorbed error in first attempts written *with* the reference (the census pilot's outputs, once they exist, or the T-012 samples that parse); and whether the vendors bill tokens generated after a client cancels. It is worth carrying forward if a meaningful share of failing attempts (say a third or more) continues long after the first error.

### A time model for pillar 1: drop

- **New?** No. docs/eval already measures model time as "reasoning plus output tokens as billed, and the number of calls", with input left to pillar 2.
- **Evidence.** The 700× ratio compares two experiments (above). The qualitative point, that a token generated costs far more time than a token read, is common knowledge about decoding and is already how the repository measures.
- Nothing to carry forward beyond withdrawing the ratio.

### Schelling-point spellings: refine

- **New?** Partly. ADR-0015 decision 6 already names the prelude from what models write unprompted, and phase A already has an arm "with the instructions alone". What is new is asking for a whole notation with no syntax shown, across vendors.
- **Evidence.** One single-vendor pilot (round 2), whose brief primed several forms (see [round 2](round-2.md)).
- **To advance.** Check whether phase A's "instructions alone" arm already gives this; if it does, it needs no study of its own. If it does not, the arm is the cheapest place to add it, with a brief that names meanings without the words TRAMA uses for them.

### A soft size limit per definition: drop, for now

- **New?** Yes as a rule; ADR-0012 already notes that no source reports accuracy by the size of the unit.
- **Evidence.** A distribution of sizes on 33 definitions, and no argument for any threshold. There is nothing to measure until a checker and a census exist.
- It can come back if census data show edits or failures growing with definition size.

### Score total tokens per solved task: drop

- **New?** No. TRAMA-00 ("tokens per solved task") and docs/eval ("tokens per solved attempt") had it before the research began. The 1.26× figure against Python is useful evidence for that rule, not a new one.

## The critical review

"Freeze the design until the census runs" is already TRAMA-01 §12 for the grammar ("frozen until the census has run"). The point is fair for ADRs too, and round 3 of this same research is the first place it applies: it adds design for ADR-0021, a stage-2 question, before anything is measured.
