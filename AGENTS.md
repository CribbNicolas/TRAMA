# Instructions for agents

TRAMA is a language and toolchain at the specification stage. Before changing anything, read [spec/TRAMA-00-Principles-and-Scope.md](spec/TRAMA-00-Principles-and-Scope.md) and the [ADRs](spec/adr/).

## Rules

- **Nothing is accepted yet.** Every ADR is `proposed` or `open` until the creator decides. Do not present a proposed decision as settled, and do not start implementing against an open one ([ADR-0008](spec/adr/0008-implementation-and-back-end.md)).
- **TRAMA is a language.** A host for scripts that call external tools (catalogue, policy, approvals) is a separate project; the records that started to design one are parked and are not to be extended here.
- **Safety is a floor.** The invariants of [spec/TRAMA-04-Threat-model.md](spec/TRAMA-04-Threat-model.md) are not traded for cost.
- **ADR-0009 to ADR-0018 are not in the v0.1 texts**, beyond what TRAMA-00 to TRAMA-04 already say. Each lists the changes it would make to `spec/`. Do not write them into TRAMA-01 to TRAMA-03, the tool definitions or the skill until the creator accepts the ADR.
- **The three pillars** (TRAMA-00): less model time to a solution (thinking and writing; translation and compilation do not count), significantly fewer tokens in and out, and resulting code of a high standard. A proposal that serves none of them does not belong here.
- **Priorities**: time and tokens per solved task > performance and quality of the result > determinism > small core. A change that trades a higher one for a lower one needs an ADR. Safety is outside the ranking, as the rule above says.
- **The specification comes first.** A change to the grammar, the semantics or the MCP surface starts in `spec/`; if it changes a decision, it starts in an ADR.
- **Every example parses.** Blocks tagged `trama` and the files in `spec/examples` go through `tools/check_examples.py`; blocks tagged `trama-invalid` must fail. Tool output goes in `text` blocks.
- **`spec/examples` is canonical text**: what the formatter would save, with return types, effect rows and `try` marks written out. Blocks in documents may use the short form.
- **The grammar of TRAMA's own notation is frozen until the census has run** (TRAMA-00, stage 0.5). Its known gaps are listed in TRAMA-01 §12; do not fix them one by one.
- **A change to the grammar changes three things together**: [TRAMA-01](spec/TRAMA-01-Grammar.md), `tools/check_examples.py` and the examples.
- **The model-facing texts have budgets.** `spec/mcp/server-instructions.txt` stays under 4,096 characters and `spec/mcp/tools.json` keeps four tools with closed input schemas; `tools/check_repo.py` enforces both.
- **Skills are mirrored.** Edit `.agents/skills/` and copy to `.claude/skills/`; the check fails if they differ.
- **Research is evidence, not opinion.** Annexes mark every claim **VERIFIED** (primary source fetched, URL given), **MEASURED** (produced by a script in `tools/`) or **INFERRED**. A number read from a paper is checked at its source before it enters an ADR.
- **Other people's work is credited.** A new source goes into the annex that uses it with authors, year, title, venue and URL as the source states them, and into [ACKNOWLEDGEMENTS.md](ACKNOWLEDGEMENTS.md) when a decision rests on it. Paraphrase; at most one short quotation per source. A claim that something is new says what was read and names the nearest prior work.
- **Measured numbers carry their method.** A token count names the tokenizer and the date; the counts in this repository are estimates made with `tools/count_tokens.mjs` and `tools/measure_tokens.mjs`, and they are updated when the texts they measure change. A new keyword or prelude name is measured before it is proposed (ADR-0015).
- **Everything is in English**: documents, code, identifiers, diagnostics and file names.
- **Diagnostics** have a stable code (`T` and four digits, never reused), an exact position, a message that names what was found and what was expected, and a fix when one exists.
- **History lives in Git.** Do not add dated logs to documents.
- **No idea from review is lost.** Every proposal a review round makes is listed in [docs/review/IDEAS.md](docs/review/IDEAS.md) with where it came from and what became of it. Add to it; change a status; never delete a line. The reports themselves, the briefs and the reviewers' working files are in `docs/review/_records`, unedited.
- **Verify before you claim.** Run the checks below, and say what you ran.

## Workflow

Issue → research when something is unclear (how others solved it, and whether something better is possible) → an ADR when a decision changes → specification and examples in the same change → later, implementation with golden tests.

## Commands

```sh
python3 tools/check_examples.py
python3 tools/check_repo.py          # needs: pip install jsonschema
python3 tools/check_sections.py      # every "§n" reference names a section that exists
python3 tools/run_probes.py          # forms from other languages against the parser
```
