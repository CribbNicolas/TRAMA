# Round 5 — Devil's advocate

## 1. Verdict

No language can pass the pillars as written on the tasks the plan measures first: raw tokens are mostly resent context that a notation does not touch, and the census gate would stop Python itself. The design may still earn its place through what only semantics give (fast code, fewer wrong-and-running programs, signatures that replace bodies), but the gates test the smallest term and exclude the largest. Re-base pillar 2 on price-weighted cost, demote the census to an instrument, and run a reading-ceiling study before deciding what stage 1 builds.

`Ready to implement stage 1: no`

## 2. Scores

- Soundness of the core design: **6** — semantics-first plus translation is coherent; `sig` cannot yet stand in for a body.
- Fit to the goal: **3** — as defined (raw tokens, 0.8) the target is arithmetically out of reach on small tasks.
- Quality of the evidence: **6** — honest tagging and self-correction; no repository-scale token evidence, and a gate its own numbers refute.
- Feasibility for one person: **5** — census and naive translator are small; ownership inference and a fair test are not.
- Clarity and internal consistency: **6** — the thesis says "large programs" and the stop rule tests small ones.
- Novelty that matters: **4** — the parts ship elsewhere (MoonBit's agent IDE, Swift `inout`); the new part is the untested claim.

## 3. Findings

**F1 · blocker · TRAMA-00 pillar 2; docs/eval "The decision rule"; TRAMA-03 §2.** Small-task arithmetic. Wu, Anderson and Guha (arXiv 2607.22807, Table 17), medians per Rust trajectory: GPT-5.5 5,927 input + 834 output (272 of it reasoning); Sonnet 4.6 11,214 + 1,324. Final file 303 tokens (Table 19). TRAMA text at 0.80× Rust saves about 61 tokens per file: 0.9% and 0.5% of the trajectory. The 2,603-token reference is 38% and 21% of the whole Rust trajectory for each turn that carries it: 0.8 × 6,761 = 5,409, and two turns of reference are 5,206. For Sonnet the saving required (2,508) exceeds Rust's entire output. Python against Rust on the same medians scores 0.80 and 0.88 in total tokens. *Change:* pillar 2 becomes cost per solved task under a frozen price vector (fresh input, cached input, output), raw tokens reported beside it; on small tasks the target is parity with the fast baseline (upper bound 1.10). *Rejected:* raw tokens, because prices move. *Would change my mind:* output-to-cached price ratios below about 5 (today 50 to 200 at Anthropic, 80 for GPT-5). Confidence: high.

**F2 · blocker · docs/eval "Stage 0.5"; TRAMA-00 stages; README.** The stop rule fails its positive control, and tests exactly where TRAMA-00 says the claim does not hold. On median reasoning-plus-output, Python over Rust is 0.77 (GPT-5.5) and 1.02 (Sonnet): Python would be stopped on one vendor. *Change:* the census settles syntax, prelude and the error table and stops nothing; a gate may stop TRAMA only after Python-against-Rust passes it and an arm against itself shows no difference, in the same protocol. *Rejected:* an early kill on first attempts to protect the creator's months (§6.3 offers a cheaper one). *Would change:* a pilot where Python clears the gate on three vendors at two effort settings. High.

**F3 · major · docs/eval "The first reading of pillars 1 and 2".** "Solved" is asymmetric. Rust faces `rustc`; TRAMA faces a parser and a name lookup. `orders.filter(o => o.status == Paid).take(n)` parses today (probe a-03) as a field access and a call. Twenty answers picked among those that parse, translated by an interested hand, cannot test "no lower rate of solving": at n = 20 the interval is about ±20 points. *Change:* every parsing answer is translated by written mechanical rules, by a model that is not told the hypothesis; Rust is also scored at "parses and names resolve" for a like-for-like validity; otherwise solve rate is reported as unknown. *Rejected:* waiting for the stage-1 checker. *Would change:* two independent translators agreeing on 95% of verdicts. High.

**F4 · major · docs/eval "Measured, per first attempt" and "Model time".** Reasoning is not one quantity. Anthropic's adaptive mode lets the model choose how much to think, default effort differs by model, and earlier thinking is billed again as input from Opus 4.5 and the 4.6 models on but stripped before, so "current and previous model" differ in the repair round by billing rule. OpenAI hides reasoning, bills it as output, and carries it forward by default only from GPT-5.6. Gemini bills full thoughts and returns summaries. Reasoning is 33% of GPT-5.5's Rust output and 17% of Sonnet's. *Change:* two fixed effort levels per model in the protocol file; visible output, reasoning and carried reasoning reported apart; a result counts only if its sign holds at both levels. *Rejected:* visible output alone. *Would change:* effort not moving the ratio in the pilot. High.

**F5 · major · TRAMA-00 stages 1–2; docs/eval "Task families".** Repository arithmetic. mini-SWE-agent with Sonnet 4.5 on SWE-bench Verified: 0.911M tokens and 51.0 rounds per instance, reads 76.1% of tokens (SWE-Pruner, arXiv 2601.16746, Table 1, Fig. 2). The reference resent 51 times is 132,753 tokens, 14.6%; with tool definitions and instructions (4,707), 26%. A net −20% then needs −35% (or −46%) on everything else, and a smaller repository means shorter contexts and a larger share. Published movers: pruning what reads return, −23% to −38% (same paper); cleaner code, −7.1% input and −33.8% file revisits (arXiv 2605.20049, Table 2). Output is 2.7% of tokens and 51.1% of dollars (Smékal, arXiv 2608.25399, §4.3). Stage 1 serves "no store, no graph, no hashes": both early gates exclude the only lever on input. *Change:* a reading test precedes stage 1 (§4.1, §6.3). *Rejected:* waiting for stage 2. *Would change:* a measured ceiling under 10%. Medium.

**F6 · major · TRAMA-02 §9; TRAMA-03 §3.2; TRAMA-00 "a signature says what a body does".** It does not. Insert `|> sort(.0)` before `sort_desc(.1)` in `shop.top`: tie order changes, the `sig` line is identical, and all four laws of `spec/examples/shop.trama` still pass (both versions parse: `scratch-DA/ex/a_same_sig.trama`). The sample task in docs/eval turns on that tie rule. `laws 4/4` says something is checked, not what. *Change:* §4.1. High.

**F7 · major · TRAMA-00 "Priorities"; docs/eval "The pillars are met"; ADR-0019 decision 4 against ADR-0007 decision 6.** No exchange rate. The rule is a conjunction of four thresholds, and decision 1 of TRAMA-00 is open. Example: an answer `copies out (read again at 7:3)` then `all laws pass, 1 note`. Pillar 3 says spend a turn; pillars 1 and 2, and the documented polishing loop, say stop. Likewise 2,500 tokens kept loaded to save a turn, and canonical text 5% to 14% longer to read. *Change:* one currency (F1) with pillar 3 as constraints; TRAMA must not be dominated on cost, speed and wrong-and-running by any arm; a copy is reported only when it changes the order of growth, as ADR-0014 does for cost. *Rejected:* a weighted score. *Would change:* the creator fixing weights. Medium.

**F8 · minor · TRAMA-03 §1.1 against §2; docs/eval "One scaffold".** The stage-1 tool description carries the reference (9,117 bytes), descriptions are cut at 4,096 characters, and the evaluation has no TRAMA tool at all. *Change:* state where the reference lives in stage 1 and count it there. High.

**F9 · minor · TRAMA-00 pillar 1.** Excluding toolchain time hides what a person waits for: the spike compiles each example in 1.4 to 2.1 s, and a whole small Rust trajectory takes 19 to 30 s (Table 17). *Change:* wall-clock per solved task, toolchain included, as a bounded secondary measure. *Rejected:* counting it inside pillar 1. Medium.

## 4. Improvements the project has not considered

1. **A language for the cost of reading: the contract card, two hashes, a conditional read.** A card is the signature, effects and failure types, in-place parameters, cost class when above linear, the doc line, the law statements verbatim and one filled example; target 60 to 80 tokens. Each definition gets an interface hash apart from its body hash, so a reader is invalidated only when the card changes. `trama_view` takes `have: @hash` and answers `unchanged`. The namespace outline is generated text in Git, byte-stable and cacheable. A failing law or diagnostic returns the cards on its dependency path, ranked. Nearest: OCaml `.mli`, MoonBit `moon ide outline`/`analyze`, Agentless skeletons, early cutoff (annex G §7.1), HTTP `If-None-Match`. Evidence of need: about half of file actions in costly runs repeat on the same file (arXiv 2604.22750, Fig. 7).
2. **A placebo language.** Rust's semantics under an unfamiliar spelling with a same-size reference. Its cost over Rust is the price of novelty; TRAMA's design is credited only with what it earns beyond that. Nearest: the counterfactual Python of Wu et al., "Reasoning or Reciting?" (2023).
3. **Positive control and noise floor as rules of every gate** (F2). Nearest: assay sensitivity in non-inferiority trials.
4. **Ask, don't read.** Definitions are pure and deterministic, so `trama_view` with an argument tuple returns the exact value for less than a body. Nearest: doctests; the probes of ADR-0013.

## 5. What to cut or postpone

- The census as a stop rule, and the 0.8 threshold on raw tokens.
- Lexeme and answer-format tuning (ADR-0015 lexemes, TRAMA-03 §7.6): under 1% of a trajectory.
- Previous-generation models in the census: they double its cost for a question nothing waits on.
- ADR-0019 decision 4 until F7 has a rule.
- Roc in the census; keep Swift and MoonBit, which answer "does it already exist".

## 6. Choices you questioned

1. **Leading with tokens: habit** (tokens are what gets counted). Starting today I lead with pillar 3, because semantics and translation are the levers no harness can copy: Rust-class speed and fewer wrong-and-running programs, at a cost no higher than the fast language's. Honest and reachable: parity on small tasks; 15% lower price-weighted cost per solved change in repositories above 20,000 lines (between cleanliness, 7%, and pruning, 23%); geometric-mean speed within 1.5× of model-written Rust, since group pipelines sit at 1.8× to 3.6× today. *Rejected:* leading with input tokens, because a tool captures them for any language. *Would change:* experiment 3 showing that fields only a language guarantees carry the saving.
2. **The census as gate: convenience** (the parser exists). See F2.
3. **One shell scaffold for every arm: fit for fairness, but it removes the lever.** Starting today: language × tools, and first this two-week experiment, with nothing built. Week 1: on public SWE-bench Verified trajectories, replace every body that was read and neither edited nor in ContextBench's gold context by a card, and every re-read by `unchanged`; recompute price-weighted cost with resend. That is the ceiling for any reading design. Week 2: 30 repository tasks, two vendors, five runs, in Rust: standard tools against card-first tools, ablating card fields (types; plus effects and failures by oracle; plus laws and example). Below 10%, pillar 2 is dropped as a claim. *Rejected:* building stage 1 first.

## 7. Not checked

- Table values of the papers were read through an automated reader; the medians of F1 come from separate distributions.
- ContextBench's metric definitions; whether mini-SWE-agent trajectories are public in the form week 1 needs.
- Smékal is one model and five tasks; arXiv 2605.20049 is a vendor study of one agent; Cognition's "over 60% of a first turn" is informal.
- Wu et al. (2023) and assay sensitivity are cited from memory.
- Annexes B, C, E, F and H beyond §4.3; TRAMA-01 and TRAMA-04; any count with a current tokenizer.
- Whether the copy example of F7 would in fact copy under ADR-0019's rules.
