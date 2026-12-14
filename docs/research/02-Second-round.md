# Second round: where the cost is, and the proposals that followed

This document joins the second round of research (annexes [D](annexes/D-NERD-and-token-measurements.md) to [H](annexes/H-Static-cost-targets-and-bootstrapping.md)) to the decisions it produced ([ADR-0009](../../spec/adr/0009-provenance-of-tool-data.md) to [ADR-0019](../../spec/adr/0019-in-place-update-and-static-ownership.md)). Every ADR is *proposed*. Claims are tagged as in the annexes: **VERIFIED**, **MEASURED** or **INFERRED**.

## 1. What this round asked

The brief was to review NERD, keep researching, and look for approaches that had not been explored, towards a language that frontier models of any vendor can use, that speeds development, raises quality and lowers token use.

The round did four things: it read NERD at its source and measured its claims; it measured what TRAMA's own notation and answers cost; it researched five areas that had no ADR (untrusted data, tests and holes, edits and state, cost and targets, bootstrapping); and it turned what held up into eight proposals.

## 2. What was measured

All counts are for the tokenizers named in annex D, none of which is the tokenizer of a current Claude model.

| Finding | Number | Where |
|---|---|---|
| NERD's published counts for two samples equal the number of words in each file; counted with line breaks they are higher | 32 and 55 published, 39 and 62 measured | annex D §3 |
| Operators written as symbols and as words | one token each, in three tokenizers; three of NERD's words take two | annex D §4 |
| TRAMA's short form against Python on two realistic tasks | 62 against 66, and 134 against 134 | annex D §5 |
| The same code as the argument of a tool call | escaping adds 10% to 14% to TRAMA and 12% to 25% to Python | annex D §5 |
| A `trama_put` answer as text against compact JSON | 30% to 41% fewer tokens | annex D §6 |
| Eight records as a table against compact JSON | 18% fewer tokens | annex D §6 |
| A tool pin inside an effect row | five tokens each time the row is read | annex D §8 |
| All indentation in the canonical examples | 4% of their tokens | annex D §7 |

Three changes followed at once and are already in the specification: results as text and tables (TRAMA-03 §3.4), pins moved out of effect rows (TRAMA-02 §5), and no projection without indentation (TRAMA-01 §12).

## 3. Where the cost is

INFERRED from annex A §3.3, annex D and annexes F to H. In rising order of what they are worth:

1. **The notation.** Counted the same way on both sides, a notation without punctuation or types is worth 7% to 22% against Python (annex D §3). TRAMA's short form is within a few tokens of Python on six small samples while carrying types. These are small terms: the format of an answer moves a few dozen tokens, and a turn costs thousands.
2. **What tools return.** Text for JSON and a table for records are worth 18% to 41% against compact JSON (annex D §6). Data that never reaches the model costs nothing: kept bindings ([ADR-0013](../../spec/adr/0013-runs-as-values.md)).
3. **What the author does not have to write.** An expected value (15 tokens against 37 on the sample), a rule in place of every caller resent (29 tokens against about 69 per caller), concurrency that needs no syntax (14 tokens against 19 and 24) (MEASURED: `data/tokens/RESULTS.md`, proposals).
4. **Turns, which nobody has measured for TRAMA.** Each failed attempt is paid in full, input included. In a language a model has not seen, 83.9% of failures are syntax borrowed from languages it has, and a reference of about 2,100 tokens repairs much of it (VERIFIED: Cheng et al., 2026). This is where [ADR-0015](../../spec/adr/0015-a-reader-fitted-to-its-authors.md) aims.
5. **Work that is repeated.** Tool calls made again by a corrected script, tests rerun, callers found by hand. Replay, hashes and rewrites remove them (ADR-0013, [ADR-0012](../../spec/adr/0012-rewrites-and-behaviour-reports.md)).

Quality follows a different list: what is checked without being asked. A behaviour comparison on every save (ADR-0012), a warning for the law that nothing breaks ([ADR-0010](../../spec/adr/0010-examples-and-law-strength.md)), flows checked before a script starts ([ADR-0009](../../spec/adr/0009-provenance-of-tool-data.md)), a rise in cost class reported on save ([ADR-0014](../../spec/adr/0014-cost-termination-and-counted-approvals.md)).

## 4. The proposals

| ADR | In one sentence | Evidence | Needs |
|---|---|---|---|
| [0009](../../spec/adr/0009-provenance-of-tool-data.md) | Every value carries the tool scopes it derives from and was chosen by, inferred like effects; the host's policy is over flows, and an approval lists them before anything runs | Strong for the problem and for tracking provenance; none yet for inferring it statically for agent code (annex E) | Type checker; curated marks in the catalogue |
| [0010](../../spec/adr/0010-examples-and-law-strength.md) | The tool writes the expected value of an example and keeps stated and filled apart; one example sits under each signature; a law that no mutant breaks gets a warning | Mechanisms are established; no study with agents (annex F) | Reference executor |
| [0011](../../spec/adr/0011-sketches.md) | A definition with holes is saved when its return type and effects are written; a hole reached at run time reports the values in scope; fits include shallow compositions | Good for holes as context; weak for parallel filling (annex F) | Type checker |
| [0012](../../spec/adr/0012-rewrites-and-behaviour-reports.md) | A rewrite rule is written in TRAMA with holes and tested as a law before it is applied; every change of a pure definition is compared with the version it replaces | Rule tools are established; none tests meaning; no study of the report (annex G) | Reference executor |
| [0013](../../spec/adr/0013-runs-as-values.md) | The bindings of a run are kept as an immutable snapshot; a corrected script replays the calls that did not change; reads run concurrently without syntax | Strong for kept state and replay; the concurrency rule rests on Haxl and on the effect scopes (annexes B, G) | Executor with a journal |
| [0014](../../spec/adr/0014-cost-termination-and-counted-approvals.md) | A cost class composed from a table and reported when it rises; `diverge` as an inferred effect; an approval grants a number of calls | Established parts; the count in an approval is new here (annex H) | Type checker; prelude table |
| [0015](../../spec/adr/0015-a-reader-fitted-to-its-authors.md) | The evaluation keeps a census of errors; spellings that models bring from other languages are accepted when they mean exactly the same, and erased by the formatter; lexemes are one token in every tokenizer measured | Strong for the problem; no measurement of a tolerant reader (annexes F, H) | Evaluation across vendors |
| [0016](../../spec/adr/0016-other-languages-and-a-public-corpus.md) | A public conformance corpus first; other languages reached through one component and a derived interface; code imported by translation checked against its original | Established (annex H) | Corpus now; the rest with a native back end |
| [0017](../../spec/adr/0017-the-catalogue.md) | The catalogue of external tools fails closed: an uncurated tool is the most dangerous kind, the pin covers only what changes a call, output types can be observed and are checked | Follows from the threat model ([TRAMA-04](../../spec/TRAMA-04-Threat-model.md)); nobody has kept such a catalogue current | Stage 1b |
| [0018](../../spec/adr/0018-one-notation-translated.md) | One notation, translated to an existing fast language; measured against a model writing Python and writing the target directly | The pillars count the model's time and tokens and the standard of the result, not the time to translate; the notation has room against the languages one writes for speed, and none against Python in size | Stage 1 |
| [0019](../../spec/adr/0019-in-place-update-and-static-ownership.md) | Parameters updated in place; ownership decided at translation; every remaining copy reported | Rebuilding a value to change it costs tokens and copies, measured in review | Census, then stage 1 |

### 4.1 What changed in the proposals after the research

The first versions of these ideas were written before the annexes. The research corrected them, and the corrections are recorded here because they are the reason to trust what is left.

- **Content is not harmless** (annex E §6.1). The first version of ADR-0009 guarded only the values that select a destination. Two of three incidents leaked through content sent to a destination the user had chosen, so the policy gained private and public marks.
- **A constant is only as trusted as the conversation that wrote it** (annex E §4.6). An agent that has read injected text can write the attacker's address as a literal. The host has to know what the conversation has read.
- **A filled value proves nothing about correctness** (annex F §8.1). It records what the code does. Stated and filled laws are counted apart, and the mark is in the text.
- **A list of surviving mutants after success restarts the loop that `all laws pass` exists to stop** (annex F §8.3). Only the law that nothing breaks is reported unasked.
- **A sketch has no effects to derive** (annex F §8.4). It is saved only with its return type and effect row written.
- **Parallel agents on separate holes are not a reliable gain** (annex F §5.4). The proposal keeps the guards and drops the claim.
- **Naming a run inside the code would put a handle that expires into a program** (annex G §9). The run is an argument of `trama_run`.
- **Emitting TypeScript, C#, Python and C as source would break the promise of identical results** (annex H §6.3). The proposal became one component and a derived interface.
- **A cost class on every signature would rewrite every caller on a deep change** (annex H §6.1). It is reported when it rises.
- **A grammar mask cannot be reached through MCP and removes the small part of the errors** (annex F §8.6). It stays a by-product.

### 4.2 How the proposals meet

- Kept bindings (ADR-0013) are also the first defence against injected text: what the model does not read cannot instruct it (ADR-0009 decision 11).
- The journal that replay needs (ADR-0013) is the journal that pausing needs (ADR-0008), and it gives code with effects its first laws.
- The behaviour comparison (ADR-0012) and a filled example (ADR-0010) report the same fact, what the previous version did. One needs no law.
- A rewrite tested as a law (ADR-0012) uses the word plans use, `tested` (ADR-0004).
- The cost table (ADR-0014) yields the bound on tool calls that an approval caps, next to the flows it lists (ADR-0009).
- `diverge` (ADR-0014) makes "pure" mean total, which is what reordering needs in class B plans (ADR-0004).
- The written effect row of a sketch (ADR-0011) lets the policy check a script before every body exists (ADR-0005).
- The conformance corpus (ADR-0016) is what checks a second executor, a component and an imported function alike.

## 5. What was rejected or deferred, and why

| Idea | Verdict | Reason |
|---|---|---|
| Operators as English words (NERD) | Rejected | One token either way in three tokenizers; three of the words cost more (annex D §4) |
| Dropping parameter types to save tokens | Rejected | They are what lets a mistake be reported before running (annex D §11) |
| A projection without indentation | Rejected | 4% (annex D §7) |
| Model calls and MCP calls as statements of the grammar (NERD) | Rejected | A catalogued tool has a type, an effect and a pin (annex D §9) |
| Source emitters for other languages | Rejected for now | Drift between targets (annex H §3.1) |
| A general static cost analysis | Rejected | "Unknown" too often; a table covers the prelude exactly (annex H §1) |
| A planner that never sees tool results, as the only mode | Rejected | 0% on tasks whose plan depends on data (annex E §5) |
| A mutation score | Rejected | Inflated, depressed and unreliable in known ways (annex F §3) |
| A grammar mask as a requirement | Rejected | Not reachable through MCP (annex F §6.2) |
| A live interpreter session between calls | Rejected | The notebook failure (annex G §4.2) |
| A built-in scheduler for several agents | Deferred to the host | Mixed evidence (annex F §5.4) |
| `replace` inside a definition | Proposed, to be measured | Its failures are anchors; definitions are short (annex G §1.6) |
| Plans and `trama_bench` in the surface of stages 1 and 2 | Postponed to stage 4 | Nothing can test a directive before a back end applies it, and they cost definition tokens in every session |
| A register machine as the reference | Replaced by an evaluator with an explicit stack | The reference has to be right and readable before it is fast (ADR-0008) |
| Reading as a security class | Rejected | A search query or a URL carries data out (TRAMA-04) |
| Leaving the syntax untested until stage 1 exists | Rejected | The parser exists; a census needs nothing else (docs/eval) |
| Rejecting definitions not shown to terminate | Rejected | The author pays; a label costs nothing (annex H §2) |

## 6. What "universal" would take

INFERRED from annex H §5 and §6.6.

- The notations that became common were defined in practice by executable examples, required two independent implementations before a feature counted, and sat under a body that no vendor controls. TRAMA has one author and no implementation. That is an order of work.
- A model's training cannot be commanded. The case to plan for is permanent use in context: a reference of about 2,500 tokens, four tools, and answers that carry the next step.
- Tolerance has to be specified to be safe. RFC 9413 describes the hazards of applying the robustness principle too broadly and proposes active maintenance of the specification in its place (VERIFIED: RFC 9413, abstract and introduction). ADR-0015 follows it: the accepted spellings are in the grammar, and the formatter erases them (INFERRED).
- The claim the project can test is narrow: with the served reference and the same scaffold, models from at least two of three vendors meet the decision rule against real languages they already know (ADR-0016 decision 9; the rule is in [docs/eval](../eval/README.md)). An open specification, the corpus and a second implementation are what could widen it later.
- No lexeme should be chosen for one tokenizer. The three measured disagree on `|>`, on a digit after a space and on an underscore (annex D §8).

## 7. What appears to be new here

Each item is something we did not find in the work we read. That is a statement about our reading, which was not exhaustive, and every item rests on the prior work named next to it. Corrections are welcome as issues.

| Idea | Where | Nearest prior work |
|---|---|---|
| Plans that cannot change a result, classified by how preservation is known, as separate definitions an agent can try and discard | ADR-0004 | Halide, Exo, Futhark |
| The effect row of a script compared with the host's policy before the first instruction, with tools pinned by a hash of their interface and the model shown only curated signatures | ADR-0005 | Koka, AILANG, midad; tool pinning proposals |
| Marks for failure exits placed by the formatter | ADR-0003 | `try` in Zig and Swift, `?` in Rust, written by the author |
| Labels for integrity inferred before running, for scripts an agent writes; targets as distinct types; an approval that lists flows | ADR-0009 | CaMeL, FIDES, Flow Caml, LLMbda |
| Stated and filled laws kept apart in the text and in every count; a warning for the law that no mutant breaks as the one report shown unasked | ADR-0010 | ppx_expect, insta, FitSpec |
| A saved sketch whose written effect row is a bound the policy can check | ADR-0011 | Hazel, GHC typed holes |
| A rewrite rule tested as a law before it is applied; every save of a pure definition compared with its previous version | ADR-0012 | Coccinelle, Refaster, Rerast, Retrie; differential testing |
| Replay keyed by content with no rule for the author; reads made concurrent by their effect scope | ADR-0013 | Cloudflare's durable runtime, Temporal; Haxl; LLMCompiler |
| An approval that carries a number of calls, bounded by a static estimate | ADR-0014 | CEL cost budgets in Kubernetes |
| The spellings a reader tolerates as a measured, versioned part of the grammar, decided by a census of model errors | ADR-0015 | RFC 9413; compilers that recognise foreign constructs |
| The effect row as the import list of a component | ADR-0016 | The component model and WIT |
| Measurements: NERD's published counts are word counts; symbols and words cost the same; code as a tool argument pays for its line breaks; a hash in a signature costs five tokens | annex D | NERD, TOON |

## 8. Candidates without an ADR

- **A model call with a typed result.** A catalogued tool whose result type is the schema the answer must meet; Jac's meaning-typed calls are the precedent (annex A §2). Its output keeps the labels of its input (ADR-0009 decision 11).
- **Batching.** A catalogue entry can declare a batch form of a read, and the executor can use it for a `map`; Haxl does this for data sources.
- **A conditional value without braces**, grouped parameter types, one-word prelude names: measured in annex D §8 and listed in TRAMA-01 §12; ADR-0015 gives the procedure to decide them.
- **TOON's header and quoting rule for tables** (TRAMA-03 §7).
- **Amendments to ADR-0007** from annex G §9: everything loaded at start byte-identical for a version, with a test; an outline for a namespace; a size argument on `trama_find` and `trama_view`. They are listed in that ADR.

## 9. Order of work

INFERRED. Nothing here starts before the creator accepts the ADRs it depends on. The stages are those of TRAMA-00.

1. **Stage 0.5, with nothing built**: the census with the existing parser (ADR-0015); the conformance corpus over the existing examples (ADR-0016 decisions 1 and 2); diagnostics for the foreign forms already known.
2. **Stage 1, the pillar test**: a checker and a translator to one existing language (ADR-0018, ADR-0008), one tool, and the three pillars measured on public definition and performance tasks.
3. **Stage 2, programs that last**: the store, the other three tools, `rewrite` and the behaviour line (ADR-0012), sketches (ADR-0011), laws with filled examples and their strength (ADR-0010).
4. **Stage 3, scripts over tools**, when a host exists: kept bindings (ADR-0013), the catalogue (ADR-0017) and held writes (ADR-0009) are parked until then.
5. **Stage 4, the performance layer**: plans and `trama_bench`, the cost table and `diverge` (ADR-0014), the component and its interface, imports by checked translation (ADR-0004, ADR-0016).

Postponed with no stage: concurrent reads and laws made from a run (ADR-0013 decisions 6 to 8), a model call inside a script (ADR-0009 decision 11).

## 10. What the evaluation has to answer

Added to [docs/eval](../eval/README.md):

| Question | ADR |
|---|---|
| How often does the static check refuse or ask on scripts that are harmless? | 0009 |
| What is utility on tasks whose plan depends on data, and what do adaptive attacks achieve? | 0009 |
| How many expected values are wrong per task, with and without filling? | 0010 |
| Does the example line under a signature change success or cost? | 0010 |
| Does T5004 change cost per solved task? | 0010 |
| How many round trips does a `replace` miss cost, and from which length does it pay? | 0012 |
| How many callers does a rule rewrite, against callers resent by hand? | 0012 |
| How many unintended changes does the behaviour line catch that no law caught? | 0012 |
| How many tool calls per solved task are replayed, and how much wall time do concurrent reads save? | 0013 |
| How often is the derived cost class `unknown`, and how often wrong against the fitted one? | 0014 |
| Which constructs fail on a first attempt, by model? | 0015 |
| Does an accepted spelling lower first-attempt failures without raising silent errors? | 0015 |
| Does a grammar mask, where a vendor offers one, change anything the census does not? | 0015 |
| Do models from three vendors solve the suite within the margins of the decision rule against the baselines? | 0016 |
| Does a model writing TRAMA meet the three pillars against a model writing the target language, and the gate against Python? How fast is translated code next to code written directly? | 0018 |
| How many scripts that write need more than one phase of approval, and how long does an approval of held writes take? | 0009 |

## Numbers re-read at their source

The annexes were written by research agents that read pages through an automated reader. Before these figures entered an ADR they were read again at the source, in the main session, on 2026-12-14, and they matched: the Cangjie study (83.9%, 2,146 tokens, 4.8% to 50.4%; ADR-0015, ADR-0016); examples on tool definitions (72% to 90%; ADR-0010); CaMeL (77% against 84%; ADR-0009); accepted permission prompts (93%; ADR-0009); adaptive attacks on twelve defences (ADR-0009); code actions across 17 models (ADR-0013); the snapshot study (ADR-0010); the unvalidated-translation ablation (11.6 against 11.8; ADR-0016); TOON's own benchmarks and NERD's published counts (annex D).

Two corrections came out of that pass and are in the annexes: the token cost of agents in the Cangjie study (annex H §4.3) and the context figures of the tool search example (annex B §2.2).

Every other figure in ADR-0009 to ADR-0016 is as its annex reports it, and is to be read again at its source before the ADR that uses it is accepted.

## Sources verified for this document

Works cited above or in ADR-0013 and ADR-0015 that are in no annex. Each page was fetched on 2026-12-14.

- Simon Marlow, Louis Brandy, Jonathan Coens, Jon Purdy (2014). *There is no Fork: an Abstraction for Efficient, Concurrent, and Concise Data Access*. Proceedings of the 19th ACM SIGPLAN International Conference on Functional Programming (ICFP '14), 325–337. DOI 10.1145/2628136.2628144. https://simonmar.github.io/bib/nofork-2014_abstract.html
- Sehoon Kim, Suhong Moon, Ryan Tabrizi, Nicholas Lee, Michael W. Mahoney, Kurt Keutzer, Amir Gholami (2024). *An LLM Compiler for Parallel Function Calling*. ICML 2024 (PMLR 235). arXiv:2312.04511. https://arxiv.org/abs/2312.04511
- Martin Thomson, David Schinazi (2023). *Maintaining Robust Protocols*. RFC 9413, Internet Architecture Board. DOI 10.17487/RFC9413. https://www.rfc-editor.org/info/rfc9413
- Junhang Cheng, Fang Liu, Jia Li, Chengru Wu, Nanxiang Jiang, Li Zhang (2026). *Can LLM Coding Assistants Support Emerging Programming Languages? An Empirical Study on Cangjie*. ESEM 2026, article 44. https://drops.dagstuhl.de/storage/00lipics/lipics-vol394-esem2026/LIPIcs.ESEM.2026.44/LIPIcs.ESEM.2026.44.pdf (also cited in annex H §4.3; re-read here because ADR-0015 rests on it).
