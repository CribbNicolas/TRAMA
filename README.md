# TRAMA

A typed language for programs that AI agents write and people review. It lives in a repository as the source of truth and has no engine of its own: a command turns it into compiled, working code in an existing language that the developer chooses. Rust is the first.

It is judged against three pillars: a model reaches a solution in less of its own time writing TRAMA than writing an existing language (thinking and writing; translating and compiling do not count), with significantly fewer tokens in and out, and the code that results is fast and of a high standard. What leads is the cost of the correction loop: the least input that is precise and readable, failures that are fast and cheap, answers built for a model. Nothing measured so far shows that the pillars are met; the first things built are the ones that can show it.

**Status: stage 0, specification.** Nothing executes TRAMA; the pieces implemented are the lexer, the parser and the pass over names (`crates/`). The creator has decided what the language is, how the pillars are read, the first target and how work proceeds ([TRAMA-00, "Decisions"](spec/TRAMA-00-Principles-and-Scope.md)); each record says whether it is *accepted*, a *working assumption*, *proposed*, *open* or *parked*. What exists today is a grammar that parses its own examples, the semantics, the research behind them and five rounds of blind review. The syntax shown below is the starting point with the creator's first decisions in it (`let`, a required return type, no `try` marks): the spelling of each construct is still to be chosen by measurement among those of existing languages.

## The idea in one example

An agent writes a definition and its law:

```trama
fn shop.top(orders: [Order], n: Nat) -> [(CustomerId, Money)] =
  orders
  |> filter(.status == Paid)
  |> group_by(.customer)
  |> map((c, os) => (c, sum_by(os, .total)))
  |> sort_desc(.1)
  |> take(n)

law shop.top_is_bounded(orders: [Order], n: Nat) = len(top(orders, n)) <= n
```

It sends it through one tool call and gets a few lines back (the hashes are shortened here):

```text
saved shop.top : ([Order], Nat) -> [(CustomerId, Money)]  pure  @a3f9
saved law shop.top_is_bounded  @91be
laws 1 ran, 0 cached
all laws pass
```

The text saved in Git is what the agent wrote, with the effect row added when the function has effects; this one has none. TRAMA is translated to an existing fast language, and the copies, the layout and the plumbing of failures are decided there, not by the author. From stage 4, tuning it further is a separate definition that cannot change what the function returns:

```trama
plan shop.top {
  orders: columns
  filter, sum_by: simd
  group_by: presized
  self: par
}
```

## Principles, in order

1. **Cost per solved task**: tokens in and out, turns and time, measured on whole trajectories.
2. **Performance of the resulting program**, measured against the unplanned version.
3. **Determinism and verifiability.**
4. **A small core**: one way to do each thing and a reference that fits in a context window.

Safety is not in the ranking. It is a floor: inferred effects, tools resolved only through a catalogue that fails closed, approvals the model cannot give itself or word ([threat model](spec/TRAMA-04-Threat-model.md)).

**The thesis can fail, and the plan says how.** Measuring starts with coarse tests against the same tasks in Python and Rust. They do not stop the project for failing to show a saving on small tasks, where none is expected; three months without a favourable measurement on some pillar do, and so do two reviews of the foundations each followed by a failed gate ([TRAMA-00, "Decisions"](spec/TRAMA-00-Principles-and-Scope.md); [evaluation](docs/eval/README.md)). Complexity is added only after a result that earns it.

Detail in [spec/TRAMA-00-Principles-and-Scope.md](spec/TRAMA-00-Principles-and-Scope.md).

## Decisions

| ADR | Decision | Status |
|---|---|---|
| [0001](spec/adr/0001-canonical-text-and-derived-graph.md) | Canonical text in Git is the source of truth; agents work on a derived graph | working assumption |
| [0002](spec/adr/0002-familiar-single-pass-syntax.md) | Familiar ASCII syntax that parses in one pass | working assumption |
| [0003](spec/adr/0003-short-input-elaborated-canonical-text.md) | A derived effect row, written by the formatter; the return type is the author's | working assumption |
| [0004](spec/adr/0004-value-semantics-and-plans.md) | Value semantics, and plans that cannot change a result | working assumption |
| [0005](spec/adr/0005-inferred-effects-and-pinned-tools.md) | Inferred effects, failure as an effect, external tools pinned by interface | working assumption |
| [0006](spec/adr/0006-laws-as-part-of-the-program.md) | Laws are part of the program | working assumption |
| [0007](spec/adr/0007-fixed-stateless-mcp-surface.md) | A fixed, stateless MCP surface of four tools | working assumption |
| [0008](spec/adr/0008-implementation-and-back-end.md) | The target of translation and the language of the tools: Rust first | accepted in part |

Later research, review and the creator's decisions produced thirteen more records. They extend the first eight, and ADR-0018 changes what is built first; [the second round](docs/research/02-Second-round.md) says what each is worth and what it needs.

| ADR | Proposal | Status |
|---|---|---|
| [0009](spec/adr/0009-provenance-of-tool-data.md) | Provenance of tool data: inferred labels, a policy over flows, approvals that list them | parked |
| [0010](spec/adr/0010-examples-and-law-strength.md) | Example values filled by evaluation, an example beside each signature, law strength | proposed |
| [0011](spec/adr/0011-sketches.md) | Sketches: definitions saved with holes, and fits found by search | proposed |
| [0012](spec/adr/0012-rewrites-and-behaviour-reports.md) | Rewrites tested as laws, and a behaviour report on every change | proposed |
| [0013](spec/adr/0013-runs-as-values.md) | Runs as values: kept bindings, replay, probes and concurrent reads | parked |
| [0014](spec/adr/0014-cost-termination-and-counted-approvals.md) | Cost classes, a `diverge` effect and approvals that carry a count | proposed |
| [0015](spec/adr/0015-a-reader-fitted-to-its-authors.md) | An error census, accepted spellings and tokenizer-neutral lexemes | proposed |
| [0016](spec/adr/0016-other-languages-and-a-public-corpus.md) | A public corpus, one artifact for other languages, imports by checked translation | proposed |
| [0017](spec/adr/0017-the-catalogue.md) | The catalogue of external tools: defaults that fail closed, a narrower pin, observed output types | parked |
| [0018](spec/adr/0018-one-notation-translated.md) | One notation, with no engine, translated to a target the developer chooses; Rust first | accepted |
| [0019](spec/adr/0019-in-place-update-and-static-ownership.md) | Parameters updated in place; ownership decided at translation; every remaining copy reported | working assumption |
| [0020](spec/adr/0020-a-code-first-tool-surface.md) | A code-first surface for finding, reading and changing a program | accepted in direction; design open |
| [0021](spec/adr/0021-using-a-targets-ecosystem.md) | Using a target's ecosystem; modules and the build | **open** |

## Structure

```
spec/                 the specification
  TRAMA-00 … 04       principles and scope, grammar, semantics, MCP surface, threat model
  adr/                decisions, one per file
  examples/           canonical text: what the formatter would save
  mcp/                tool definitions, result shapes, server instructions
docs/research/        origin, second round and annexes A to L; every claim marked VERIFIED, MEASURED or INFERRED
  data/tokens/        the samples behind the token measurements, and their results
  data/census/        probes of forms that other languages make habitual, and what the parser does with them
docs/eval/            how the design will be measured
tools/                checks that need no implementation
.agents/skills/       the syntax reference for agents, mirrored in .claude/skills/
```

## Reading order

0. [DIRECTION.md](DIRECTION.md): where the project is going and why it should exist: what an agent gains over writing Rust, TypeScript or Python directly. It comes before everything else.
1. [AGENTS.md](AGENTS.md): two pages on what this is, where it stands, what is decided and what to do next.
2. [TRAMA-00](spec/TRAMA-00-Principles-and-Scope.md): the pillars, how the thesis can fail, the stages, and the decisions that are waiting with what each blocks.
3. [The evaluation plan](docs/eval/README.md) and [the tasks](docs/tasks/README.md), which say what comes next.
4. [Before an implementation plan](docs/before-implementation.md): what still has to be discussed and decided.
5. Everything else when a task needs it: [TRAMA-01](spec/TRAMA-01-Grammar.md) and [TRAMA-02](spec/TRAMA-02-Semantics.md) for the language, the [ADRs](spec/adr/) for why, [research](docs/research/00-README.md) for the evidence, [the review](docs/review/README.md) for what five rounds of blind reviewers found.

## Checks

```sh
python3 tools/check_examples.py     # every `trama` block and example parses; `trama-invalid` blocks fail; decided cases hold
pip install -r tools/requirements.txt
python3 tools/check_repo.py         # tool definitions, client limits, skill mirror, links
(cd tools && npm ci)                # the tokenizers, at pinned versions
node tools/count_tokens.mjs         # token estimates of what a model loads (TRAMA-03 §2)
node tools/measure_tokens.mjs       # the measurements of annex D, written to docs/research/data/tokens/RESULTS.md
python3 tools/check_sections.py     # every "§n" reference names a section that exists
python3 tools/run_probes.py         # what the parser does with forms that other languages make habitual
python3 tools/eval/check_tasks.py . # the task set of the coarse tests is valid; add --solve --break to run its reference solutions (needs rustc)
python3 tools/prelude.py check && python3 tools/prelude.py render --check   # the prelude's data file is valid, and what it generates is up to date
cargo fmt --check && cargo clippy --all-targets -- -D warnings && cargo test   # the Rust workspace
cargo build --release && python3 tools/check_lexer.py   # the Rust lexer agrees with the reference, token by token
python3 tools/check_parser.py        # the Rust parser agrees with the reference, and the printed tree gives back the text
python3 tools/check_names.py         # the pass over names: the canonical programs resolve, no use or definition escapes it
python3 tools/eval/test_runner.py   # the runner of the coarse tests, with no model; needs Docker
```

The six Python checks run on every pull request and every push to `main` (`.github/workflows/checks.yml`), and so does `check_tasks.py . --solve --break`. So do the cargo commands, the core built for `wasm32-unknown-unknown`, `check_lexer.py`, `check_parser.py`, `check_names.py` and `test_runner.py`.

`check_examples.py` is a single-pass parser for the v0.1 grammar. It parses and does not type-check. It and the Rust parser in `crates/core` together define what the grammar accepts, held to each other by `check_lexer.py` and `check_parser.py` (TRAMA-01 §11).

## For agents

Read [AGENTS.md](AGENTS.md) first. The syntax reference is the skill `trama-syntax` in `.agents/skills/`.

## Credits and licence

TRAMA is created and directed by Nicolás Cribb. The research, the drafts and the measurements were produced with Claude, an AI system made by Anthropic, under his direction. The work this design rests on is credited decision by decision in [ACKNOWLEDGEMENTS.md](ACKNOWLEDGEMENTS.md).

Licensed under the [Apache License, Version 2.0](LICENSE). Material from other projects is listed in [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).
