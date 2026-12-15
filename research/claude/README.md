# Research by Claude

This folder holds research done by Claude (Anthropic's model) at the creator's request: looking for ideas that improve TRAMA against its three pillars and that are not yet written in the repository or in the conversation it grew from. It proposes; it decides nothing. A finding enters the specification only through the usual route (TRAMA-00, an ADR, rule 4), and each idea is also listed in [docs/review/IDEAS.md](../../docs/review/IDEAS.md), section 16.

Evidence is tagged as in the rest of the repository: VERIFIED (source read, link given), MEASURED (by a script in [tools](tools/), with its tokenizer named) or INFERRED. Each idea says whether it is Claude's own or comes from a source.

## Rounds

| Round | Question | Main result |
|---|---|---|
| [1](round-1.md) | Where does a new language lose tokens, and what is not yet in the repository? | The cost of an unfamiliar language is in error recovery, not length; about 14% of model-written Rust is decidable by a translator; five ideas |
| [2](round-2.md) | What do models write for TRAMA's meaning when shown no syntax? | Three samples converge, mostly on TRAMA's forms; four forms explain 36 of 46 parser stops; six proposals |

## Ideas and where they stand

| Idea | Round | Status |
|---|---|---|
| Streaming check: stop generation at the first unrecoverable syntax error and repair from the valid prefix | 1 | candidate |
| Time model for pillar 1: decode dominates; input size serves pillar 2 only | 1 | candidate |
| Schelling-point spellings: what independent models write with no reference | 1, 2 | first single-vendor pilot done |
| Outside crates from rustdoc JSON, each signature checked by a rustc shim | 1 | candidate; prototype in round 3 |
| A soft size limit per definition | 1 | candidate |
| Single variant with a payload needs no leading `\|` | 2 | candidate |
| Tolerant reader learns brace records, `mut`, `a..b`, lowercase type names | 2 | candidate |
| Optional type on a local binding | 2 | candidate |
| Measure the repair cost of the integer `/` decision | 2 | candidate |
| `opt ?? default` | 2 | candidate |

## Reproducing

From the repository root, after `npm install js-tiktoken`:

```sh
node research/claude/tools/plumbing.mjs docs/review/_records/round-4/work/J2/rs     # round 1, Rust plumbing
node research/claude/tools/defsize.mjs docs/review/_records/round-4/work/J2/trama   # round 1, definition sizes
node research/claude/tools/zero_tokens.mjs                                         # round 2, token counts
python3 research/claude/tools/zero_first_error.py                                  # round 2, parser stops
```

The round-2 samples are in [data/round-2](data/round-2/): the brief the models received, the tasks, and the 48 programs with each sample's own summary of its syntax. They are written in invented syntaxes, so they use the extension `.lang` and are not checked as TRAMA.
