# Third-party notices

TRAMA is licensed under the Apache License, Version 2.0 ([LICENSE](LICENSE)). The material below belongs to others.

## Included in this repository

**Samples from NERD** — `docs/research/data/tokens/third_party/nerd/`

- `math4.nerd`, `calc.nerd`, `fizzbuzz.nerd`, `factorial.nerd`, `tool-call.nerd`, `math4.published.ts`, `calc.published.ts`.
- Copied unmodified from https://github.com/Nerd-Lang/nerd-lang-core at commit `edeafd53c4282a322bfe882bab05e7890e4766fd`, to measure their token counts.
- Copyright 2024-2026 The NERD Authors. Licensed under the Apache License, Version 2.0. NERD's `LICENSE` and `NOTICE` are in the same folder, and its [README](docs/research/data/tokens/third_party/nerd/README.md) says where each file comes from.

**Tables derived from SWE-rebench trajectories** — `docs/research/data/reading/draw.tsv`, `read.tsv` and `ceiling.tsv`

- Adapted from `nebius/SWE-rebench-leaderboard-trajectories` by Nebius, subset `python_spring2026`, revision `ed7fa382d5a6bbdd1524a0fde184f76fc88982e8` (https://huggingface.co/datasets/nebius/SWE-rebench-leaderboard-trajectories), and from `nebius/SWE-rebench-leaderboard` by Nebius, revision `34d5a58864acf91613740a09ec5d205228dcfa39` (https://huggingface.co/datasets/nebius/SWE-rebench-leaderboard), both licensed under CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/).
- Changed: no trajectory, task or code of the tasks' repositories is copied. The tables name trajectories and tasks by their identifiers and give counts of tokens and steps computed from them by `tools/studies/reading/`. The folder's [README](docs/research/data/reading/README.md) says how.

**Exercises from Exercism** — `docs/eval/tasks/fixed/` and `docs/eval/tasks/held-back/`

- Twenty task files adapted from https://github.com/exercism/problem-specifications at commit `81954f93026566a011560c8ae3a9a58f18c6b0fd`: each one's statement (its `instructions.md` or `description.md`) and the cases of its `canonical-data.json`.
- Copyright (c) 2014, 2019, 2021 Exercism. Licensed under the MIT licence, whose text is in [LICENSE-exercism](docs/eval/tasks/LICENSE-exercism).
- Changed:
  - whole sentences and blocks that address a learner or name a language were removed from the statements, and each task file keeps what was removed;
  - cases were put in neutral types, with parameters and record fields renamed to snake_case;
  - two cases whose numbers do not fit 64 bits were left out, and their task file says so.
  The [selection](docs/eval/tasks/SELECTION.md) and `tools/eval/build_tasks.py` say how.
- The reference solutions in `docs/eval/tasks/solutions/` are the project's own.

Nothing else in this repository is copied from another project. The research annexes describe other people's work in our own words, with at most one short quotation per source, and name every source.

## Used by the tools, not included

`tools/count_tokens.mjs` and `tools/measure_tokens.mjs` load `js-tiktoken` and, optionally, `@anthropic-ai/tokenizer`. Both are installed on demand with `npm ci` in `tools/`, at the versions pinned in `tools/package-lock.json`, and are not distributed with this repository; each carries its own licence.

`tools/check_repo.py` uses the Python package `jsonschema`, installed with `pip install -r tools/requirements.txt` at the version pinned there.

The scripts of the reading study in `tools/studies/reading/` (task T-007) load `hyparquet` and `hyparquet-compressors` (which bring `fzstd` and `hysnappy`) and `js-tiktoken`, all under the MIT licence. They are installed with `npm ci` in that folder, at the versions pinned in its `package-lock.json`, apart from the tools of the checks. The trajectories and tasks they fetch (`nebius/SWE-rebench-leaderboard-trajectories` and `nebius/SWE-rebench-leaderboard`, CC BY 4.0), and the tasks' repositories fetched from GitHub, each under its own licence, are downloaded into a directory outside the repository and are not distributed with it. `needed.py` uses only Python's standard library.
