# Third-party notices

TRAMA is licensed under the Apache License, Version 2.0 ([LICENSE](LICENSE)). The material below belongs to others.

## Included in this repository

**Samples from NERD** — `docs/research/data/tokens/third_party/nerd/`

- `math4.nerd`, `calc.nerd`, `fizzbuzz.nerd`, `factorial.nerd`, `tool-call.nerd`, `math4.published.ts`, `calc.published.ts`.
- Copied unmodified from https://github.com/Nerd-Lang/nerd-lang-core at commit `edeafd53c4282a322bfe882bab05e7890e4766fd`, to measure their token counts.
- Copyright 2024-2026 The NERD Authors. Licensed under the Apache License, Version 2.0. NERD's `LICENSE` and `NOTICE` are in the same folder, and its [README](docs/research/data/tokens/third_party/nerd/README.md) says where each file comes from.

Nothing else in this repository is copied from another project. The research annexes describe other people's work in our own words, with at most one short quotation per source, and name every source.

## Used by the tools, not included

`tools/count_tokens.mjs` and `tools/measure_tokens.mjs` load `js-tiktoken` and, optionally, `@anthropic-ai/tokenizer`. Both are installed on demand with `npm install --no-save` and are not part of this repository; each carries its own licence.

`tools/check_repo.py` uses the Python package `jsonschema`, installed with `pip`.

## Referenced

[KEDO](https://github.com/Kaux-Studios/KEDO) is cited throughout and is not included. Its repository states its own terms.
