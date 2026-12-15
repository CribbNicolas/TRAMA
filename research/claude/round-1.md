# Round 1: where a new language loses tokens, and five ideas

**Finding: for an unfamiliar language, most of the extra cost is recovering from errors, not code length.** TRAMA's pillars are therefore won or lost on first-attempt validity and cheap repair more than on shorter spellings.

Before calling an idea new, each source and key phrase was searched for in the repository. Prompt caching (annex G), grammar masks (annex F), cards per definition, typed holes, the census, the placebo arm and the tolerant reader are already covered and are not repeated here.

## 1. Where the cost is

Tokenmaxxing (Wu, Anderson, Guha et al., 2026, [arXiv 2607.22807](https://arxiv.org/abs/2607.22807)) measured agents on the same tasks in several languages. VERIFIED:

- Median output tokens were close between Rust and Python (Sonnet 1,324 against 1,348; GPT-5.5 834 against 643), and so were reasoning tokens (Sonnet on OCaml 234 against Python 232).
- The OCaml overhead came mostly from fixing errors: 92% of failed snapshots were compile errors; Gemma spent about 41% of its work recovering on OCaml against 13% on Python.
- Agents often wrote a Python prototype first and translated it.

INFERRED: a spelling that saves 10% of tokens and costs one extra repair turn in five loses on pillars 1 and 2. This supports rule 4's order (cannot silently mean something else, then reliability, then token cost) and argues for spending more effort on first-attempt validity and repair than on length.

### The ceiling of writing less (MEASURED)

T-007 bounds what reading less can save. This is the matching bound for writing: how many tokens of a Rust solution a translator would decide for the author. [tools/plumbing.mjs](tools/plumbing.mjs) on the 16 Rust solutions of R4-J2 (`docs/review/_records/round-4/work/J2/rs`), o200k_base, regex heuristic:

| Category | What it counts | Tokens | Share of Rust |
|---|---|---|---|
| Ownership | `&`, `&mut`, `mut`, `clone`, `to_string`, lifetimes, `Box`/`Rc` | 190 | 5.8% |
| Boilerplate | `pub`, `use` lines, `derive` | 177 | 5.4% |
| Error plumbing | `unwrap`, `?`, `Ok`/`Err`, `Result`, `map_err` | 60 | 1.8% |
| Iterator glue | `iter`, `into_iter`, `collect`, turbofish | 35 | 1.1% |
| Casts | `as usize` and the like | 5 | 0.2% |
| Total | | 467 of 3,249 | 14.4% |

For the same tasks Python is 2,075 tokens and TRAMA 2,613 (0.80× Rust, 1.26× Python), as R4-J2 recorded. Against Rust, removing everything a translator can decide is worth about 14% (9% without boilerplate); against Python there is no such margin. INFERRED: TRAMA cannot win pillar 2 against Python on length; the census should score total tokens per solved task, repairs included.

## 2. Ideas

### Idea 1: streaming check with early stop

Origin: Claude, building on two papers that do something similar for Python at run time.

The harness reads the model's tool input as it streams, feeds it to the single-pass parser, and stops generation at the first error the tolerant reader cannot absorb. It returns the diagnostic with the valid prefix kept, and the model continues from there. Names and types are checked only when a definition closes, since a later definition in the same call may define a name. It fits TRAMA because the syntax is single-pass (ADR-0002), errors are static, and definitions are small units.

Prior art, VERIFIED: EAGER (Sun et al., 2026, [arXiv 2604.00491](https://arxiv.org/abs/2604.00491)) stops streamed Python at the first run-time error; errors appeared at a median of about 35% of the code, latency on failing runs fell by up to 75%, and repairing from the partial code raised pass rates by 2.1 to 44.3 points. Babbling Suppression (Solovyeva and Castor, 2026, [arXiv 2604.06755](https://arxiv.org/abs/2604.06755)) stops generation once tests pass, saving up to 65% of energy. Anthropic's API can stream tool input without buffering (fine-grained tool streaming).

New: checking the static errors of a typed language while it streams, per definition, as a design goal of language and harness together.

Pillars: 1 and 2 on failing attempts. Cheap test: run saved first attempts through the parser and count what follows the first error (round 2 did this on zero-reference programs: 85%). Risks: that cancelling a stream stops billing is INFERRED; reasoning spent before the tool call is untouched; the tolerant reader may let errors through to the end.

### Idea 2: a time model for pillar 1

Origin: numbers from a source; the application to the pillars is Claude's. The repository measures pillar 1 on reasoning tokens, output tokens and calls; this gives their weights.

Wang et al. (2025, [arXiv 2512.01644](https://arxiv.org/abs/2512.01644)) measured 0.061 ms per token of prefill against 45 ms per token of decode on Qwen2.5-32B, about 700 times apart. VERIFIED for that setup; frontier APIs publish no such ratio. *Corrected after review: the two figures come from different experiments of that paper (the first is the slope of a fit over prefill-only runs, the second the latency per token of an end-to-end chat workload in its Table 4, not labelled decode-only), so the ratio does not hold as stated; see [the judgement of round 1](validation/round-1.md) and "Correction" below.* INFERRED consequences: pillar 1 is set by output, reasoning and turns, and input size barely moves it; input matters for pillar 2 (cost); a tool answer or diagnostic can be generous if it saves a turn or a rewrite. Risk: prefill grows faster than linearly on long contexts; TRAMA's cards are small.

### Idea 3: Schelling-point spellings

Origin: Claude. Kenneth Reitz's essay on a language designed for models (2025) is a thought experiment; no experiment measuring convergence was found.

Give models from several vendors TRAMA's meaning and no syntax, and ask each to write the same tasks. Where independent models converge, the spelling needs no reference lines; where they scatter, it needs lines or a loud form. Convergence only proposes candidates; rule 4 still decides. Round 2 ran a single-vendor pilot.

### Idea 4: the Rust ecosystem from rustdoc JSON

Origin: Claude, a concrete design for ADR-0021 (open).

1. Get the crate's rustdoc JSON (docs.rs serves it for builds since May 2025; `cargo rustdoc -- --output-format json` produces it locally), parsed with the rustdoc-types crate.
2. Generate one TRAMA declaration per public item a program asks for; `Result<T, E>` maps to `fail E`.
3. Give each crate a conservative default effect (`ext.serde_json`), narrowed only by curation.
4. The translator compiles a shim per declaration, so rustc checks the TRAMA signature against the real one.
5. The model sees only the generated cards.

Pillar 3 (real crates) with checked claims, and a dependency becomes a visible, reviewed change to signatures and effects. Risks: generics, traits and lifetimes map poorly onto value semantics; the format changes with Rust versions; default effects are coarse.

### Idea 5: a size limit per definition

Origin: Claude, on top of cards per definition (R5-DA). If the definition is the unit of writing, an edit costs that definition's size; a checker warning above a size keeps edits and streaming checks short. MEASURED with [tools/defsize.mjs](tools/defsize.mjs): R4-J2's 16 TRAMA solutions hold 33 definitions, median 52 tokens, 90th percentile 178, largest 311. Risks: a hard limit forces awkward splits; splitting costs names and signatures on the first write.

## 3. Critical review

- **The design grows while nothing is measured.** About 940 KB of design text, 21 ADRs, no code that runs. Each ADR fixes choices the census may overturn; freezing new ADRs until T-010 has run once would protect the work already done.
- **The critical path waits on the creator**: T-012 (six syntax points), T-004 (division names), T-009 (model, key, spending limit), T-008 (Exercism tasks).
- **Pillar 2 against Python** (above): score total tokens per solved task.
- **Donor spelling**: the repository takes Rust's spelling where meanings coincide (R4-DA); agents prototype in Python. Where the two differ for one meaning, a census arm with Python's spelling would settle it.
- **One model or three**: the census uses one frontier model; a gate across vendors is a separate decision and should say which applies when.

## Correction (after review)

The 700× ratio between prefill and decode, attributed to Wang et al. (arXiv 2512.01644), divides two numbers from two different experiments: 0.0612 ms is the slope of a linear fit over prefill-only runs (§4.2.3), and 45.12 ms is the latency per token of a chat workload (64 tokens in, 128 out) on one GPU in Table 4, which the paper does not label decode-only. Found by the [first judgement of this round](validation/round-1.md) and checked again at the source (HTML full text, 2026-12-15). The time model this ratio supported is already how docs/eval measures model time, so nothing else in the repository rests on it.
