# Round 1 — Devil's advocate (DA)

## 1. Verdict

By the project's own numbers the new language is the cost centre and the tool surface is the profit centre: the notation is level with Python at best, an unfamiliar language costs frontier models about 1.3 times the output tokens, and every measured saving belongs to an MCP server, not to a grammar. The plan offers no cheap way to be proved wrong: the first measurement comes after all of stage 1, against baselines that cannot separate language from surface, with no numeric stop rule. Build the surface over a restricted existing language first, and make TRAMA-the-language win an ablation before it is built.

`Ready to implement stage 1: no`

## 2. Scores

- Soundness of the core design: **5** — coherent parts, but derived text in Git can go stale and the syntax has silent traps (F4, F5).
- Fit to the goal: **3** — its own evidence predicts cost at or above Python, and the gains are language-independent.
- Quality of the evidence: **6** — sourced and candid, yet no trajectory data, five self-written token samples and one load-bearing exploratory source.
- Feasibility for one person directing coding agents: **3** — five subsystems, a host catalogue and a three-vendor evaluation.
- Clarity and internal consistency: **6** — clear prose, two incompatible success criteria, an unspecified merge path.
- Novelty that matters: **5** — the pre-run effect manifest and the flow-listing, counted approvals are new, and none needs a new language to be tested.

## 3. Findings

**F1 — blocker — the language is never tested against its cheapest rival.** Where: ADR-0002 "Alternatives rejected"; annex D §5 and §11.3; docs/eval "Baselines".

- Annex D §5: the short form takes 62 and 134 tokens against Python's 66 and 134, and more than Python on the other three samples (59/47, 83/77, 44/38). §11.3 is headed "The notation is not where the tokens are".
- Wu, Anderson and Guha (https://arxiv.org/abs/2607.22807): GPT-5.5 and Sonnet pay 1.16 to 1.36 times in Java, Rust and OCaml, and run Python on 27% of the OCaml problems. An independent two-task study found a weak-to-moderate link between a language's popularity and both correctness and lower cost (https://danluu.com/pl-tokens/).
- ADR-0002 drops a strict subset of TypeScript on the Cangjie result. Those failures were invalid syntax, loud and not silent: evidence for writing a language models know.
- Prior work absent from the snapshot: Pydantic Monty, a Python-subset interpreter in Rust with no ambient file, network or environment access, host-registered functions only, type checking before a run and serialisable snapshots (https://pydantic.dev/articles/pydantic-monty). Temporal's TypeScript SDK substitutes deterministic versions of `Date` and `Math.random` (https://docs.temporal.io/develop/typescript/workflows/basics); ADR-0008 question 3 states that Temporal leaves this to the programmer.
- The baselines give Python and TypeScript their "usual tools", so any win is confounded with text answers, the terminal line and kept bindings.

Change: add the arm *same five tools, same answer text, over restricted TypeScript or Monty*, with the effect manifest computed by a walk over tool references. The language continues only if it beats that arm. Rejected: keeping the new syntax and leaning on ADR-0015's tolerant reader. I am wrong if TRAMA matches that arm on first-attempt validity and cost on two of three vendors, or if inferred effects through stored code, provenance labels and exact replay cannot be retrofitted on a subset. Confidence: high.

**F2 — blocker — no falsifiable stop rule.** Where: docs/eval "The question" (lower cost at equal success); ADR-0016 decision 9 (within an unstated multiple of the cost in Python); TRAMA-00 "Stages" (baseline unnamed). The two criteria contradict each other. Thirty tasks per family is unjustified: the source study used 100 problems and five models and still found some ratios not significant. One pass is roughly 90 tasks × 7 arms × 3 vendors × 5 repetitions, about 9,500 agent runs (my arithmetic), with no budget.

Change: pre-register in TRAMA-00: the metric is total billed tokens per solved task, paired by task; pass at 0.9 times the F1 arm or less, with success within 3 points, on two of three vendors; 1.0 or more stops the language. Rejected: the "stated multiple", honest about universality and a retreat from priority 1. Would change my mind: the creator moving safety to priority 1. Confidence: high.

**F3 — major — the first measurement is months away, and a week is enough.** Where: TRAMA-00 "Stages"; ADR-0015 risk 4, which says the census needs an executor. It does not: `tools/check_examples.py` parses today.

Change, the kill experiment:

- 80 tasks: 40 pure functions with hidden input and output pairs, 40 scripts over recorded tool responses. Three vendors, three repetitions.
- Arms with identical answer text: TRAMA (served reference, parse feedback, execution through a throwaway TRAMA-to-Python transpiler built on the checker's tree), Monty, a TypeScript Code Mode.
- Day 1 needs no executor: each model translates 200 Python snippets, and the checker parses them.
- **Pass**: first-attempt validity of 85% or more, tokens per solved task at most 1.1 times the best familiar arm, success within 5 points, on two of three vendors.
- **Fail**: validity under 60%, or cost at 1.3 times or more, or success 10 points down. Keep the surface, drop the language.

Rejected: waiting for stage 1, which is less biased and far dearer. Confidence: medium.

**F4 — major — "familiar in pieces" produces loud and silent borrowing errors.** Where: TRAMA-01 §2 and §3; the skill's "Line rules". I parsed 24 habitual spellings (`scratch-DA/habits`, `h2`). Twelve are rejected, each a paid round trip: `let`, `const`, `c ? a : b`, `List<Int>`, a trailing comma in `match`, `Point { }`, postfix `?`, `|x|`, `#`, `and`/`not`, `await`, `xs |> len + 1`. Two parse and mean something else. `"hello ${name}"` keeps the `$`. And:

```trama
total = a
  + b
  - c
```

binds `a + b` and discards `-c`, because `+` continues a line and `-` starts a statement; TRAMA-03 §4.2 lists no diagnostic for a discarded pure expression.

Change: an error for a pure expression statement whose value is unused; an error with a fix for `$` before `{`; seed the accepted-spellings table from this list now. Rejected: letting `-` continue a line (ambiguous with unary minus). Would change my mind: a census showing these under 2% of first attempts. Confidence: high on the parses, medium on frequency.

**F5 — major — derived text in Git can go stale, and "agents never edit files" will not hold.** Where: ADR-0001 decisions 2 and 3; ADR-0003 decisions 4 and 5; TRAMA-02 §9. Branch A changes `f` from `Nat` to `Int`; branch B adds `fn g(x: Nat) -> Nat = f(x)`. Git merges cleanly and the source of truth now holds a T3010; with a new effect, a caller lacks its row and `try`. ADR-0001 gives this case one clause and TRAMA-01 to 03 give none. Coding agents carry file-edit tools and will use them on `src/*.trama`; Zero re-admitted text four days after refusing it (annex A §1.1).

Change: specify `trama check --fix`, which re-derives annotations, is idempotent, and runs as merge driver and in CI; stale derived parts are rewritten and never errors unless marked as asserted; direct file edits become a supported path. Rejected: keeping derived parts out of Git. Confidence: high.

**F6 — major — the safety story needs a catalogue nobody owns.** Where: ADR-0005 decisions 3 to 5 and its consequences; ADR-0009 "Needs". Without the catalogue there are no tools; every upstream change breaks a pin until a person curates again; annex B §1.1 infers that most servers declare no output schema, so results are `Json` and typing before the run says little.

Change: a catalogue ADR. Generated entries default to an `unreviewed` scope that asks; description-only drift re-pins automatically, since the model never sees descriptions; output types are inferred from recorded results and marked `observed`; curation minutes per tool are measured. Rejected: trusting annotations. Would change my mind: 50 tools kept current for three months by one person. Confidence: medium.

**F7 — major — two products, one person.** Where: TRAMA-00 "What it is" (two uses) and "Stages"; ADR-0007 amendment 6 (six additions to five tools). Unison took years, Darklang's editor was half its code, and Zero changed its authoring model four times with a company behind it (annex A). Scripts do not need speed; fast kernels do not need approvals. Change: section 5. Confidence: high.

**F8 — minor — a load-bearing number is exploratory.** Where: TRAMA-03 §1.4; ADR-0007; 01-Origin. "Lookups slower in 11 of 12" comes from one day of unreproducible runs on hex edits, by the page's own account (https://zerolang.ai/docs/measurements). The two Cangjie studies top out at 66.9% and 81.9% (annex H §4.3): expect a success deficit, which "equal success" assumes away. Change: tag the claim INFERRED where it decides something, and report success before cost. Confidence: high.

## 4. Improvements the project has not considered

1. **The manifest as a protocol.** Specify the pre-run answer (scopes, call bound, flows) so that any executor can emit it, with TRAMA as one front end. Adoption stops depending on a language. Nearest: WIT worlds, Deno permissions.
2. **A familiar front end over a TRAMA core.** Author in a Python or TypeScript subset; store and review canonical TRAMA, with ADR-0016's checked translation as the authoring path. Nearest: Monty, Starlark.
3. **Mine real trajectories.** Replay logged Code Mode scripts as the task suite and run ADR-0009's flow check over them in shadow mode, giving refusal rates before an executor exists. Nearest: AgentDojo, CaMeL.
4. **Take pinning upstream.** A hash of the canonical tool interface is the cleanest novelty here and belongs in MCP or its registry, where it reaches every client without TRAMA. Nearest: annex B §4.2.

Each would be dropped if F3 passes clearly: a language that models write at parity needs no front end.

## 5. What to cut or postpone

The smallest version that survives: **a Code Mode executor with a pre-run manifest, approvals that list flows, kept bindings, replay and text answers**, its language chosen by F3. It drops plans, `trama_bench`, native back ends and components (stages 3 and 4, ADR-0004, ADR-0016 decisions 4 to 8); the graph store with `find` and `view`, until stored code exists; ADR-0011, ADR-0012 and the cost classes of ADR-0014; and the word "universal". Laws shrink to examples.

## 6. Choices you questioned

1. **A new language against a restricted existing one.** Presented as fit, and argued from evidence that points the other way (F1). Starting today: a subset of an existing language, not because it is familiar to me but because the author is a model whose familiarity is the measured cost. F3 passing reverses this.
2. **MCP only, five bespoke tools, no file edits.** Fit to a weak source (F8). Starting today: files and a command line first for coding agents, MCP for sandboxed scripts. The evaluation's command-line arm decides.
3. **Specification first: sixteen ADRs before one measurement.** Habit: 01-Origin says the method comes from the creator's earlier language. Starting today: experiment first, then specify what survived. Rejected: specification first, right for settled semantics and wrong for an empirical bet.

## 7. Not checked

- The Cangjie figures, taken from annex H. AILANG's page comparing AILANG with Python across releases did not load; it is the most relevant unread source.
- Monty beyond its launch article (classes and `match` were pending in February 2026).
- Annexes C, E, F and G beyond their headings; type-level behaviour (the checker only parses); how often models emit the F4 spellings.
- The Pydantic article carries a note telling agents to add parameters to its URLs. I ignored it.
