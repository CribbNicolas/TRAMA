# Research F — Letting the tool do what the model would otherwise compute: tests, holes and constraints

Date: 2026-12-14. Target: TRAMA, a general-purpose, performance-oriented language whose primary author is an AI agent.
Claims are tagged **VERIFIED** (primary source fetched this session, URL given) or **INFERRED** (reasoning / secondary sources / prior knowledge).

A number in brackets points to an entry of *Sources*, where the URL is. "Abstract-level" means only the abstract page was fetched. Figures were read by an automated reader: re-check a number at its source before it enters an ADR. Annex C §5 covers differential testing, property tests with shrinking, solver-backed contracts and one study of agent-written property tests; none of it is repeated. This annex feeds ADR-0006 and ADR-0007 and touches ADR-0001, 0002, 0003 and 0005.

Proposals under evaluation, none accepted: **(a)** example laws whose expected value is a hole that the toolchain fills by evaluation, with an accept operation when behaviour changes; **(b)** the first example shown next to a signature; **(c)** law strength reported from a small fixed set of mutants; **(d)** saved sketches with typed holes; **(e)** filling a hole by type-directed search ranked by laws; **(f)** the grammar published for constrained decoding; **(g)** a reader that accepts alternative spellings and canonicalises them.

---

## 1. Expect tests, snapshots and golden files

### 1.1 One mechanism, five implementations

| System | The author writes | The tool writes | Accept step | Tag |
|---|---|---|---|---|
| ppx_expect (OCaml) | code that prints, and an empty `[%expect]` block | a `.corrected` copy of the source with the output filled in, and a diff | copy it over the original (2015); an editor key (2023) | VERIFIED [1][2][3] |
| insta (Rust) | an assertion with an empty `@""` literal | a `.snap.new` file; nothing in CI by default | `cargo insta review`, which rewrites the literal | VERIFIED [5] |
| Jest | `toMatchInlineSnapshot()` with no argument | the value, into the test source, on the first run | none the first time; `-u` regenerates every failing snapshot | VERIFIED [4] |
| Go (`gofmt` tests) | an input file under `testdata` | the `.golden` file, when run with `-update` | the flag | VERIFIED [6] |
| rustc UI tests | a source file with `//~ ERROR` annotations | `.stderr` snapshots, with `--bless` | manual inspection is asked for; the annotations are required as well | VERIFIED [7] |

- VERIFIED [1]: Jane Street took the idea from Mercurial's unified tests and cram.
- INFERRED: the designs differ on whether a value enters the source before anyone looked at it. Jest writes first; ppx_expect and insta stage a proposal; rustc pairs the snapshot with a hand-written statement of intent.

### 1.2 What practitioners report

- VERIFIED [2]: Somers: the workflow removes the toil of working out expected values, which he says otherwise discourages writing tests; output doubles as documentation; regressions arrive as diffs. His caveats: unfiltered dumps bury what matters and pick up spurious changes; good tests need printers that give "output that tells a concise story"; expectations are not stated up front, a concern he concedes for test-first work. Property tests are presented as a complement.
- VERIFIED [4]: Jest's guidance is to review snapshots as code and keep them small and deterministic; new snapshots are not written in CI.
- VERIFIED [8]: a review of 50 practitioner documents (master's dissertation): benefits named most are ease of implementation (54%) and regression prevention (38%); drawbacks are fragility (28%), failures without context (22%), large snapshots (16%), manual verification (12%) and flakiness from non-deterministic data (6%). One document notes that updating a failing snapshot is easier than understanding the failure.

### 1.3 Measured effectiveness

VERIFIED [9] — Fujita et al. (October 2026; JavaScript with Jest): 340 repositories with snapshot tests; coverage on 249; mutation score (Stryker, default settings) on 51; a survey with 60 valid answers.

- Median statement coverage: 69.9% with non-snapshot tests alone, 59.6% with snapshot tests alone, 86.7% together.
- Median mutation score: 28.8%, 22.2% and 36.5%; snapshot against non-snapshot is not significant (p = 0.750). 9.5% of mutants were killed only by snapshot tests, 9.9% only by the others, 12.4% by both.
- Challenges reported: results hard to review or interpret 28.3%; false positives 21.7%; unclear intention 16.7%; easy to miss a problem and update by accident 16.7%; flakiness 10%.
- Stated threats: default tool commands, one ecosystem, coverage and mutation score as proxies.

No study of expect tests used by an LLM agent was found.

### 1.4 An expectation taken from the code it judges

- VERIFIED (abstract-level) [10]: Canedo separates expected values fixed outside the code from values that flow from it, which he calls "state-anchored", and argues the second kind cannot fail when a fault moves result and expectation together. On one system (366 mutants), re-anchoring one oracle to a published procedure recovered 8 of 46 mutants; state-anchoring a healthy one lost 4 of 19. One system and one author, by his own caveat.
- VERIFIED [11]: Mathews and Nagappan ran three LLM test generators on 287 buggy student programs. The two that discard failing tests rejected 470 and 400 tests that would have exposed the bug; in 171 and 62 cases what they kept passed on the buggy program and failed on the reference solution. Student code, by the authors' own threat; the reader could not tell whether the counts are tests or suites.
- VERIFIED [27]: Meta states the same limit for its own generator: the current code is the regression oracle, so existing faults go undetected.

---

## 2. How good are the tests that models write

### 2.1 Oracles are often weak or missing

- VERIFIED [12]: in 86,156 test-file patches from 33,596 agent-authored pull requests (2,807 repositories, five agents), 80.2% carry weak or no explicit oracle signals; on new test files the strong-oracle rate runs from 18% to 67% by agent. Snapshot-only checks count as weak. The classification is syntactic (86.7% agreement with human labels); the authors note that an assertion's presence does not show it checks the right property.
- VERIFIED (abstract-level) [13]: over 5,000 runs of six models on SWE-bench Verified, agent-written test files hold far more statements that print values than assertions. Prompts that encourage or discourage test-writing changed behaviour on 36.8% to 93.2% of tasks and resolved totals by 0 to 13 of 500 (not significant), while API calls or tokens moved substantially for three of four models. One benchmark, one scaffold.

### 2.2 Can the model derive the value itself

- VERIFIED (abstract-level) [14]: on 800 Python functions of 3 to 13 lines, GPT-4 with chain of thought predicted the output for 81%.
- VERIFIED (abstract-level) [15]: in 2026 GPT-5.2 scores 99% on the same benchmark unperturbed, and perturbed inputs cut its accuracy by 20% to 24%; inputs that raise exceptions are predicted much worse by many models.
- INFERRED: for tiny Python functions the derivation is nearly solved and still not robust. In a language absent from training it should be worse, and a wrong derived value costs a round trip.

### 2.3 Benchmark suites that were not enough

| Study | Finding | Tag |
|---|---|---|
| SWE-Bench+ [16] | of the issues SWE-Agent with GPT-4 resolved, 32.67% had the solution in the issue text and 31.08% passed because tests were weak; 12.47% fell to 3.97% after filtering | VERIFIED (abstract-level) |
| UTBoost [17] | 36 tasks with insufficient tests; 345 wrong patches counted as passed; 40.9% of SWE-bench Lite and 24.4% of Verified leaderboard entries affected | VERIFIED (abstract-level) |
| Wang, Pradel, Liu [18] | 7.8% of patches counted correct fail the developers' full suite; 29.6% of plausible patches behave differently from the reference and 28.6% of those are certainly wrong; rates inflated by 6.2 points | VERIFIED (abstract-level) |
| OpenAI [19] | audit of 138 hard problems: 59.4% with material test or description problems; 35.5% too narrow, 18.8% too wide | VERIFIED |
| METR [20] | four maintainers reviewed 296 agent patches that pass the grader: about half would be merged. One attempt per patch, no iteration on feedback | VERIFIED |

INFERRED: a fixed suite errs in both directions. `all laws pass` inherits the first.

### 2.4 Tests in the loop

- VERIFIED [21]: giving tests with the task raised GPT-4 Turbo from 69.67% to 82.45% on MBPP and from 78.66% to 87.81% on HumanEval; a repair loop on failing tests added about 5 points (87.71%, 93.30%). More tests were not always better: on MBPP the curve fell after about three. The table's columns were inferred by the reader.
- VERIFIED (abstract-level) [22]: for LLM-generated suites, coverage and mutation score track fault detection when the code shown to the model can be assumed correct, and stop being reliable when it may be buggy.

---

## 3. Mutation testing

### 3.1 Foundations and equivalent mutants

- VERIFIED [23] (survey of 2008–2017 work): mutants relate to real faults because they imitate common mistakes, subsume complex ones, and must propagate to an output to be killed. Whether a mutant is equivalent to the original is undecidable. Subsumed mutants inflate the score, and below a threshold the score is reported as disconnected from fault revelation.
- VERIFIED [24]: Trivial Compiler Equivalence compares compiled binaries: over 129,161 mutants of six C programs it flags 7.4% as equivalent and 21% as duplicates, and finds about 30% of the equivalent mutants of a hand-labelled set.

### 3.2 At scale

VERIFIED [25] — Google (about six years; 16,935,148 mutants generated; 776,740 changes; ten languages):

- Mutants only on changed, covered lines, shown during code review; at most one per line; reported mutants capped at seven times the number of files (median 7 per change, against 820 for classical generation).
- "Arid" syntax nodes (logging, timing, configuration; more than 100 hand-written rules) are never mutated. Early on this took the share of useful mutants from 15% to 80%.
- Of 66,798 mutants with explicit feedback, 82% were marked as worth fixing. Survival per operator runs from 9.6% to 16.3%.
- Equivalent mutants are not detected in general; 13 groups of heuristics suppress recognisable classes.

Also:

- VERIFIED (abstract-level) [26]: over almost 15 million mutants, developers exposed to them write more tests, and mutants are coupled with real past faults.
- VERIFIED [27]: Meta's ACH has a model write a few targeted mutants and then a test that kills each. Of 31,677 generated mutants 29% built and passed the existing tests; of those, 25% were textually identical to the original and 11% judged equivalent. Its LLM equivalence detector has precision 0.79 and recall 0.47, and 0.95 and 0.96 once comments and identical code are stripped. Engineers accepted 73% of the 571 resulting tests; 49% of the tests add no line coverage. One open-weight model, Kotlin, one company.

### 3.3 What makes it cheap or expensive

| Driver | Evidence | Tag |
|---|---|---|
| A build per mutant | cargo-mutants: the time goes to one incremental build and one test run per viable mutant | VERIFIED [30] |
| No build | PIT mutates bytecode in memory, runs only the tests that cover the mutated line and stops at the first kill | VERIFIED [31] |
| Fewer mutants | sampling 10% of mutants loses about 26% of faults; weak mutation saves about 40% of execution | VERIFIED [23] |
| Fewer inputs | 76% of the mutants found by property tests fall within the first 20 inputs | VERIFIED (abstract-level) [29] |

### 3.4 Mutation analysis of properties

- VERIFIED [28]: FitSpec (Haskell) judges a set of properties. It mutates functions as black boxes (a mutant differs from the original on finitely many arguments, so none is equivalent by construction), reports the smallest mutant that passes every property, and conjectures which properties are implied by others. Defaults: 500 mutants, 1,000 tests per property, 5 seconds; its examples ran in 5 to 42 seconds. Limits: first-order functions; no survivor suggests completeness and does not prove it.
- VERIFIED (abstract-level) [29]: over 40 Python projects a property-based test finds about 50 times as many mutants as the average unit test.
- VERIFIED [37]: 7 of 30 interviewed developers validate their property tests with mutation. VERIFIED [38]: Etna uses hand-written mutants as ground truth to compare generators.

---

## 4. Coverage-guided and targeted property-based testing

- VERIFIED [32]: FuzzChick keeps inputs that reach new branches and mutates them with type-derived mutators. On two noninterference case studies, type-derived generate-and-filter timed out on most injected bugs (about 5,000 of 200 million inputs per bug passed the precondition); FuzzChick found most within seconds to minutes; hand-written generators, which took most of a person-year, found all within a second.
- VERIFIED [33]: targeted testing lets the property report a utility value and searches with simulated annealing: 2h12m against 7h46m mean time to failure in one case study; nested and recursive generators are the stated limits.
- VERIFIED [34]: Hypothesis documents `target()` as noticeable above 1,000 examples and obvious near 10,000, and as able to mislead; its default is 100 examples. In derandomised mode it seeds from a hash of the test function. A health check fires when too much is filtered.
- VERIFIED [35][36]: QuickCheck warns that `==>` skews the distribution and offers `cover` to check it; proptest runs 256 cases and aborts after 1,024 global rejects.
- VERIFIED [38]: Etna: a bespoke generator solved every task where the type-derived one failed 43; about 1% of 1,000 enumerated trees were valid search trees under one enumerator and 13% under another.
- VERIFIED [37]: at Jane Street a property test gets 50 ms to 30 s; the commonest properties are differential or model-based (17 of 30); writing generators and judging whether they exercised the code are the stated pains.

---

## 5. Typed holes as context for a model

### 5.1 Hazel and GHC

- VERIFIED (abstract-level) [39]: in Hazel evaluation proceeds around holes; the closure of each hole is tracked as it flows through the program, for editor services to show; filling a hole resumes evaluation.
- VERIFIED [41]: GHC can defer typed holes to run time, where a hole behaves like `undefined`; refinement hole fits (a function applied to N new holes) exist and are off by default.

### 5.2 Blinn et al.

VERIFIED [40] — the model fills one hole, the `update` function of five small model-view-update apps with 10 to 15 tests each; GPT-4 and StarCoder2-15B; 20 trials per configuration.

- Given to the model: the sketch; the expected type at the hole with its type definitions expanded transitively; up to ten function signatures from the typing context, ranked by relevance to that type; at most two rounds of syntax and type errors from the language server.
- In the paper's prose: with no static context GPT-4 produces no meaningful completion; type definitions are necessary; signatures on top of types multiply tests passed by about 3 in Hazel and 1.5 in TypeScript; error rounds by about 2 in Hazel and 1.2 in TypeScript. Static retrieval beat a vector-similarity baseline, which the authors say was disproportionately hurt by one confounding chunk.
- Stated limits: five programs of one kind; idealised baselines; signatures help only when the helpers exist.
- INFERRED: the low-resource language gained more from compiler feedback than the familiar one. That is TRAMA's position.

### 5.3 Examples next to signatures

- VERIFIED (abstract-level) [42]: retrieving documentation for four less common Python libraries (1,017 APIs) improved results by 83% to 220%; example code contributed more than descriptions or parameter lists.
- VERIFIED [44]: Anthropic reports 72% to 90% accuracy on complex parameter handling when one to five examples are attached to a tool definition (internal test), and advises them only where usage is not obvious, since they cost tokens.
- VERIFIED (abstract-level) [43]: against: models learned unfamiliar libraries from descriptions or implementations alone.
- VERIFIED [63]: Hoogle+ shows generated examples of each candidate's behaviour; in its user study they were the least-liked feature.
- VERIFIED [45]: rustdoc compiles and runs the examples in documentation so that they stay true.

### 5.4 Programs with holes as shared work

- VERIFIED (abstract-level) [46]: Parsel decomposes a task into function descriptions with tests and searches combinations of implementations: pass rates over 75% above direct sampling on competition-level APPS (2022 models).
- VERIFIED (abstract-level) [48]: agents that communicate only through artifacts (interface agreements, tests, code), with the harness checking implementations against the recorded interfaces, gained 28.2% in test pass rate and cut wall time by 16.5% against a team exchanging free-form messages.
- VERIFIED (abstract-level) [47]: against: on randomly drawn repository-construction tasks parallel subagents add about 1 to 5 points of hidden-test pass rate at up to 3.8× the cost. One sentence telling a single agent to probe the reference program first recovers most of their gain on hard tasks.
- VERIFIED [49]: Anthropic measures about 15× the tokens of a chat for a multi-agent system and says most coding tasks have fewer parallel parts than research.

---

## 6. Constrained decoding in 2025 and 2026

### 6.1 Type-constrained decoding

VERIFIED [50] — Mündler et al. (TypeScript subset; HumanEval 159 and MBPP 384 instances; six open-weight models from 2B to 34B):

- Syntax errors are about 6% of compile errors; the rest fail type checks.
- Compile errors fall by 74.8% and 56.0% with type constraints, against 9.0% and 4.8% with an idealised syntax-only constraint.
- Functional correctness rises by 3.5% (synthesis), 5.0% (translation) and 37.0% (repair), relative.
- Limits: it needs the next-token distribution, so a hosted API would have to build it in; a core subset of the language; a heuristic that can reject well-typed code; 39% to 52% more time per instance.

VERIFIED (abstract-level) [59]: a grammar mask alone removed 96.07% of Python and Go syntax errors.

### 6.2 What vendors offer for tool input (documentation read on 2026-12-14)

| Vendor | Mechanism | Limits stated | Tag |
|---|---|---|---|
| OpenAI | custom tools take raw text; a grammar in Lark or regex syntax constrains it | no lookaround, lazy quantifiers, terminal priorities or imports; greedy longest-match lexer; a grammar can be rejected as too complex, no threshold given; no parallel calls; under a strict grammar output can be valid and wrong, long or repetitive | VERIFIED [51][52] |
| Anthropic | `strict: true` compiles a tool's JSON Schema into a grammar; the pages name no other grammar format | no recursive schemas, numeric or length bounds; objects must be closed; a regex `pattern` subset; 20 strict tools, 24 optional and 16 union-typed parameters per request; 180 s compile timeout | VERIFIED [53] |
| Google Gemini | a JSON Schema subset for structured output; a `validated` function-calling mode | large or deeply nested schemas may be rejected; no grammar for text | VERIFIED [54] |
| llama.cpp | GBNF context-free grammars | some repetition patterns make sampling very slow | VERIFIED [55] |

- INFERRED: an MCP tool definition carries a JSON Schema and nothing else (annex B §3.5), and `code` travels as a JSON string. Only a host that calls one vendor's API directly can attach a grammar.
- VERIFIED (local file `spec/mcp/tools.json`, read against [53]): the five tools have 15 optional top-level parameters and no unions, inside the strict limits; `trama_put.base` is an open map, which strict mode does not accept.

### 6.3 Do constraints hurt or help

- VERIFIED [56]: Tam et al.: on reasoning tasks JSON mode and format instructions lowered accuracy (Last Letter, GPT-3.5 Turbo: 56.7 free text, 25.2 prompted JSON, 1.78 JSON mode); on classification JSON mode was level or better. Their explanation: the answer key came before the reasoning key. Answering freely and converting afterwards matched free text. No larger models, by their own limits.
- VERIFIED [57]: the rebuttal by Kurt, whose company builds structured-generation tools: the conditions used different prompts and an LLM as answer parser; re-run on Llama-3-8B, structured output scored 0.78 against 0.77, 0.77 against 0.73 and 0.44 against 0.41.
- VERIFIED [58]: CRANE: a grammar that admits only the final answer limits what a constant-depth model can compute; alternating free reasoning with constrained spans gained up to 10 points.
- VERIFIED (abstract-level) [60]: on models under 3B, hard schema decoding raised validity from 61.5% to 100% and lowered answer accuracy from 19.7% to 11.0%; wrong but valid outputs rose from 49.5% to 88.9%. The author's pattern: "Reason free, constrain late".
- VERIFIED (abstract-level) [61]: eleven open models: observed drops come mostly from non-equivalent prompts and formats, not from masking; constraints that remove invalid answers improve reliability.

### 6.4 Has anything changed since October 2026

VERIFIED (local clone, KEDO annex G §3.3): the sibling annex concluded, from [56] and [59], that the agent should write text freely and be validated, not constrained.

- Vendors: no dated change found. OpenAI's grammars date from August 2025 [51]; Anthropic and Google stay JSON-Schema-only in the pages read.
- Research: [61] (27 October 2026) weakens the claim that masking harms reasoning; [60] keeps it for small models; [50] shows that syntax is the small share of compile errors in a familiar language.
- INFERRED: the conclusion stands and its reasons move: portability, the small share of errors a grammar removes, and a second definition of the syntax. Harm to reasoning weighs less, because the code argument is emitted after the reasoning.

---

## 7. Type- and example-directed synthesis as a service

| System | Input | Scope and result | Ranking | Tag |
|---|---|---|---|---|
| SyPet (Java) | signature and tests | 30 of 30 tasks; straight-line code of 3 to 7 calls; geometric mean 2.33 s plus about 7 s of setup; one test usually enough | first candidate that passes the tests; about 61 candidates run on average | VERIFIED [64] |
| H+ / TYGAR (Haskell) | polymorphic type | 291 components; 43 of 44 queries within 60 s; median 1.4 s; a monomorphising baseline solved none | search order favours short terms; every argument must be used; an interesting result in the top five for 32 or 33 queries; 37% of all results judged interesting | VERIFIED [62] |
| Hoogle+ | type, tests or both | runs of 180 s; 30 users completed 44 of 60 tasks against 29 with Hoogle and GHCi | drops candidates that always crash, and those no generated input tells apart from an earlier one | VERIFIED [63] |
| Myth (ML subset) | type and examples | 41 of 43 under 1 s in a minimal context, 34 in a larger one with outliers of 22 s and 128 s; recursion needs trace-complete examples | smallest program first | VERIFIED [66] |
| λ² | examples | 41 tasks, median 0.43 s, 10-minute cap; without type-aware pruning over 60% time out | minimal cost under its cost model | VERIFIED [67] |
| Synquid | refinement types | recursive programs that provably meet the type, sorting and balanced trees included | — | VERIFIED (abstract-level) [65] |

- VERIFIED [63]: users' main complaint was slow synthesis with no sign of progress.
- VERIFIED [64][62]: stated limits: no loops or conditionals (SyPet); higher-order arguments only for selected components (H+); reachability in the underlying net is PSPACE-complete.
- VERIFIED [68]: on 609 SyGuS problems GPT-3.5 alone solved 49.8%, the best solver 68.1%, and model proposals followed by grammar-guided enumeration 80.1%.
- INFERRED: a hole that needs two to four calls from a few hundred components is answerable in a second to a minute when it needs no lambda. Pipelines need lambdas, the part these systems handle worst and models handle well. No study was found comparing a synthesizer with a 2026 frontier model on such holes.

---

## 8. Takeaways for TRAMA (INFERRED)

| Proposal | What the literature says | Verdict | Affects |
|---|---|---|---|
| (a) filled example laws | supports the mechanism; contradicts reading a filled value as evidence of correctness; silent on agents | adapt | ADR-0006, 0007, 0001 |
| (b) first example by the signature | supports, at a token cost | adapt | ADR-0007, TRAMA-03 §3.2 |
| (c) law strength by mutants | supports, with known traps | adapt | ADR-0006, TRAMA-03 §3.3, §4.2 |
| (d) sketches | supports saved holes; weak on parallel filling | adopt in part | ADR-0003, 0005, 0006 |
| (e) hole filling by search | supports a shallow version | adapt | ADR-0007 #8 |
| (f) published grammar | mixed | by-product only | ADR-0002, 0007 |
| (g) alternative spellings | silent | not researched | ADR-0002, 0003 |

### 8.1 (a) Example laws filled by evaluation

- For: five ecosystems use the mechanism (§1.1); the value comes from a deterministic executor, so the flakiness of §1.2 cannot occur; agents already print values instead of asserting them (§2.1); deriving a value by reasoning is not robust (§2.2); snapshot tests killed mutants other tests missed (§1.3).
- Against: a filled value is state-anchored. It records what the code does, bugs included (§1.4), and accepting a changed value is the documented blind update (16.7% of respondents in [9]).
- Writing the value on the first save is Jest's design; ppx_expect and insta stage it. If TRAMA writes first, the answer must echo the value, as it echoes derived signatures (ADR-0003 #6), and refuse values above a size cap.
- Keep the provenance in the canonical text, as a derived mark like `try`: the graph is rebuilt from text (ADR-0001), so a fact held only on a node is lost. Count filled laws apart (`laws 4/4, 1 filled`).
- Accept through a fix handle that shows the old and the new value and is never `safe`. Restrict the form to a parameterless law, `expr == ?` with `expr` pure.

### 8.2 (b) The first example next to a signature

- For: example code was the most useful part of retrieved documentation [42]; examples on tool definitions took one internal measure from 72% to 90% [44]; a parameterless law is re-checked on every change, the property rustdoc buys by running its examples.
- Against: demonstrations were not needed in [43]; generated examples were the least-liked feature of Hoogle+; answer length dominates cost (annex A §1.5).
- "First" in canonical order can be the empty case (`top([], 3) == []`), which teaches nothing, or a long filled literal. Choose by a fixed rule (the shortest example that calls the function with non-empty literals, under a token cap), omit the line otherwise, and measure with it on and off.

### 8.3 (c) Law strength from a fixed set of mutants

- For: a handful of surviving mutants on changed lines is actionable once uninteresting ones are suppressed (82% in [25]); property tests find most mutants within 20 inputs [29]; agent-written tests have weak oracles in 80.2% of patches [12]. TRAMA has what makes it cheap: no build per mutant, a deterministic executor in which a looping mutant dies by step budget, and hashes that key results and see every dependency.
- Against: equivalence is undecidable, and each equivalent survivor asks for impossible work; without suppression most mutants are noise (15% useful at Google's start); encouraging tests moved cost and not success in [13]; scores mislead when the code may be wrong [22]; a list after `all laws pass` invites the polishing loop that line exists to stop (annex A §3.3).
- The proposed diagnostic, a law that no mutant breaks, is the right first report: it is bounded work (fix or delete the law) and close to what FitSpec conjectures; a surviving mutant is open-ended. Make it a warning: every mutant in the fixed set may be equivalent for that law.
- At most one mutant per line and three reported; discard mutants whose elaborated hash equals the original; report no score; count kills by filled examples apart, since a filled value kills any mutant that changes that one output. Decide "on every save" against "on request" by measured cost per solved task.

### 8.4 (d) Sketches

- For: Hazel runs around holes and tracks each hole's closure, which is the proposed run-time report; GHC defers holes to run time; coordination through checked interfaces [48] is what the graph gives (signatures as commitments, laws as tests, `base` as the guard between writers); tests supplied before the code raise pass rates [21].
- Against: parallel subagents gained 1 to 5 points at up to 3.8× the cost [47], and TRAMA's first priority is cost per solved task. Listing open holes is cheap; who fills them, and how many agents, is the host's choice (TRAMA-00).
- Specific to TRAMA: return type and effect row are derived from the body (ADR-0003). A body with a hole has no derivable effects, so its callers' rows and the policy check before a run (ADR-0005) are undefined. A definition with holes should save only with its return type and effect row written; they become bounds the filling must meet (T3010, T4001).
- Show `holes n` on every signature line; a law that reaches a hole reports `pending`, not `failed`; `all laws pass` is not printed while a dependency is open.

### 8.5 (e) Filling a hole by search

- For: seconds for straight-line compositions of 3 to 7 calls over hundreds of components; tests discriminate well (one test, about 61 candidates run, in SyPet).
- Against: 37% of type-correct results were judged interesting in H+; naive search fails on polymorphism, and TRAMA has implicit generics; lambdas are out of reach; a law ranks only if it exists before the hole is filled and does not discard its inputs; slow answers with no progress were the main complaint.
- Smallest version: fits of depth 1 or 2 (a function applied to new holes, as GHC's refinement fits) and two-stage chains; every argument used; candidates with equal results on law inputs merged; ranked by laws passed, then size; a fixed step budget; the same cap of six. Lambdas stay `?`.

### 8.6 (f) The grammar in constrained-decoding formats

- For: one vendor accepts a grammar for raw tool input and open runtimes accept GBNF; a mask removes almost all syntax errors [59]; a language absent from training will make more of them than TypeScript does; [61] weakens the fear that masking harms reasoning.
- Against: not reachable through MCP and not offered by two of three vendors (§6.2); syntax was 6% of compile errors in [50], and a grammar sees no name or type; a mask can turn a visible error with a fix into a valid program that means something else ([51], [60]), and it hides the per-construct error counts that ADR-0002 uses to remove constructs.
- The artefact has its own risk: the accepted Lark dialect has no terminal priorities and a greedy lexer, while TRAMA's line continuation depends on context (ADR-0002 #2). A hand-written grammar becomes a second definition of the syntax. Generate it from the tables behind `trama://reference`, check it against every example, and try it as one arm of the evaluation.
- Independent and free: make the JSON envelope strict-compatible by turning `trama_put.base` into a list of `{name, hash}` pairs.

### 8.7 (g) Alternative spellings, canonicalised

- No source fetched measures a tolerant reader. Adjacent evidence: compiler feedback mattered about twice as much in the low-resource language as in the familiar one [40], and repeated compile failures are a measured process cost (annex A §3.3). Both favour absorbing a predictable misspelling over spending a round trip on it.
- The caution is already in ADR-0002: syntax that looks familiar and behaves differently produces silent errors. Accept only spellings with exactly the canonical meaning, name each one in the answer, and count them in the evaluation, so that a common alias becomes a candidate for the canonical form.
- (f) and (g) pull apart: a mask built from the canonical grammar forbids the aliases, and a reader that absorbs them removes much of what the mask would prevent.

### 8.8 Across the proposals

1. Let the tool compute what is exact and small: a value, a type, a fit, a kill count. In every surveyed system the failure is acceptance that costs less than review.
2. Keep what the author stated apart from what the tool observed, in the text and in every count.
3. Each addition lengthens answers and can reopen a finished change. Gate (b), (c) and (e) on cost per solved task.
4. Generators before guidance: at 100 inputs and budgets of milliseconds to seconds, target or coverage guidance does not pay (§4); constructing valid inputs does. Report what was generated, not only the discard rate (ADR-0006 #5).
5. `all laws pass` certifies the laws. §2.3 measures the distance between a passing suite and a correct change.

## Not verified

- [40]: the per-configuration percentages are in figures the reader could not read; only the ratios stated in prose are reported.
- [11]: whether its counts are tests or suites. [21]: the column assignment of its table. [62]: 32 (body) or 33 (abstract) queries. [15]: whether "20% to 24%" is relative or in points.
- Abstract-level entries carry no more than their abstracts.
- Venues that the pages read do not state are left out of Sources. The dates on which vendor documentation changed are unknown.
- Not fetched: DeMillo, Lipton and Sayward (1978); the original targeted property-based testing paper; QuickCheck's default discard ratio.
- Not found: a study of expect or snapshot tests used by LLM agents; a measurement of mutation feedback against cost per solved task in an agent loop; a comparison of type-directed synthesis with a 2026 frontier model; a study of grammar-constrained input for a language absent from training.
- Proposal (g) was not researched. What each MCP client does with `strict` was not checked.

## Sources (primary, fetched this session)

Authors, year, title and venue or publisher are given as the page read states them. Documentation pages name no author and carry no date unless noted. "arXiv" alone means the page names no venue.

**Expect and snapshot tests**

1. Yaron Minsky (2015). Testing with expectations. Jane Street Blog. https://blog.janestreet.com/testing-with-expectations/
2. James Somers (2023). The joy of expect tests. Jane Street Blog. https://blog.janestreet.com/the-joy-of-expect-tests/
3. ppx_expect, README. Jane Street, GitHub. https://github.com/janestreet/ppx_expect
4. Snapshot Testing. Jest documentation. https://jestjs.io/docs/snapshot-testing
5. insta documentation, Quickstart and Advanced (the site credits Armin Ronacher as creator). https://insta.rs/docs/quickstart/ ; https://insta.rs/docs/advanced/
6. `src/cmd/gofmt/gofmt_test.go`. Go source tree. https://go.dev/src/cmd/gofmt/gofmt_test.go
7. UI tests. Rust Compiler Development Guide. https://rustc-dev-guide.rust-lang.org/tests/ui.html
8. Victor Pezzi Gazzinelli Cruz (2024). Understanding Snapshot Testing in Practice. Master's dissertation, Universidade Federal de Minas Gerais. https://homepages.dcc.ufmg.br/~mtov/diss/2024-victor.pdf
9. Shun Fujita, Satoru Tomizawa, Yutaro Kashiwa, Bin Lin, Hajimu Iida (2026). On the Effectiveness of Snapshot Testing: An Empirical Study. arXiv. https://arxiv.org/abs/2610.29549 ; https://arxiv.org/pdf/2610.29549
10. Arquimedes Canedo (2026). Oracles That Cannot Fail: Anchoring and the Expectation That Moves With the Fault. arXiv. https://arxiv.org/abs/2608.17214

**Tests written by models**

11. Noble Saji Mathews, Meiyappan Nagappan (2024). Design choices made by LLM-based test generators prevent them from finding bugs. arXiv. https://arxiv.org/html/2412.14137v1
12. Dipayan Banik, Kowshik Chowdhury, Shazibul Islam Shamim (2026). All Smoke, No Alarm: Oracle Signals in Agent-Authored Test Code. arXiv. https://arxiv.org/html/2606.18168v1
13. Zhi Chen, Zhensu Sun, Yuling Shi, Chao Peng, Xiaodong Gu, David Lo, Lingxiao Jiang (2026). Rethinking the Value of Agent-Generated Tests for LLM-Based Software Engineering Agents. arXiv. https://arxiv.org/abs/2602.07900
14. Alex Gu, Baptiste Rozière, Hugh Leather, Armando Solar-Lezama, Gabriel Synnaeve, Sida I. Wang (2024). CRUXEval: A Benchmark for Code Reasoning, Understanding and Execution. arXiv. https://arxiv.org/abs/2401.03065
15. Claudio Spiess, Prem Devanbu, Earl T. Barr (2026). How Robustly do LLMs Understand Execution Semantics? arXiv. https://arxiv.org/abs/2604.16320
16. Reem Aleithan, Haoran Xue, Mohammad Mahdi Mohajer, Elijah Nnorom, Gias Uddin, Song Wang (2024). SWE-Bench+: Enhanced Coding Benchmark for LLMs. arXiv. https://arxiv.org/abs/2410.06992v2
17. Boxi Yu, Yuxuan Zhu, Pinjia He, Daniel Kang (2025). UTBoost: Rigorous Evaluation of Coding Agents on SWE-Bench. arXiv. https://arxiv.org/abs/2506.09289
18. You Wang, Michael Pradel, Zhongxin Liu (2025). Are "Solved Issues" in SWE-bench Really Solved Correctly? An Empirical Study. arXiv. https://arxiv.org/abs/2503.15223
19. OpenAI, no individual author (2026). Why we no longer evaluate SWE-bench Verified. openai.com. https://openai.com/index/why-we-no-longer-evaluate-swe-bench-verified/
20. Parker Whitfill, Cheryl Wu, Joel Becker, Nate Rush (2026). Many SWE-bench-Passing PRs Would Not Be Merged into Main. METR Notes. https://metr.org/notes/2026-03-10-many-swe-bench-passing-prs-would-not-be-merged-into-main/
21. Noble Saji Mathews, Meiyappan Nagappan (2024). Test-Driven Development for Code Generation. arXiv; the page lists it for the 39th IEEE/ACM International Conference on Automated Software Engineering. https://arxiv.org/html/2402.13521v2
22. Junda Zhao, Shurui Zhou, Eldan Cohen (2026). Do Coverage and Mutation Scores of LLM-Generated Test Suites Correlate with Their Effectiveness? (Replicability Study). arXiv. https://arxiv.org/abs/2607.22880

**Mutation testing**

23. Mike Papadakis, Marinos Kintis, Jie Zhang, Yue Jia, Yves Le Traon, Mark Harman (preprint dated 2017). Mutation Testing Advances: An Analysis and Survey. A chapter, as the copy describes itself. https://mutationtesting.uni.lu/survey.pdf
24. Mike Papadakis, Yue Jia, Mark Harman, Yves Le Traon (2014 on the copy read; venue not stated). Trivial Compiler Equivalence: A Large Scale Empirical Study of a Simple, Fast and Effective Equivalent Mutant Detection Technique. https://orbilu.uni.lu/bitstream/10993/20289/1/ICSE15.pdf
25. Goran Petrović, Marko Ivanković, Gordon Fraser, René Just (2021). Practical Mutation Testing at Scale. arXiv 2102.11378; full text read at https://homes.cs.washington.edu/~rjust/publ/practical_mutation_testing_tse_2021.pdf
26. Goran Petrović, Marko Ivanković, Gordon Fraser, René Just (2021). Does mutation testing improve testing practices? arXiv. https://arxiv.org/abs/2103.07189
27. Christopher Foster, Abhishek Gulati, Mark Harman, Inna Harper, Ke Mao, Jillian Ritchey, Hervé Robert, Shubho Sengupta (2025). Mutation-Guided LLM-based Test Generation at Meta. arXiv; submitted to the FSE 2025 Industry Track. https://arxiv.org/abs/2501.12862
28. Rudy Braquehais, Colin Runciman (2016). FitSpec: Refining Property Sets for Functional Testing. 9th International Symposium on Haskell, ACM. https://eprints.whiterose.ac.uk/118200/1/FitSpec.pdf
29. Savitha Ravi, Michael Coblenz (2025). An Empirical Evaluation of Property-Based Testing in Python. SPLASH 2025, OOPSLA track. https://2025.splashcon.org/details/OOPSLA/102
30. Performance. cargo-mutants documentation. https://mutants.rs/performance.html
31. Java mutation testing systems. pitest.org. https://pitest.org/java_mutation_testing_systems/

**Property-based testing**

32. Leonidas Lampropoulos, Michael Hicks, Benjamin C. Pierce (2019). Coverage Guided, Property Based Testing. Proc. ACM Program. Lang. 3, OOPSLA, Article 181. https://www.cs.umd.edu/~mwh/papers/fuzzchick.pdf
33. Andreas Löscher, Konstantinos Sagonas (year and venue not stated on the copy read). Automating Targeted Property-Based Testing. https://proper-testing.github.io/papers/icst2018@ICST-18.pdf
34. API Reference. Hypothesis documentation. https://hypothesis.readthedocs.io/en/latest/reference/api.html
35. Test.QuickCheck. QuickCheck documentation, Hackage. https://hackage.haskell.org/package/QuickCheck/docs/Test-QuickCheck.html
36. `test_runner::Config`. proptest documentation, docs.rs. https://docs.rs/proptest/latest/proptest/test_runner/struct.Config.html
37. Harrison Goldstein, Joseph W. Cutler, Daniel Dickstein, Benjamin C. Pierce, Andrew Head (2024). Property-Based Testing in Practice. ICSE 2024. https://cis.upenn.edu/~bcpierce/papers/icse24-pbt-in-practice
38. Jessica Shi, Alperen Keles, Harrison Goldstein, Benjamin C. Pierce, Leonidas Lampropoulos (2023). Etna: An Evaluation Platform for Property-Based Testing (Experience Report). ICFP 2023. https://lemonidas.github.io/pdf/ETNA.pdf

**Holes, examples and sketches**

39. Cyrus Omar, Ian Voysey, Ravi Chugh, Matthew A. Hammer (2018). Live Functional Programming with Typed Holes. arXiv. https://arxiv.org/abs/1805.00155
40. Andrew Blinn, Xiang Li, June Hyung Kim, Cyrus Omar (2024). Statically Contextualizing Large Language Models with Typed Holes. Proc. ACM Program. Lang. 8, OOPSLA2, Article 288. https://arxiv.org/html/2409.00921
41. Typed Holes. GHC User's Guide. https://downloads.haskell.org/ghc/latest/docs/users_guide/exts/typed_holes.html
42. Jingyi Chen, Songqiang Chen, Jialun Cao, Jiasi Shen, Shing-Chi Cheung (2025). When LLMs Meet API Documentation: Can Retrieval Augmentation Aid Code Generation Just as It Helps Developers? arXiv. https://arxiv.org/abs/2503.15231
43. Arkil Patel, Siva Reddy, Dzmitry Bahdanau, Pradeep Dasigi (2023). Evaluating In-Context Learning of Libraries for Code Generation. arXiv. https://arxiv.org/abs/2311.09635
44. Anthropic, authors not read (2025). Introducing advanced tool use on the Claude Developer Platform. Anthropic Engineering. https://anthropic.com/engineering/advanced-tool-use
45. Documentation tests. The rustdoc book. https://doc.rust-lang.org/rustdoc/write-documentation/documentation-tests.html
46. Eric Zelikman, Qian Huang, Gabriel Poesia, Noah D. Goodman, Nick Haber (2022). Parsel: Algorithmic Reasoning with Language Models by Composing Decompositions. arXiv. https://arxiv.org/abs/2212.10561v3
47. Zhiheng Lyu, Chengyu Yin, Lingming Zhang (2026). When Are Parallel Subagents Effective for Coding? An Empirical Study on Repository Construction. arXiv. https://arxiv.org/abs/2611.33893
48. Jiaqi Xue, Yanjun Wang, Xiangci Li, Lingbo Mo, Aritra Sengupta, Shweta Garg, Murali Krishna Ramanathan, Myeongsoo Kim (2026). AECP: Artifact-Exclusive Communication Protocol for Multi-Agent Code Generation. arXiv. https://arxiv.org/abs/2610.06481
49. Jeremy Hadfield, Barry Zhang, Kenneth Lien, Florian Scholz, Jeremy Fox, Daniel Ford (2025). How we built our multi-agent research system. Anthropic Engineering. https://www.anthropic.com/engineering/multi-agent-research-system

**Constrained decoding**

50. Niels Mündler, Jingxuan He, Hao Wang, Koushik Sen, Dawn Song, Martin Vechev (2025). Type-Constrained Code Generation with Language Models. arXiv. https://arxiv.org/abs/2504.09246 ; https://arxiv.org/pdf/2504.09246
51. Mandeep Singh (OpenAI) (2025). GPT-5 New Params and Tools. OpenAI Cookbook. https://developers.openai.com/cookbook/examples/gpt-5/gpt-5_new_params_and_tools
52. Function calling. OpenAI API documentation. https://developers.openai.com/api/docs/guides/function-calling
53. Structured outputs; Strict tool use. Claude API documentation. https://platform.claude.com/docs/en/build-with-claude/structured-outputs.md ; https://platform.claude.com/docs/en/agents-and-tools/tool-use/strict-tool-use.md
54. Structured outputs (updated 2026-05-18); Function calling. Gemini API documentation. https://ai.google.dev/gemini-api/docs/structured-output ; https://ai.google.dev/gemini-api/docs/function-calling
55. `grammars/README.md`. llama.cpp, GitHub. https://github.com/ggml-org/llama.cpp/blob/master/grammars/README.md
56. Zhi Rui Tam, Cheng-Kuang Wu, Yi-Lin Tsai, Chieh-Yen Lin, Hung-yi Lee, Yun-Nung Chen (2024). Let Me Speak Freely? A Study on the Impact of Format Restrictions on Performance of Large Language Models. arXiv. https://arxiv.org/html/2408.02442v3
57. Will Kurt (undated). Say What You Mean: A Response to 'Let Me Speak Freely'. .txt blog. https://blog.dottxt.ai/say-what-you-mean.html
58. Debangshu Banerjee, Tarun Suresh, Shubham Ugare, Sasa Misailovic, Gagandeep Singh (2025). CRANE: Reasoning with constrained LLM generation. arXiv; marked as under review at ICML. https://arxiv.org/html/2502.09061v2
59. Shubham Ugare, Tarun Suresh, Hangoo Kang, Sasa Misailovic, Gagandeep Singh (2024). SynCode: LLM Generation with Grammar Augmentation. arXiv. https://arxiv.org/abs/2403.01632
60. Jaideep Ray (2026). The Constraint Tax: Measuring Validity-Correctness Tradeoffs in Structured Outputs for Small Language Models. arXiv. https://arxiv.org/abs/2605.26128
61. Ngoc Trinh Hung Nguyen, Alonso Silva, Armen Aghasaryan, Mehwish Alam (2026). Constrained Decoding: Harmful or Beneficial? Revisiting Its Impact on LLM Performance. arXiv. https://arxiv.org/abs/2610.35328

**Synthesis**

62. Zheng Guo, Michael James, David Justo, Jiaxiao Zhou, Ziteng Wang, Ranjit Jhala, Nadia Polikarpova (2019). Program Synthesis by Type-Guided Abstraction Refinement. arXiv. https://arxiv.org/abs/1911.04091 ; https://arxiv.org/pdf/1911.04091
63. Michael B. James, Zheng Guo, Ziteng Wang, Shivani Doshi, Hila Peleg, Ranjit Jhala, Nadia Polikarpova (2020). Digging for Fold: Synthesis-Aided API Discovery for Haskell. Proc. ACM Program. Lang. 4, OOPSLA, Article 205. https://par.nsf.gov/servlets/purl/10217590
64. Yu Feng, Ruben Martins, Yuepeng Wang, Isil Dillig, Thomas W. Reps (year and venue not stated on the copy read). Component-Based Synthesis for Complex APIs. https://www.cs.utexas.edu/~isil/sypet-popl17.pdf
65. Nadia Polikarpova, Ivan Kuraj, Armando Solar-Lezama (2015). Program Synthesis from Polymorphic Refinement Types. arXiv. https://arxiv.org/abs/1510.08419
66. Peter-Michael Osera, Steve Zdancewic (2015). Type-and-Example-Directed Program Synthesis. Preprint marked as to appear in PLDI 2015. https://scispace.com/pdf/type-and-example-directed-program-synthesis-26kws69m0k.pdf
67. John K. Feser, Swarat Chaudhuri, Isil Dillig (2015). Synthesizing Data Structure Transformations from Input-Output Examples. PLDI '15. https://www.cs.utexas.edu/~swarat/pubs/pldi15.pdf
68. Yixuan Li, Julian Parsert, Elizabeth Polgreen (date not stated on the page read). Guiding Enumerative Program Synthesis with Large Language Models. arXiv. https://arxiv.org/abs/2403.03997v2
