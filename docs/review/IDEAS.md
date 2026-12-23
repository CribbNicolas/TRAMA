# Ideas raised in review

Every idea that a review round produced, whether or not it was taken, so that none is lost. The reviewers are blind: this folder is left out of the copy they receive.

- **Where from**: round and reviewer, as `R3-J2` (round 3, judge 2) or `R2-DA` (devil's advocate). `C` is the creator.
- **Status**: *applied* (it is in the texts, with the place), *open* (listed as an undecided question, with the place), *candidate* (written down as a proposal nobody has decided), *parked* (belongs to a host, outside this repository), *not taken* (with the reason), *new* (from a round that is still being triaged).
- Prior work named by a reviewer is repeated here as the reviewer gave it. It has not been read at its source unless an annex cites it.

## 1. Direction set by the creator

| Idea | From | Status |
|---|---|---|
| Three pillars: less model time (thinking and writing; translation does not count), significantly fewer tokens in and out, resulting code of a high standard | C | applied: TRAMA-00 |
| Lean on what models improve at, compensate what they do not; stay a language | C | applied: TRAMA-00, annex I |
| Choose by fit, never by habit or convenience | C | applied: review brief; ADR-0008 |
| Stopping means reviewing the foundations; no complexity ahead of results | C | applied: docs/eval, TRAMA-00 |
| TRAMA must stand without the creator's earlier language | C | applied |
| What leads is the cost of the correction loop: failures that are fast and cheap, error output built for the model, little to read between iterations; performance later | C | applied: TRAMA-00 |
| A code-first tool surface that ships with the language: the model writes a short piece of code to find, read and change definitions, in place of reading files | C | accepted in direction: ADR-0020; the design is open |
| Single-letter keywords `L`, `V`, `C` for `let`, `var`, `const` | C | measured: no saving in three tokenizers; `let` and `var` for the first implementation |
| Several yardsticks: an easy language, a hard one, the two most popular others, C for speed; start with two | C | applied: docs/eval |
| One frontier model first, since today's frontier is next year's floor; coarse tests before extensive ones | C | applied: TRAMA-00, docs/eval |
| The language is the source of truth of a repository, with no engine, translated by a command to a target the developer chooses; not tied to Rust | C | applied: TRAMA-00, ADR-0018 |
| No language is the model for the syntax: a merge of the best spelling of each construct across all languages, for the cheapest input | C | applied as a method: TRAMA-00 rule 4, docs/eval; first table in SPELLINGS.md; the choices are still to make |

## 2. Syntax

| Idea | From | Status |
|---|---|---|
| `let x = …` for immutable bindings; bare `name = expr` looks like Python and means the opposite | R1-J1 | applied: decided by the creator; TRAMA-01 §6 (T-012) |
| `type T = Int \| Str` parses as a sum of two new variants named `Int` and `Str`, where TypeScript and Python read a union: a variant named like a visible type is an error that says TRAMA has no unions and shows `\| AnInt(Int) \| AStr(Str)` | T-013 | applied: T2014, with the fix that writes the sum (T-005) |
| Accept `x.f(a)` as `f(x, a)`; keep `\|>` only if the census shows equal validity | R4-J2 | applied: decided by the creator, `x.f(a)` is the field called or `f(x, a)`; TRAMA-02 §2 (T-012). `\|>` stays until the census |
| Hold every decided row of the grammar by a case both parsers must give, code and position (`tools/grammar_cases.py`), and compare codes and the limit of nesting in `check_parser.py` | T-013 | applied (T-013) |
| Allow U+200C and U+200D raw in a string, for Persian and several Indic scripts and for emoji sequences; the rule by category refuses them today, a known cost (TRAMA-01 §12, item 15) | T-013, row 10 | open, until a real program needs it; only Cf may be loosened |
| Refutable bindings: `if`/`while Pattern = expr`, and `expr else fallback` on `Option` (22 tokens become 10 in the reviewer's count) | R4-J2 | open: TRAMA-01 §12 item 22, chosen by measurement in T-011. Decided meanwhile by the creator: `let` takes only a pattern that always matches (T3012) |
| Several patterns in one arm (`A \| B =>`); `return`, `break`, `continue` as the body of an arm | R2-J1, R4-J2 | open: TRAMA-01 §12 item 16 |
| A `for`, an arm or a lambda that binds a name already visible: TRAMA-02 §3 makes only `let` (or `var`) on a visible name T2004, while TRAMA-01 §12 item 3 says binding again is "forbidden inside a function". The pass over names follows the first and lets those three shadow; both readings are in its cases | T-005 | open, for the creator |
| A quoted string inside an interpolation; keep bare `{expr}` unless over a tenth of census strings hold literal braces | R2-J1 | open: TRAMA-01 §12 item 16 |
| Borrow each construct together with its nearest satellites, or reject those by name: every first-attempt failure completed the language a construct came from | R2-J1 | candidate: a rule for ADR-0002 |
| `//` is also Python's floor division: change the comment lexeme or make it an error | R3-DA | open: TRAMA-01 §12 item 17; probe `c-01` |
| Type ascription, typed lambda parameters, `where` as input, raw and multi-line strings, `fail` precedence, named arguments on tool calls | R1-J1 | open: TRAMA-01 §12 items 11 to 15 |
| Drop the whole-argument form of the leading `.`; or drop the leading-dot lambda altogether | R1-J1, R4-J3 | open |
| Structural records for results, `(title: i.title, n: n)`, printed as a table | R2-J1 | candidate |
| A field hole, `issue.?`, that lists fields and types | R2-J1 | candidate |
| A checked subset of Python, TypeScript or Swift as the input form | R1-DA, R1-J2, R2-DA, R3-J1 | not taken: on a shared meaning a subset is a dialect that runs and differs (ADR-0018, alternatives). Swift's meanings are the closest and it is a candidate target (ADR-0008) |
| Stop tuning lexemes by token count (TRAMA-01 §12 items 8 to 10; ADR-0015 decision 6) | R3-J4, R4-J3 | open; TRAMA-00 rule 2 already says it is the smallest term |
| A grammar mask for constrained decoding (ADR-0015 decision 8) should go | R1-J2, R4-J3 | open |

## 3. Types, effects and failures

| Idea | From | Status |
|---|---|---|
| A row may name a function-typed parameter (`! {f}`) | R1-J1, R1-J4 | applied: TRAMA-02 §4.1 |
| Bidirectional inference with variables scoped to one body; literal defaults; no generalisation of local lambdas | R2-J2 | applied: TRAMA-02 §3 |
| An author's bound has its own spelling (`! only {…}`), so that a text never depends on its previous version | R2-J2 | applied in TRAMA-02; the word is not in the grammar yet |
| A `..` rest in the row of a parameter; function types carry rows; row inclusion | R2-J2 | applied: TRAMA-02 §4.1 |
| `catch` over several failure types; a closed list of places for `try` | R2-J2 | applied: TRAMA-02 §4.2; the list of places for `try` went when the creator removed the mark (T-012) |
| Effect of a function handed on to a function that was itself passed | R3-J1 | applied: TRAMA-02 §4.1 |
| Function parameters that cannot be stored or returned, as Effekt does, which removes that case | R3-J1 | open: TRAMA-01 §12 item 19 |
| Failures as inferred open sums: the row holds constructors and a partial `catch` shrinks it (Zig's error sets, Roc's tags, OCaml's polymorphic variants) | R1-J1, R2-J2 | applied as a decision, with the row on inferred tags of §14: TRAMA-00; the texts wait for T-019 |
| A form that turns a failure into a value | R1-J1 | open: TRAMA-01 §12 |
| Require `->` on named definitions: a derived return type frozen as the author's claim only echoes the body | R4-J3 | applied: decided by the creator; TRAMA-01 §4, T1016 (T-012) |
| Compare a required return type with an optional one, once the checker exists: attempts until a correct program, and tokens read per change. Before the checker the comparison sees only the cost | C | candidate: stage 1 (TRAMA-01 §12 item 23) |
| Predicates on parameters and fields (`n: Nat where n <= len(xs)`), checked by generated inputs and at run time, written so a solver could discharge them later | R4-J3 | candidate |
| Numbers: IEEE comparison for operators and a total order only inside `sort`, `min`, `max` and keys, with `is_nan`; `%` on `Nat` only, `rem` and `mod` named for `Int`; specify `round`, conversions and text indexes | R4-J3 | applied for comparison and `is_nan` (TRAMA-02 §3); applied for the remainder, decided by the creator: `%` an error on `Int` and kept on `Nat`, `rem` and `mod` in the prelude (T-004); `round`, conversions and text indexes open (TRAMA-02 §3) |
| Give integer `/` and `%` on `Int` a row each in TRAMA-03 §4.2 before the checker raises them: today both are decided errors with no code, and the fix names `div`, `floor_div`, `rem` or `mod` | T-004, the creator's answer on `%` | open, for the checker |
| State the unstated rules a first attempt hits: `len` on text and maps, the type of `range`, rebinding after a block, empty collections, generic constructors, units of text indexes | R4-J2 | applied: TRAMA-02 §3; the units of text indexes are open there |
| A local that shadows a namespace it calls is an error for every namespace, not only tools | R4-J2 | applied: TRAMA-02 §3 |
| Reject polymorphic recursion and non-regular types; "iterable" is not a constraint | R2-J2 | applied |
| Cut `implies` outside laws; cut fixed-size numbers until native code | R1-J1, R2-J2 | open. R4-J2 argues the opposite for stage 1: `U8`, `Bytes` and `Char` are needed to judge speed |
| Text that will be interpreted has its own type and escapes on interpolation; needs a constructor private to its namespace | annex I §4.1, R4-J3 | candidate |
| Effects indexed by their constant target (`github.read("acme/web")`) | R1-J3 | parked with ADR-0009 |
| `reveal` as an effect | R2-J4 | parked with ADR-0009 |

## 4. Values and performance

| Idea | From | Status |
|---|---|---|
| Mutable value semantics: `var` parameters that are exclusive and never stored; `path.f(args)` on a `var` updates in place; `m[k] = v` on maps. Fewer tokens and no copy by construction (Hylo, Swift) | R4-J2; set aside by R1-J1 | candidate: ADR-0019 (proposed); TRAMA-01 §12 item 20 |
| Accept mutation where a uniqueness rule shows it cannot be observed | R2-DA | candidate; superseded if the line above is taken |
| Report the copies a definition makes when it is saved (`copy 5:3 xs, read again at 7:9`), from a conservative uniqueness analysis (Koka's `fip`, Hylo, Lean) | R1-J1, R4-J2 | candidate |
| Purity reflection instead of directives: a library combinator takes the parallel path when its argument is pure and total (Flix) | R1-J1 | candidate, for stage 4 |
| Complexity as a contract: the reference states that `sort_by \|> take(k)` is O(n log k) and that an insertion moves in place | R4-J2 | candidate |
| Lower relational pipelines to an existing columnar engine's plan format (Substrait, Ibis, LINQ) | R2-DA | candidate, for stage 4 |
| Steps must bound work: count each element read or written | R2-J2 | applied: TRAMA-02 §4.5 |
| Plans leave v0.1; a plan cannot be enforced by an executor that applies nothing | R1-J1, R1-J4, R1-DA | applied: stage 4 |
| The 1.25 limit on translated code is unfalsifiable if a miss is blamed on the translator: allow two translator iterations, then judge the semantics | R4-J2 | applied: docs/eval, what a result decides |

## 5. Laws and tests

| Idea | From | Status |
|---|---|---|
| Inputs from a sequence of choices; seed from the law's own term; small domains enumerated | R1-J1, R1-J4 | applied: TRAMA-02 §6 |
| Generation deterministic per implementation, not identical across them; the corpus stores inputs | R2-J2 | applied |
| A counterexample is committed next to its law; a law known to fail is marked; an unmarked failing law fails the check | R3-J3 | applied in TRAMA-02 §6; spellings open (TRAMA-01 §12 item 18) |
| When one call changes a law and the code it covers: say so as a fact, run the old law on the new body, report a replacement that kills fewer mutants as weakened | R3-J3, R4-J3 | applied: TRAMA-02 §6 |
| A law that cannot fail is an error, limited to what is static: no reference to a user definition, both sides the same term, a constant body | annex I §4.2, R4-J3 | candidate |
| Answers of tools as generated inputs, so scripts get laws without doubles | R2-J2 | candidate, with scripts |
| Laws in a baseline arm as plain annotated functions, to separate the notation from the tooling | R3-DA | candidate for docs/eval |
| Keep laws total and pure so that proof stays possible later; verification is the checkable skill that improves fastest | R4-J3 | candidate |

## 6. Prelude and library

| Idea | From | Status |
|---|---|---|
| A provisional prelude with signatures in the reference | R2-J1 | applied: TRAMA-02 §3, the skill |
| About eighty names, not a small prelude; add `search`, `insert_at`, `remove_at`, `pop`, map `remove`/`keys`/`values`, `counts`, `split_once`, character classes, variadic `min`/`max`, `range(n)`, `to_nat`/`to_int` | R4-J2 | open: listed in TRAMA-02 §3 as waiting for the census |
| Mine the prelude from what the baseline arms call on the census tasks | R4-J2 | applied: docs/eval, the census |
| Prelude aliases chosen by vote: the census winner is canonical and runners-up are accepted and erased by the formatter | R2-J1 | candidate, within ADR-0015 |
| Rank an unknown name by the type of the call, not by spelling | R2-J1 | candidate |
| Editions: a manifest with language, prelude, formatter and step versions, since every prelude addition is a breaking change | R3-J3 | candidate |
| `spec/cases/cases.trama` calls `floor`, `ceil`, `trunc` and `is_fail`, which the prelude does not have (T-004): the prelude takes them or the cases change. `tools/check_names.py` expects their T2002 and nothing else | T-005 | open, for the creator |
| The types of the language (`Int`, `Str`, `Option`) cannot be defined again, as a name of the prelude cannot (T2013): TRAMA-02 §2 names the prelude only, and §3 gives the types the same standing | T-005 | applied as a reading; open, for the creator |

## 7. Tools and answers

| Idea | From | Status |
|---|---|---|
| The reference and diagnostic texts served through the tool; a draft handle on a failed save | R1-J2 | applied: TRAMA-03 |
| Safe fixes applied in the same call, and the answer names each rewrite | R2-J1, R3-J4, annex I §4.3 | candidate |
| Every diagnostic at once, with a cap and without cascades | annex I §4.3, R4-J3 | candidate |
| A diagnostic for a foreign form carries the forty tokens of reference for that construct | R1-J2 | candidate, within ADR-0015 |
| Include the one follow-up an answer predicts (the trace of a failed law, the broken caller's line), under a fixed size | R1-J2 | candidate |
| Stage 1 serves one tool, with the reference in its description: a round trip costs more than keeping it loaded | R3-J4 | applied: TRAMA-03 §1 |
| Files and a command line first for coding agents; MCP for sandboxed scripts | R1-DA, R1-J2 | applied in part: stage 1 has both a command line and one tool |
| A cost ledger per diagnostic code: the turns it caused times their price | R3-J4 | applied: docs/eval measures |
| Retire an accepted spelling or a reference line when two generations of models no longer need it | R4-J3 | applied: docs/eval, the census |
| Spend the room of the reference on semantic traps, not on fewer rules | R4-J3 | candidate |
| T2002 shows a signature of the prelude deduced from its name only marked as such, so that a guess never reads like a decision | creator, T-004 review | applied (T-005) |
| A type in the namespace of a catalogued tool: the catalogue defines its own types there (`github.Issue`), so T2013 refuses only functions and laws in that namespace; the rule for types waits for the catalogue of stage 2 | T-005 | open |
| The catalogue that `spec/examples/triage.trama` calls lives in its comment, now with the two types it names; `tools/check_names.py` reads it from there until a catalogue file exists | T-005 | applied until the store |
| T2009 for a namespace only when the chain is called ("a function it calls"), and never for a parameter, whose name is part of the signature; T2006 not for a parameter either | T-005 | applied as a reading |
| The fixes of T2009 and of T2004 on a parameter rename to `name_`; a name chosen by meaning would read better, and a later pass that knows types can propose one | T-005 | candidate |

## 8. Repository, text and hashes

| Idea | From | Status |
|---|---|---|
| Two hashes, then three: self, deep, signature; names in types and out of functions | R1-J1, R1-J4, R2-J2 | applied: TRAMA-02 §1 |
| Hash the elaborated term; three layers (text, named tree, hashed term) | R2-J2, R3-J1 | applied |
| The normal form: which spellings are one term (nine rules found while building a slice); published hash vectors | R3-J1 | open: stated as unwritten in TRAMA-02 §1; the rules are in the reviewer's report |
| Asserted, derived and observed parts of stored text, one rule each | R3-J3 | applied: TRAMA-02 §1 |
| A merge per definition, with derived parts erased and regenerated; the check as the gate | R1-J1, R3-J3 | applied: TRAMA-02 §1 |
| The graph is a function of one working tree; a definition that does not check is left out with its dependents | R3-J3 | applied |
| `try` out of stored text, shown on request | R3-J3, R4-J3, R4-J2 | applied: decided by the creator, no mark in stored text; TRAMA-01 §10 (T-012). Showing it on request is not decided |
| Review routing by consequence: a generated interface file per namespace, so that only a change of signature, a new effect or a weakened law needs a person | R3-J3 | candidate |
| A typed golden corpus now: program, expected signature or code, expected canonical text | R2-J2 | candidate |

## 9. Implementation

| Idea | From | Status |
|---|---|---|
| Translate to an existing fast language; no executor of TRAMA's own first | C, R2-J3, R3-DA | applied: ADR-0018 (proposed) |
| A core library with no input or output, as a command line and as WebAssembly, behind a JSON contract | R1-J4 | recorded as the recommendation in ADR-0008 |
| An evaluator with an explicit stack as the definition of the language, if one is ever needed | R1-J4 | recorded: ADR-0008 question 1b |
| The evaluator as the normative text, with prose derived from it (as WebAssembly does with SpecTec) | R1-J4 | candidate |
| A clean-room second implementation by a fresh agent, scored on a hidden half of the corpus, as the test of the specification | R1-J4 | candidate |
| Random programs as the build harness from the first day | R1-J4 | recorded: ADR-0008 |
| A two-day comparison of implementation languages with the existing parser as oracle | R1-J4 | recorded: ADR-0008 question 2 |
| Reuse an existing interpreter or parser instead of writing one | R2-DA, R3-DA | not taken as the product; translation reuses a compiler instead |

## 10. Evaluation

| Idea | From | Status |
|---|---|---|
| A census of first attempts before anything is built, with a pass over names, one repair round and a model never used in tuning | R1-J4, R2-J3, R2-J1 | applied: docs/eval |
| A semantic census: ask what a program returns where TRAMA differs from habit (division, `%`, NaN, map order, text indexes, capture by value) | R4-J3 | applied: docs/eval, the census |
| The previous generation of each vendor in the census, to measure trends | R4-J3 | applied: docs/eval, the census |
| A census over eight variants of the six open syntax questions (a fractional design) | R2-J3 | candidate |
| A placebo arm: a known language with its keywords renamed, to separate unfamiliarity from design | R2-J3 | candidate |
| An advocate for the baseline: an agent whose only goal is to make the baseline win on the development set | R2-J3 | candidate; baselines are now untouched, so it would tune prompts only |
| Total per solved task with a bootstrap over tasks; provider counts, not offline tokenizers; several price lists | R3-J4 | applied: docs/eval |
| The rule as non-inferiority in money per solved task | R3-J4 | not taken: the pillars ask for fewer tokens, so the gate is strict on purpose; money is reported next to it |
| One interim look in a sequential design; or a Bayesian expected-loss rule if the creator is the only audience | R2-J3 | candidate |
| Tasks from public sets (LiveCodeBench for definitions, AgentDojo for scripts) | R3-DA | applied as a rule; the sets are not chosen or read yet |
| A fourth arm: Python under a static compiler, the real rival for Python's cost at native speed | R4-J2 | candidate |
| Re-measure the size comparison on thirty tasks or more: on sixteen, TRAMA is 1.26 times typed Python and 0.80 times Rust | R4-J2 | applied in part: the count is recorded in annex D and docs/eval; a re-measurement by the repository's own scripts is still to do |
| A third arm that writes a known language and reads TRAMA | R3-J4 | not taken: no second surface |
| Mine real Code Mode trajectories as tasks | R1-DA | candidate, with scripts |

## 11. Strategy

| Idea | From | Status |
|---|---|---|
| State the thesis so that it can fail, and build first what can refute it | R1-DA, R1-J4 | applied: TRAMA-00 |
| Decide first where a gain is predicted: definitions, not scripts | R3-DA, R3-J4 | applied: the stages |
| A build of about four weeks before any larger plan | R3-DA | applied as the aim of stage 1 |
| One core with two surfaces | R2-DA, R2-J3 | not taken after round 3: see ADR-0018 |
| The pre-run manifest as a protocol any executor can emit; pinning proposed upstream in MCP | R1-DA | parked |
| The project as a guarded way to run scripts over a Python subset | R1-DA, R3-DA | not taken: it is not a language (creator's direction) |
| Specify less before measuring: relabel the later records as ideas | R1-J4, R3-DA | applied in part: host records parked, grammar frozen |

## 12. Host: parked with ADR-0009, ADR-0013, ADR-0017 and TRAMA-04

| Idea | From |
|---|---|
| Hold writes and approve the concrete calls; run-time labels are then enough | R1-J3, R2-J4 |
| A typed placeholder as the result of a held write, with dependent writes shown as templates and one approval; a branch on a placeholder ends the run | R3-J2, R3-DA |
| Stage a write as a draft in the service it goes to (a draft email, a draft pull request), so that approval happens where the content is rendered | R3-J2 |
| Undo instead of ask for writes that have a catalogued inverse | R3-J2 |
| Endorsed script shapes: an approval stands for a hash, a target pattern, sources and a cap | R3-J2 |
| Retries by the host with an idempotency key; identity of a write by call site and iteration | R1-J2, R3-J2 |
| Re-read and compare at approval time | R3-J2 |
| An envelope before data: the first call declares the scopes a task may ever need, and it only narrows | R2-DA |
| Credentials for one run, derived from the approved manifest | R1-J3 |
| Signed, shared curation records | R1-J3 |
| A check on literals that leave, against hashes of private values returned | R2-J4 |
| The threat model as attack tests in a corpus | R2-J4 |
| Six controls as the smallest set for a first run on real accounts | R2-J4 |
| Endorsement through the approval that already gates a branch, not a signed hash | R3-J3 |
| An approval inbox on the host, with MCP only pointing to it | R3-J2 |

## 13. From round 4: the devil's advocate, the translation by hand and the experiment

| Idea | From | Status |
|---|---|---|
| A kill test inside the census, with no translator: reasoning plus output tokens of first attempts in TRAMA, Rust and Python; twenty parsed TRAMA answers translated by hand to run hidden checks; stop if TRAMA is not a fifth under Rust | R4-DA | applied: docs/eval |
| A "plain Rust" arm as the control: the ordinary compiler, the same scaffold, a short guide (pass by value, copy freely, no lifetimes), overflow checks on | R4-DA | applied: docs/eval, arms |
| Write the predicted token budget of each arm into the plan before building | R4-DA, R4-J4 | applied: docs/eval, the prior |
| Decide on programs where the baseline is not at its ceiling: several hundred lines, shared state, several failure types | R4-DA | applied: docs/eval, task families |
| Roc, Swift and MoonBit as census arms; Koka and Roc in the translation spike. If a model writes one as validly as TRAMA, adopt it or translate to it | R4-DA | applied: docs/eval, ADR-0018; the spike with Koka and Roc is still to do |
| Bit operations and wrapping arithmetic as prelude functions; publish the share of performance tasks the language cannot express | R4-DA | open: TRAMA-01 §12 item 24 |
| Name the hypothesis each stage tests; the baseline of stage 2 is Rust with property tests, mutants, lints and a formatter | R4-DA | applied: TRAMA-00, stages |
| A first translator that copies everywhere or uses copy on write, before any copy removal | R4-DA, R4-J4 | applied: docs/eval, stage 1 |
| TRAMA as a contract layer over Rust: the model writes Rust, and the tool derives effects and failure types from the call graph, prints the elaborated signature, runs laws by hash and reports changes of behaviour | R4-DA | not taken: rejected by the creator, since the language must not be a layer over one target |
| For plans, the baseline is a columnar query engine that already chooses layout and parallelism | R4-DA | candidate, for stage 4 |
| An ablation of derivation: run TRAMA with canonical text required as input, to see whether derived types, rows and marks save anything | R4-DA | candidate |
| Rust's spelling wherever meanings coincide | R4-DA | candidate, for the census to weigh with TRAMA-01 §12 |
| A pipeline of `map` and `filter` runs element by element, so that fusing stages cannot change what stops a program | R4-J1 | applied: TRAMA-02 §4.4 |
| Ownership decided at translation: move at the last read, borrow read-only parameters, test for sharing once outside a loop; counts only for text and recursive sums | R4-J1 | candidate: ADR-0019 |
| Static cost facts on every save: copies, checks, stages fused; a diagnostic naming the read that forces a copy | R4-J1 | candidate: ADR-0019 decision 4 |
| Prelude combinators as intrinsics emitted as loops | R4-J1 | applied: TRAMA-02 §3 |
| The prelude defined by executable cases with its own tables, never by a target's library | R4-J1 | applied as a requirement: TRAMA-02 §3; the cases are still to write |
| One table of float operations with their bits; fused multiply-add off in the target | R4-J1 | applied in part: TRAMA-02 §3 and §4.4 |
| Run-time errors mapped back to TRAMA: values in the report, a stack in TRAMA's names, a panic inside a law | R4-J1 | candidate: requirements for stage 1, listed in ADR-0018 risks |
| Overflow checks discharged by intervals, or delayed to the end of a pure loop with a sticky flag | R4-J1 | candidate |
| Aggregation by key in the prelude, without building groups | R4-J1 | open: waits for the census (TRAMA-02 §3) |
| Insertion order of a map paid only where a program observes it | R4-J1 | candidate |
| Rust as the target; Zig and Go dropped; C kept for reach later; Swift untested | R4-J1 | recorded: ADR-0008, recommendation |
| No step counting in translated code in stage 1 | R4-J1 | candidate |
| Speed reported by family of program, with memory, and the direct arm held to the same results | R4-J1 | applied: docs/eval |
| The paired ratio on the logarithm decides, totals guard it, failed runs enter at a stated cap | R4-J4 | applied: docs/eval |
| The fast baseline fixed by a pilot, independently of the target of translation | R4-J4 | applied: docs/eval |
| One scaffold for every arm; equal effort on every arm's guidance | R4-J4 | applied: docs/eval |
| Pillar 1 decided on reasoning plus output tokens and calls; seconds as a check | R4-J4 | applied: docs/eval |
| Speed as instructions retired in a published container, per task both solved, at two input sizes | R4-J4 | applied: docs/eval |
| Task statements that define every edge; neutral types; no check that reads the program; tasks dated after the models' cutoff | R4-J4 | applied: docs/eval |
| A futility look first: a naive translator, thirty tasks | R4-J4 | applied: docs/eval, stage 1 |
| The ratio split into tokens before and after the first program that checks | R4-J4 | applied: docs/eval |
| A family of tasks seeded for silent errors, registered in advance | R4-J4 | applied: docs/eval |
| Enter TRAMA as a fifth language in a published protocol, with baselines measured by others | R4-J4 | candidate |

## 14. From round 5

| Idea | From | Status |
|---|---|---|
| The census in two phases: an open one that fixes prelude and reference, a sealed one that decides, with three outcomes and one extension | R5-J1 | applied: docs/eval |
| A definitional evaluator as the judge of the census, scoring every answer; later a second opinion on the translator | R5-J1, R5-J4 | applied as the plan: docs/eval; to build |
| A gate may stop TRAMA only after Python against the fast language passes it and one arm against itself shows nothing | R5-DA | applied: docs/eval |
| The census stops the project only in the bad direction; the 0.8 threshold moves to stage 1 | R5-J4, R5-DA, R5-J1 | applied: TRAMA-00, "Decisions" (measuring, stopping) |
| Pillar 2 as cost under a frozen price list, raw tokens beside it; parity on small tasks | R5-DA, R5-J1 | applied: TRAMA-00, how the pillars are read |
| Lead with the third pillar; no arm may dominate TRAMA on cost, speed and wrong-and-running; honest numbers: parity on small tasks, 15% lower cost per solved change in repositories above 20,000 lines, speed within 1.5 | R5-DA | not taken: the correction loop leads (TRAMA-00) |
| An end state: after two reviews of the foundations each followed by a failed gate, publish and stop | R5-J4 | applied: TRAMA-00, "Decisions" (stopping) |
| A language for the cost of reading: a contract card per definition (signature, effects, failures, in-place parameters, cost class, the laws as written, one filled example; 60 to 80 tokens), an interface hash apart from the body hash, `have: @hash` answered with `unchanged`, a generated outline per namespace, cards along the dependency path of a failure | R5-DA | candidate; named in TRAMA-00 as the design question behind the second pillar |
| A two-week study with nothing built: on public agent trajectories, replace every body read and not edited by a card and every re-read by `unchanged`, and recompute cost; below 10%, drop the second pillar as a claim | R5-DA | done in part: T-007 and annex K |
| Ask, don't read: a view with an argument tuple returns the exact value, for less than a body | R5-DA | candidate |
| A placebo language: the fast language's meanings under an unfamiliar spelling, to price novelty apart from design | R5-DA (also R2-J3) | candidate |
| Two fixed effort levels per model; visible output, reasoning and carried reasoning reported apart | R5-DA, R5-J1 | applied: docs/eval |
| A control arm that is the fast language plus TRAMA's prelude as a library and a property-test library | R5-J1, R5-J2 | applied: docs/eval, phase B |
| A control arm that is sugar over the fast baseline, converted mechanically both ways (SimPy) | R5-J4 | candidate |
| Swift in the pool of fast baselines; a checked Swift subset, with no reference in context, as a census arm and as the alternative spelling | R5-J2 | applied in part: docs/eval, ADR-0018; the subset arm is a candidate |
| `inout` and a `&` written by the formatter at the argument, since `var` on a parameter means a copy in Mojo | R5-J2 | open: ADR-0019 |
| Failures as inferred tags: `fail Tag(x)` with the row listing the cases, no declared error type (Roc, Zig) | R5-J2 (also R1-J1) | applied as a decision: TRAMA-00; the texts wait for T-019 |
| Derived marks at calls: `&` on in-place arguments, a mark on host effects | R5-J2 | candidate |
| A failure carries the state out of an in-place call; only the first parameter; arguments are values before the update begins; no exclusivity checker | R5-J3 | applied: ADR-0019 |
| Order of evaluation; a stage consumes its whole input; a combinator applies its function once per element in order | R5-J3 | applied: TRAMA-02 §4.4 |
| T2004 on any visible name with the fix `var`; a local named like a prelude function is an error | R5-J3, R5-J4 | applied: TRAMA-01 §6, TRAMA-02 §3 |
| One IEEE `==` everywhere and `same(a, b)` for the total order; no float operation panics | R5-J3 | applied: TRAMA-02 §3 |
| `/` on floats only, `//` and `%` on `Nat`, named functions on `Int`, comments with `#`; an absent key panics, with `get_or` | R5-J3 | decided in part: TRAMA-00, "Decisions" (named functions, `%`, absent keys); the comment lexeme is open, TRAMA-01 §12 item 17 |
| Deferred constraints for field access, indexing and `len` on an unknown type; integer literals fit any numeric type that represents them | R5-J3 | open: T-020 |
| A failure value has a nominal type in stage 1 | R5-J3 | not taken: failures are inferred tags (TRAMA-00) |
| Tables of executable cases for numbers and text (48 laws) | R5-J3 | applied as a proposal: spec/cases |
| Two checkers written from the prose by two agents, compared on generated programs: every disagreement is a missing rule | R5-J3 | candidate |
| `for var x in xs { … }`, the loop that updates each element | R5-J3 | open: ADR-0019 |
| All function values second-class: callable and passable, never stored | R5-J3 | candidate (TRAMA-01 §12 item 19 is the narrower form) |
| Laws run by the target's own tools: coverage-guided fuzzing and a bounded model checker | R5-J3 | candidate, for stage 2 |
| `Int` as a mathematical integer, sized types on request, narrowed by the translator where ranges are provable | R5-J1 | candidate |
| Generated integers reach their limits at a stated rate; a stop inside a law is a third outcome | R5-J2 | decided in part: the third outcome (TRAMA-00); the rate is open, TRAMA-02 §6 |
| Sequential looks at the census with a boundary, so a ratio near or above 1 ends the spending early | R5-J1 | candidate, in the kit's protocol |
| Signatures generated per language from one schema; no neutral name a reserved word; toolchains and flags pinned | R5-J1 | applied: docs/eval |
| One entry document of two pages, loaded by every harness | R5-J4 | applied: AGENTS.md, CLAUDE.md |
| A decision register with what each decision blocks and what happens by default | R5-J4 | applied: TRAMA-00, without defaults for silence |
| One source for prelude, diagnostic codes and reference, generating prose, skill and checker tables | R5-J4 | candidate |
| A reference variant for a session without tools, measured to the same size | R5-J4 | open: listed in docs/eval/census |
| `parked` as a status | R5-J4 | applied |
| Cut for now: Roc in the census; previous-generation models in the deciding phase; more than one in-place parameter; `..`, `only` and rows on stored functions in the stage-1 checker | R5-DA, R5-J1, R5-J3 | applied in part: docs/eval; the rest candidate |

## 15. Where the full texts are

The reports of every reviewer, the brief each received, the lenses of each round, the triage ledger and the reviewers' working files are in [`_records`](_records/), unedited: a slice of a core with two front ends, a cost model, simulations of a repository, sixteen tasks written in three languages. The reviewers' copy of the repository leaves this whole folder out.

## 16. From Claude's research

Ideas from research Claude did at the creator's request, outside the review rounds. Full texts, scripts and data: [research/claude](../../research/claude/README.md). `CL1` is round 1 of that research, `CL2` round 2 and `CL3` round 3.

| Idea | From | Status |
|---|---|---|
| A streaming check: the harness parses tool input as it streams and stops generation at the first error the tolerant reader cannot absorb; the model continues from the valid prefix | CL1 | candidate |
| Pillar 1 weighed by decode: output, reasoning and turns set the time; input size serves pillar 2; generous answers pay when they save a turn | CL1 | candidate |
| Schelling-point spellings: what independent models, from several vendors, write for TRAMA's meaning with no syntax | CL1 | candidate; single-vendor pilot in CL2 |
| Outside crates from rustdoc JSON: a generated declaration per item, a conservative effect per crate, a shim per declaration so rustc checks the signature | CL1 | candidate, for ADR-0021 |
| A soft size limit per definition, so an edit and a streaming check stay short | CL1 | candidate |
| Score the census on total tokens per solved task, repairs included: against Python, length alone cannot win (TRAMA 1.26× Python; about 14% of Rust is decidable by a translator) | CL1 | candidate, for docs/eval |
| A single variant with a payload needs no leading `\|`: `type E = V(T)` cannot be an alias | CL2 | candidate |
| The tolerant reader accepts brace records, `mut` for `inout`, `a..b` for `range`, lowercase type names | CL2 | candidate |
| An optional type on a local binding | CL2 | candidate |
| Record in the census how often the integer `/` diagnostic is repaired in one turn | CL2 | candidate |
| `opt ?? default`, also `?? fail E` | CL2 | candidate |
| Cross-check the ceiling of reading less (T-007) on a second collection and benchmark: SWE-bench Verified through `SWE-bench/experiments` (mini-swe-agent, OpenHands), which carries no licence | T-007 | deferred by the creator until the project is more solid |
| Rerun T-007 on trajectories of the current frontier model (Opus 5.5) once they are public; the study uses Opus 4.8, the newest Opus with public trajectories | T-007 | waits: the creator keeps Opus 4.8 until public trajectories of Opus 5.5 exist; the rerun cannot change the decision |
| In T-007's `needed.py`, follow calls through `super()` and through class attributes; today they are missed, so needed is a little low and the ceiling a little high | T-007 | candidate |
| Check T-007's mechanical "needed" against ContextBench's gold contexts, judged by annotators (512 Python tasks; its card states no licence) | T-007 | candidate |
| Answers after an edit: in one scaffold a fifth of what the agent reads is the file printed back after an edit, and a fifth is text read again (annex K §4). Evidence for answering "unchanged" (ADR-0020, decision 3), for the design of the surface | T-007 | evidence, for T-006 and ADR-0020 |
| The lowest ceilings of reading less come from changes inside functions of thousands of tokens, where a definition as the unit saves little (annex K §5): one more reason for a soft size limit per definition | T-007 | evidence, for the CL1 idea above |
| The scripts in `research/claude/tools` import `js-tiktoken` from their own folder, so the tokenizers pinned in `tools/package-lock.json` (T-001) do not serve them; to rerun them, resolve the import from `tools/node_modules` or install the same version beside them | T-001 | noted; left as a record of the round |
| Outside declarations generated from rustdoc JSON and checked by one compiled shim each: 196 of 269 functions of `regex` and `serde_json`, none refused by rustc | CL3 | prototype, for ADR-0021 |
| A generated declaration whose result is a mutable borrow is refused, unless it is the receiver itself: its shim compiles and writes are lost | CL3 | candidate, for ADR-0021 |
| Generic outside functions declared by instantiation, kept when rustc accepts them; where every candidate compiles (deserialization), the choice is a decision: `serde_json::Value` is `Json` | CL3 | candidate, for ADR-0021 |
| An owned record for a borrowing outside type whose public methods are all getters through `&self` (`regex::Match`); other borrowing types by hand | CL3 | candidate, for ADR-0021 |
| ADR-0019 meets real APIs: an update that also returns something else (`Map::insert`), a result of the receiver's type that is not the new state (`Value::take`), a second mutable argument (`Map::append`) | CL3 | open question, for ADR-0019 |
| Naming outside methods: a name has one signature, so the Rust path is joined, at 2.2× the tokens of the method name in `regex` | CL3 | open question, for ADR-0021 |

## 17. From reading Rattle and the two Bloods

From [annex L](../research/annexes/L-Rattle-and-the-two-Bloods.md), tagged `L`.

| Idea | From | Status |
|---|---|---|
| TRAMA's place beside Rattle: Rattle proves that a program is correct; TRAMA makes it cheap to reach one, and to review it | L | not taken: the creator left it out of DIRECTION.md, since nothing shows that TRAMA makes it cheap |
| Laws pure and total as a rule, so that a law can later be stated as a Rattle contract (the candidate of §5, with a use for it) | L | not taken as a rule, by the creator: a law may fail, and a panic in it is a third outcome. The candidate of §5 stands |
| Rattle as an optional level after translation: the emitted Rust read by its `.rs` dialect for memory safety, then one law proved | L | candidate, out of the task list: translated safe Rust already has memory safety from its own compiler |
| A failed check answers with what is missing, the facts that may be used and the text to paste, as Rattle prints an open goal | L | candidate, for T-006 and ADR-0020 |
| Attack a law before trusting it: what could a lazy or hostile program return and still pass? Then plant a bug and see it fail | L | candidate, for ADR-0010 |
| One page of guarantees: what holds, what is trusted, what is known to be wrong | L | candidate, once something executes |
| Test: adding an unrelated definition changes no other hash (jkindrix/blood, GAP-11) | L | candidate, for the store |
| Test: a type error in an imported module blocks (jkindrix/blood, GAP-16) | L | candidate, for the checker |
| Test: every built-in input or output appears in the effect row (jkindrix/blood, GAP-17) | L | candidate, for the checker |

## 18. From the cost of writing

From [T-027](../tasks/T-027-the-cost-of-writing.md), tagged `T-027`.

| Idea | From | Status |
|---|---|---|
| **Accepted, with a word on the better form**: a text written in a dearer way is taken as right, and the answer adds one line, "`x` is preferred", so that the next one is written the cheap way. Never asks for the text again; says each form once per conversation; speaks only where the other form saves tokens or doubts, and is silent about a variant that costs the same | T-027, the creator | candidate: to be measured in one conversation of several tasks, with and without the notes, once the variants are settled |
| The forms seen more than once become the list of notes, and the list is what the next revision of the reference is written from | T-027 | candidate |

## 19. From the failed rule of T-029

| Idea | From | Status |
|---|---|---|
| A framework or helper for agents over Rust, with what TRAMA found | The creator | candidate; [annex N](../research/annexes/N-Helping-agents-write-Rust.md) |
| **Behaviour and not text**: ordinary Rust; after a change, a report of which functions now behave otherwise, with an example of each, in the same answer as the compiler and the tests | annex N §6 | candidate; [T-030](../tasks/T-030-what-a-report-would-show.md) meets its rule weakly: the report needs somebody to supply the cases |
| The request written as a few examples and laws, each marked as asked for or assumed, before the code | annex N §6 | candidate, and the stronger half: such a list holds 75% of the failures ([T-031](../tasks/T-031-the-case-nobody-thought-of.md)); agents that make it finish 3 tasks of 5 against 2, and the rule asked for two more ([T-032](../tasks/T-032-the-same-agent-with-and-without-the-list.md)) |
| A tool for reading by parts over existing languages | T-029 | set back: others measured little or no saving (annex N §4) |
