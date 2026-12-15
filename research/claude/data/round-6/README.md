# Round 6 data

What [round 6](../../round-6.md) measured, as printed by its scripts. No source code of the repositories is kept here: only counts.

## Sources

Five Python projects on GitHub, read with `git` at these commits (the 400 most recent commits before each that touch a `.py` file):

| Project | Commit | Date | Licence |
|---|---|---|---|
| psf/requests | `76dfda3dbbe33933fa68700320ad889a3b97aa6a` | 2026-12-03 | Apache-2.0 |
| pallets/flask | `49943b5a94413a530761350f04e896f76e8d620e` | 2026-10-30 | BSD-3-Clause |
| pallets/click | `656c391b60c93f2cb052967f7e9c66a8d678900d` | 2026-12-09 | BSD-3-Clause |
| python-attrs/attrs | `baf2e06e5c1113d0dc4a3d1f0a25ec7ac4bbe077` | 2026-12-15 | MIT |
| encode/httpx | `e347fb5e93b91f7cf63a575f595f33db8d90fe20` | 2026-11-26 | BSD-3-Clause |

## Files

| File | What it is |
|---|---|
| `summary.txt` | `r6_summary.py 10` over the five: per project and pooled, commits that change more than 10 functions left out |
| `skipped.txt` | what `r6_edits.py` counted and set aside per project: hunks outside any function, functions new in the commit |

Tokens are `o200k_base`, counted with `js-tiktoken` 1.0.21.

## Reproducing

```sh
git clone --filter=blob:none https://github.com/psf/requests DIR/requests     # and the other four
python3 research/claude/tools/r6_edits.py DIR/requests 400 76dfda3dbbe33933fa68700320ad889a3b97aa6a > requests.jsonl
python3 research/claude/tools/r6_nodoc.py < requests.jsonl > requests.nd.jsonl
node research/claude/tools/r6_tok.mjs < requests.nd.jsonl > requests.tsv
python3 research/claude/tools/r6_summary.py 10 requests=requests.nd.jsonl:requests.tsv flask=...   # one NAME=JSONL:TSV per project
```

`r6_edits.py` reads every blob it needs through `git show`, so with a partial clone it fetches them one by one; a full clone is faster.
