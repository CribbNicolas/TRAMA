# The census

Material for measuring first attempts. The project's first measurements are coarse ([the plan](../README.md), "How measuring starts"): a dozen tasks, one model, Python and Rust as yardsticks. The strict census in two phases described in the plan belongs to the later, extensive phase. The kit below serves both: its prompts and vectors are a ready source of tasks for the coarse tests.

## What exists

`kit/` is a **pilot kit written during review**. Nothing in it has been accepted or checked by anyone but its author; it is a starting point and a record of what the work involves.

| File | What it is |
|---|---|
| `kit/PROTOCOL-stage-0.5.md` | The protocol in two phases as its reviewer proposed it. The plan's own section is the current text; where they differ, the plan wins |
| `kit/prompts.py`, `kit/prompts.json` | 24 prompts with a signature in words and 167 hidden vectors, written before their author had read the grammar |
| `kit/meaning/` | Twelve "what does this return" items; three have no answer the specification determines. Their programs were given return types and `let` by T-012, because the checks parse them; nothing else in the kit was brought to the decided syntax |
| `kit/translation-scheme.md` | The written rules used to turn a TRAMA answer into Rust by hand, in the pilot |
| `kit/analysis.py` | The paired analysis and a simulation of the rule |
| `kit/run_python.py`, `kit/gen_rust_harness.py`, `kit/count_tokens.mjs` | Runners and counters of the pilot |
| `kit/census_names.py` | A prototype of the pass over names. It carries its own parser, about 500 lines, because `tools/check_examples.py` recognises text and builds no tree. It has no tests |

The pilot itself (twelve tasks answered in three languages, with counts) is in `docs/review/_records/round-5/work/J1/pilot`.

## What does not exist yet

1. A protocol for the census (`docs/eval/protocol.json` is that of the coarse tests): models and versions, effort settings, toolchains and flags, caps, the price list, the threshold. It needs the creator.
2. ~~A parser that builds a tree~~ and a pass over names: both exist in `crates/core`.
3. The evaluator, and the prelude as a table of cases (`spec/cases` holds a first proposal).
4. The remaining prompts, written by someone who has not read the grammar, with vectors validated in every arm.
5. Signatures generated per language from one schema.
6. A runner for three vendors that stores the `usage` of every call.
7. A reference text for a session without tools: the served texts speak of `trama_put`, which the census does not have.
