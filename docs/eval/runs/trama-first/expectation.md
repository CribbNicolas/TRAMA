# Expectation: the first time a model writes TRAMA

Written and committed before any call of this run ([T-010](../../../tasks/T-010-the-trama-arm.md), "The first run"). The run: the fixed set (11 tasks) in Python, Rust and TRAMA, two samples, 66 cells; the model, the effort and the way of calling of `protocol.json`. Python and Rust are run again because the version of Claude Code changed since run `first`.

**An answer in TRAMA is judged by the parser alone.** Nothing here says whether a program is right.

## What is expected

- **First attempts that parse: about 70%**, 15 of 22, and nearly all by the second attempt. The model has the reference (2,325 tokens, o200k_base) and has never seen the language. On a language first released in 2024, the best agent with documentation passed 67% of small tasks (annex H §4.3), a harder test than parsing.
- **Fewer that also use no name that nothing defines: about 45%**, 10 of 22.
- **Tokens generated on the first attempt**: 1.6 times Python and 1.35 times Rust. In text alone TRAMA is about 1.32 and 0.84 times (docs/eval, "What the evidence predicts"); the rest is thinking about an unfamiliar language.
- **Rust over Python**: near the 1.15 of run `first`.
- **Names reached for most**: `fold`, `keys` and `zip`, none of them in the prelude.
- **Where it breaks**: `return`, `break` or `continue` as the body of a `match` arm; several patterns in one arm; a quoted string inside an interpolation.
- About 75,000 output tokens in 75 to 85 calls, against a ceiling of 150,000.

## What this can and cannot show

- It can show that the language cannot be written from a short reference, or that it can.
- On these tasks Python and Rust need no correction, so TRAMA can tie or lose on attempts and cannot win. A ratio above 1 here is what the project expects and is not evidence about its claim, which is about changes inside a repository.
- It decides nothing about continuing. What it gives is a list: the constructs where answers broke, and the names the prelude lacks.

## What would make the instrument doubted

- Under 5 of 22 first attempts parsing: the reference is looked at before the language.
- Any Python or Rust cell unsolved, when all 44 were solved in run `first`.
- A ratio of Rust to Python outside 0.96 to 1.38, the interval of run `first`.
- A floor that moves between the start and the end.
