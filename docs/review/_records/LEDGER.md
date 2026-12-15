# Review ledger

The working record of each round's triage, as it was written at the time. It was kept outside the repository while the first rounds ran; it now lives here, in a folder the reviewers' copy leaves out. Section numbers and file names are those of the day each entry was written, and some no longer exist.

Protocol: each round has four blind judges and one devil's advocate, all fresh agents on a read-only snapshot without Git history, credits or earlier reviews. After a round: triage every finding (accept / reject with reason / needs the creator), apply the accepted ones, run the checks, commit on `refinement`, take a new snapshot.

Convergence: stop when a round yields no blocker and at most two accepted major findings, and never before round 6.

| Round | Lenses | Findings (blocker/major/minor) | Accepted | Scores (mean) |
|---|---|---|---|---|
| 1 | semantics (J1), agent experience and tokens (J2), security (J3), implementation and evaluation (J4), devil's advocate (DA) | 8 blockers, 32 major, 7 minor across five reports | see below | soundness 5.4, fit 4.8, evidence 6.0, feasibility 4.2, clarity 6.2, novelty 6.0; verdicts: 4 "yes after changes", DA "no" |

## Round 1 triage

Legend: A = accepted and applied, P = accepted, pending (apply in a later batch), C = needs the creator, R = rejected.

Strategy
- S1 stage 0.5 parse-only census now; stage 1a = trama_run only with kept bindings; 1b = store and other tools (J4 F1, J2 F1, DA F3) — A
- S2 control arm: same tools and answers over a checked subset of an existing language (TypeScript subset or Pydantic Monty) (DA F1, J4 I1, J2 I1) — A (docs/eval, ADR-0002)
- S3 language-neutral tasks, >=100 script tasks in 20 families, pre-registered continue/stop rule, cost formula, success before cost (J4 F2, DA F2, DA F8) — A as proposal; thresholds C
- S4 `plan` and `trama_bench` leave the v0.1 surface until stage 3; class B wording fixed (overflow not associative; approx is tested) (J1 F4, J1 cut, J4 F9, DA F7, J2 cut) — A
- S5 catalogue ADR-0017: safe defaults, pin on name+schemas+identity only, observed output types, quarantined curator, named arguments and optional fields on tool calls (J3 F8, F9, DA F6, J2 F7, J1 F8) — A
- S6 TRAMA-04 threat model; safety invariants are a floor outside the ranking; guarantees need the hub as sole egress (J3 F7) — A
- S7 ADR-0008: Rust core with no ambient I/O, CLI + WebAssembly, JSON contract, thin MCP adapter; explicit-stack evaluator as the normative reference; core WebAssembly before C; a two-day bake-off as the reversing evidence (J4 §6, F3) — A as recommendation; decision C
- S8 scripts first: one product before two (DA F7) — A in TRAMA-00 staging; universality claim narrowed (already in ADR-0016 d9)

Security (ADR-0009 and around)
- every parameter of every tool is a sink, marked by who observes it; "reading" is a scheduling mark only (J3 F1) — A
- effects and grants indexed by constant target; run-time deny outside the grant; `opaque` tools whose argument is a program (J3 F2, I1) — A
- closed ToolError with no upstream text; one-bit redaction of failure, panic, probe output in v0.1 (J3 F3) — A
- fixed dialog grammar, literals always shown, URL-mode elicitation for high-risk scopes, unlisted clients get needs_approval (J3 F4) — A
- trama_put is a sink; authoring marks per definition version; human merge endorses (J3 F5) — A
- sealed state binds all arguments, rendered dialog, policy and catalogue versions, nonce (J3 F6) — A
- approve as if every call is live; count is a host cap (J3 F10) — A
- stage-then-commit (buffer writes, show exact writes) (J3 I2); per-run credentials (I3); signed shared curation (I4) — A as candidates in ADR-0009/0017
- postpone: implicit concurrent reads (ADR-0013 d6-7), law_from_run, conversation mark as guarantee, "chosen by" asks (report only), model calls in scripts — A

Language
- effect row may name a function-typed parameter `! {f}`; unannotated function parameter is open; `! {}` closes (J1 F1, J4 F5) — A
- hash includes the qualified name; `self` and `deep` hashes; SHA-256; mutual recursion by group; shortest unique prefix of 6+ (J1 F2, J4 F6) — A
- canonical text writes own-namespace and prelude names short, others qualified; short names resolve to own namespace or prelude; prelude names cannot be redefined (J1 F3, J4 F6e) — A
- echo rule for derived parts; `! {}` written by the author persists; `trama check --fix` as merge driver and CI; direct file edits supported (J1 F5, DA F5) — A
- typing rules: literal defaults, operator table, Never, one fail type per row, return type required in a recursive group, block scope, map equality, sort stability, NaN order, integer division (J1 F6, F7d-e, J4 F5) — P (text-only parts A; ascription, typed lambda parameters, `where`, Result reification, raw strings need grammar work: round 2)
- T2007 unused value of a pure expression statement; error for `$` before `{`; `fail` binds like `return`; assignment to a captured variable is an error (J1 F7, DA F4) — A in spec (checker: P)
- steps defined on language constructs; recursion depth is a budget; executor version in cache keys (J4 F4) — A
- laws: generation by choice sequence, seed from the law's own hash, exhaustive when small (J1 F9, J4 F8) — A
- grammar/checker disagreements (J1 F10) — P (round 2)
- `let` for immutable bindings instead of bare `name = expr` (J1 §6) — C / census decides
- cut I8..F64 until a native back end, `implies` outside laws (J1) — P

Agent experience
- reference and diagnostic texts served through trama_view (J2 F3) — A
- draft handle on `not saved` (J2 F4) — A
- T8002 prints broken lines; trama_view accepts a list; rewrite/replace move to stage 1b (J2 F5) — A
- failed runs report completed calls and keep bindings up to the failure; unmatched journalled writes need approval on replay; write identity by call site + idempotency key (J2 F6, I2, J4 F7) — A
- prelude fixed from the census and listed in the reference; one-token rule is a tie-breaker (J2 F2) — A
- diagnostics that name the TRAMA form for foreign constructs, seeded from the 26 rejected forms the reviewers measured (J2 F1, F8, DA F4) — A in ADR-0015; table of forms P
- token conclusions restated as small measured terms; turns unmeasured; drop `$schema` (J2 F9) — A
- one closing-line grammar; T5004 on request only (J2 F10) — A
- measure_tokens.mjs sample uses `let` (invalid TRAMA) — A fix

Round 1 applied in commit "Make the thesis falsifiable..." on `refinement`. Still pending from round 1 (P): grammar work (ascription, typed lambda parameters, `where`, failure-to-value form, raw strings, `fail` precedence, EBNF/checker reconciliation, named arguments on tool calls in the EBNF), table of foreign-form diagnostics, cut of `implies` outside laws, prelude table. Listed in TRAMA-01 §12 items 11 to 15.

| 2 | first author (J1), type and effect system (J2), experiment (J3), red team (J4), devil's advocate on "the subset wins" (DA) | 10 blockers, 32 major, 8 minor | see below | soundness 5.8, fit 5.2, evidence 5.6, feasibility 5.0, clarity 5.8, novelty 5.8; verdicts: 5 "yes after changes" |

## Round 2 triage

Architecture
- One core, two surfaces: stage 1a = host + surface-neutral typed core + a front end over a subset of Python; TRAMA's notation is a second front end over the same checker (DA F1, F3, F4, F9, I1; J3 I1; round-1 DA I2) — A as ADR-0018 (proposed; creator decides)
- The grammar of TRAMA is frozen until the census; known gaps stay listed in TRAMA-01 §12 (follows from the creator's "no complexity ahead of results") — A
- Mechanism by which notation could win is stated before any run (DA F2, J3 F3): shorter text at the boundary, fewer wrong programs that run (re-meaning: checked integers, typed failures, no silent mutation), native slots for rows and laws — A

Experiment (J3, DA F2, F7; J1 F1)
- rule keeps the creator's thresholds; statistical form: pooled mixed model, estimate + interval, development and sealed sets, one confirmatory run, "between" after one repeat means stop and review — A
- sizes from a pilot; staged budget: census, control vs shipped Code Mode, TRAMA front end vs control, confirmatory — A
- scripts: non-inferiority; superiority expected on definitions with laws — A
- equal tuning budget for both arms, control built first, equivalence table with a test — A
- census: names pass, foreign-form detectors, one repair round, hidden vectors through the core, prompts disjoint from evaluation tasks, a model never used in tuning, independent task source — A (spec); `--names` mode in the checker P
- frozen protocol file, analysis on simulated data, A/A run — A

First author (J1)
- provisional prelude with signatures in the reference; names from J1's list as seed — A
- T2007 only for statements with an empty effect row — A
- or-patterns, return/break/continue in arms, nested quotes in interpolation, local named like a tool namespace, T2004 vs block scope — P (grammar frozen; listed)
- Json accessors named in the reference (DA F6, J1 F9) — A (provisional)

Security (J4)
- held writes approved as concrete values becomes the main design; static labels postponed to a report; conversation mark and authoring mark dropped as guarantees; endorsement = person-signed deep hash in Git — A
- six controls for 1a on real accounts — A (TRAMA-04 §8)
- `use` carries the source set of each kept value; redaction applies — A
- seal binds deep hashes of what the script calls; single use stated once; form mode is not proof of a person — A
- reserved names (`reference`, diagnostic codes, tool namespaces) cannot be defined — A
- memory and size bounds in I3; handles bound to principal; hash prefixes are display only — A
- pin defined once (TRAMA-02 §5 fixed); AGENTS.md priority line fixed — A
- `reveal` as an effect; egress check on literals; threat model as tests in the corpus — A as candidates (tests: A)

Types (J2)
- inference: bidirectional with unification variables scoped to one body, literal variables with defaults, no generalisation of local lambdas — A
- written return type is an annotation that is checked; derived rows are always re-derived; an authored bound has its own spelling (`! only {…}`) so that text never depends on its previous version — A (spec; grammar P)
- rows: `..` rest form for functions that handle part of what an argument does; function types carry rows; row inclusion — A (spec)
- `catch` over several failure types; closed list of `try` slots — A (spec)
- hashes: name-free core term for fn and law deep hash; names in types and in the self hash; encoding to be specified with the core — A
- steps bound work: per element compared or copied — A
- law generation is deterministic per implementation, not identical across implementations; the corpus stores inputs — A
- polymorphic recursion, non-regular types out; "iterable" not a constraint — A

## Round 2 applied

Commit `a038b45` on `refinement` (pushed). Applied: ADR-0018 (proposed), ADR-0009 reordered around held writes, TRAMA-04 §7 and §8, TRAMA-02 (inference, rows, catch, hashes, steps, laws, prelude, Json), docs/eval (statistical form, control first, staged budget, protocol), grammar frozen (TRAMA-01 §12 items 13 and 16), AGENTS priorities, pin wording, ADR-0001 rename. Skill now 2,534 tokens (prelude 339).
Not applied, left as listed gaps: every grammar change (frozen); `reveal` and the egress check (candidates); core term encoding (stated as unspecified).

## Round 3 lenses

J1 builds a slice of the core with both front ends · J2 held writes as the operator · J3 the human reviewer and the repository over a year, plus a consistency audit · J4 the cost model · DA: ADR-0018 is a hedge and the project is too large to test; smallest four-week build.

## Round 3

| Reviewer | Verdict | Sound | Fit | Evid | Feas | Clar | Nov | Blockers |
|---|---|---|---|---|---|---|---|---|
| J1 builds the core | yes after changes | 5 | 6 | 6 | 7 | 5 | 6 | F1 surface A is a dialect; F2 hashed term undefined |
| J2 held writes | yes after changes | 5 | 6 | 6 | 4 | 4 | 6 | F1 held evaluation undefined; F2 four documents contradict |
| J3 reviewer and repository | yes after changes | 6 | 5 | 6 | 5 | 5 | 6 | F1 three kinds of text; F2 merge driver |
| J4 cost model | yes after changes | 6 | 4 | 5 | 6 | 7 | 5 | F1 decision rule |
| DA | no | 4 | 3 | 6 | 2 | 5 | 4 | F1 too large; F2 rule cannot decide; F3 control undefined |
| mean | | 5.2 | 4.8 | 5.8 | 4.8 | 5.2 | 5.4 | 10 blockers |

Creator's direction during the round: (1) design for what models improve at and what they do not, as a language and nothing more; (2) three pillars: less model time (thinking + writing; translation does not count), significantly fewer tokens in + out, code of a high standard.

### Triage
- Architecture: ADR-0018 rewritten as "one notation, translated" (proposed). Answers J1 F1, DA F1/F3, J1 F8. Two surfaces → rejected alternative.
- Scope: host design parked (ADR-0009, 0013, 0017, TRAMA-04, approvals of 0014) with J2's open problems recorded in ADR-0009. Answers J2 F1–F10 by scope; J3 F4.
- Stages: 0.5 census → 1 pillar test (definitions + performance, translator) → 2 programs that last → 3 scripts over tools (needs host) → 4 performance layer. Answers DA F2, J4 fit.
- docs/eval: three pillars as measures; arms TRAMA / Python / target language untouched; unit total per solved task with task bootstrap (J4 F3); gate = creator's thresholds, intentionally strict (J4 F1); pillars-met thresholds proposed (0.8 tokens, 1.25 speed) for the creator; public task sets (DA F7); protocol fixes harness size, effort, caching (J4 F2).
- TRAMA-02: elaborated-term hash, three layers, normal form unwritten (J1 F2/F3/F5); three kinds of stored text (J3 F1); trama merge and check gate (J3 F2); graph of one working tree, broken definitions (J3 F3); effect rule for functions handed on (J1 F4); law seed, committed counterexamples, known-broken mark (J3 F5).
- Consistency: J3 F9 items 1–9, J4 F10 fixed. Annex D restated (J4 F7).
- TRAMA-01 §12: try in stored text (J3 F6), `//` trap + probe c-01 (DA F8), law marks, second-class function parameters.
- TRAMA-03: stage 1 one tool with reference in its description; fewest round trips (J4 F5/F6).
- Annex I + four rules in TRAMA-00 (creator's direction 1).
Not applied: J1 normal-form rules C1–C9 (listed as unwritten); J1 Swift census arm (became a target candidate in ADR-0008); J3 I1 review routing, I2 law diff by mutants, I3 editions (candidates for round 4 judges to weigh); J4 I2 write-A-read-B arm (moot); DA F4 new prior work (noted in annex B as unverified); J3 F7 reviewer study (kept as open measurement in TRAMA-01 §12 item 2).

## Round 3 applied

Commits `58f7721` (annex I, four rules), `f6cb74d` (three pillars), `7f9ca11` (one notation translated; stages; eval; semantics; parking) on `refinement`, pushed.

## Round 4 lenses

J1 translator spike by hand (Rust, C or Go; kernel benchmarks; 1.25 limit) · J2 the three pillars measured on itself (16 tasks × TRAMA/Python/Rust, tokens and first-attempt validity) · J3 model trends (verify annex I, classify every feature, propose language features) · J4 the pillar experiment (model time, public task sets, rule simulation) · DA: the language already exists or is not needed (Swift, Koka, Roc, MoonBit, Mojo…; model writes Rust directly; library over an existing language).

## Round 4

| Reviewer | Verdict | Sound | Fit | Evid | Feas | Clar | Nov | Blockers |
|---|---|---|---|---|---|---|---|---|
| J1 translation by hand | yes after changes | 6 | 6 | 5 | 7 | 6 | 5 | F1 order of stops in a pipeline |
| J2 pillars on itself | yes after changes | 6 | 5 | 5 | 7 | 6 | 5 | F1 in-place update; F2 unstated rules |
| J3 model trends | yes after changes | 7 | 5 | 5 | 6 | 6 | 5 | none (three majors required before stage 1) |
| J4 the experiment | yes after changes | 6 | 4 | 6 | 6 | 5 | 5 | F1 rule and size |
| DA "already exists" | no (yes to an extended census) | 5 | 3 | 6 | 4 | 5 | 4 | F1 premise contradicted; F2 control deleted |
| mean | | 6.0 | 4.6 | 5.4 | 6.0 | 5.6 | 4.8 | 6 blockers |

Creator's direction during the round: everything is to be written into the repository, so that the project can be taken up from it.

### Triage
- The prior written into docs/eval and TRAMA-00: Rust at 96 to 98% solved for 1.16 to 1.36 times Python's output tokens; TRAMA 1.26 times typed Python and 0.80 times Rust in text on sixteen tasks; the 0.8 threshold asks for less than Python's process cost (DA F1, J4 F2, J2 F3). Figures re-read at source by the session before entering the texts.
- Census extended into the first test of pillars 1 and 2: first-attempt tokens in TRAMA, Python, Rust; Swift, Roc, MoonBit as arms; previous generation of each vendor; a check of meaning; a stop rule (DA I1, F3; J3 F3, I1; J4 I1).
- Stage 1 = futility look with a naive translator, speed tested apart by hand (J4 I1, DA F7).
- Evaluation: one scaffold for all arms; fast baseline fixed by pilot and independent of the target; baseline with a page of plain advice as control; equal tuning (DA F2; J4 F3, F4, F10). Paired log ratio decides, totals guard, caps stated (J4 F1). Pillar 1 on reasoning plus output tokens and calls (J4 F5). Speed by family, instruction counts, two sizes, memory (J4 F8, J1 F3). Neutral task statements, no effects check, tasks after cutoff (J4 F6, F7). Seeded silent-error family, two halves of the ratio (J4 I3, I4). Translator gets two iterations before the semantics is judged (J2 F6, DA F8).
- ADR-0019 (proposed): in-place parameters, path assignment, ownership decided at translation, copies reported (J2 F1, DA F4, J1 F2, J1 I1).
- ADR-0008: spike results recorded; Rust recommended, Swift the untested alternative; Roc, Koka, MoonBit named as missing (J1 §6, DA F3).
- ADR-0018: premise corrected; baselines through one scaffold with a plain-advice control; nearest existing languages named.
- TRAMA-02: IEEE operators with a total order where needed, `is_nan` (J3 F4, J1 F4); remainder flagged with a proposal (J3 F4); pipeline stages element by element (J1 F1); text and number functions to be defined by executable cases (J1 F5); rules a first attempt meets (J2 F2); combinators as intrinsics (J1 F6); a law changed with its code is reported (J3 F6); rebinding after a block.
- TRAMA-01 §12 items 20 to 24: in-place update, `x.f(a)`, refutable bindings, required return type, signed division and bit operations (J2 F5, §6; J3 F5; DA F5).
- Annex I corrected after re-reading METR and Epoch: a gap in level and not a slower curve; coding prices fall 3.6 times a year; trends marked measured or unknown; test tampering added (J3 F1, F2, F6, F10). TRAMA-00 rules 1 and 2 reworded.
- Consistency: plans are stage 4 everywhere; second round §9 renumbered; README annex range; four texts that promised a control arm; task example (DA F10, J4 F4, F7, J1 F8, F9).
Not applied, kept in IDEAS.md: about eighty prelude names (waits for the census); predicates on parameters; complexity as a contract; TRAMA as a contract layer over Rust (the fallback if the census fails); a fifth language in a published protocol; overflow checks discharged by intervals; order paid only where observed; editions; an ablation of derivation.

## Round 4 applied

Commit `9ccb961` on `refinement`, pushed.

## Round 5 lenses

J1 prepares and pilots the census and its stop rule · J2 answers "does this language already exist" at the sources, with programs in the nearest languages · J3 the semantics a translator must implement, ADR-0019 hardest · J4 a new session that starts from the repository alone · DA: no language can meet the second pillar on cheap tasks; the census rule is unfair both ways; a language designed for the cost of reading.

## Round 5

| Reviewer | Verdict | Sound | Fit | Evid | Feas | Clar | Nov | Blockers |
|---|---|---|---|---|---|---|---|---|
| J1 census pilot | no | 6 | 3 | 5 | 6 | 5 | 4 | F1 rule undefined; F2 solving on twenty; F3 hand translation |
| J2 existing languages | yes after changes | 6 | 4 | 5 | 6 | 6 | 5 | none |
| J3 semantics for a translator | yes after changes | 6 | 5 | 6 | 6 | 5 | 5 | F1 failure after a partial update; F2 evaluation order; F3 scope |
| J4 a new session | no | 6 | 4 | 6 | 5 | 4 | 5 | F1 no mandate; F2 the census is not "nothing built" |
| DA the pillars | no | 6 | 3 | 6 | 5 | 6 | 4 | F1 raw tokens out of reach; F2 the gate stops Python |
| mean | | 6.0 | 3.8 | 5.6 | 5.6 | 5.2 | 4.6 | 10 blockers |

Creator's direction during the round: if this round leaves a solid base, the project continues from a coding session on the repository.

### Triage
- Census: rewritten in two phases with an evaluator as judge, every answer scored, a rule that must first pass Python against the comparator, three outcomes, effort fixed, toolchains pinned, a library-control arm, Swift in the pool (J1 F1 to F9, DA F2 to F4, J4 F2, F5, J2 F2). Whether it may stop the project, and at what threshold, is left to the creator (TRAMA-00 decisions 1 and 2). The pilot kit is in docs/eval/census.
- Pillar 2 in raw tokens or price-weighted, which pillar leads, an exchange rate, an end state: written as decisions 1, 3 and 4 with the reviewers' proposals (DA F1, F7; J4 F9). Not changed: the pillars are the creator's.
- Entry: AGENTS.md rewritten as a two-page entry document; CLAUDE.md imports it; the decisions table says what each blocks (J4 F1, F8, I4). README reading order follows.
- Semantics written into TRAMA-02: order of evaluation; scope with T2004 on a visible name; one IEEE `==` and `same` (J3 F2, F3, F6; J4 F4). Open and listed as decision 8: integer `/`, absent keys, nominal failures, deferred inference, a panic inside a law (J3 F4, F5, F7; J2 F6). spec/cases holds the proposed tables (J3 F9).
- ADR-0019 revised: state carried out on failure, first parameter only, arguments evaluated first, no exclusivity checker, the report limited to copies that change the order of growth and cacheable, spelling open between `var` and `inout` (J3 F1, F8; J2 F4; DA F7).
- ADR-0018 and ADR-0008: the table of nearest languages as read at their sources; Swift as baseline and as the alternative spelling; Roc, Koka, MoonBit not targets; corrections (J2 F1 to F5).
- Consistency: nineteen items of J4's list, among them the model-facing lines, the prelude names the texts use, `parked` as a status, the duplicate ordering in the synthesis, stage names (J4 F6, F7, F10; J1 F10; J2 F8).
Not applied, kept in IDEAS.md: the contract card and the reading-ceiling study; a placebo language; `Int` as a mathematical integer; failures as inferred tags; marks at calls; all function values second-class; laws run by the target's fuzzers; two checkers diffed; one source for prelude and codes; a `plan` in the README's first example; the reference variant without tools.

## Close of the review

Five rounds, twenty-five reports. The creator closed the review after round 5 to continue from the repository. The convergence criterion (no blocker and at most two accepted major findings) was not met: round 5 still produced ten blockers. Their nature changed over the rounds: from the architecture (rounds 1 to 3) to the protocol of the first experiment, the entry for a new session and a finite list of semantic holes with proposed answers (rounds 4 and 5). Soundness of the core design was 6 for all five reviewers of round 5; fit to the goal fell to 3.8 as measurements against the second pillar accumulated. What remains open is listed as decisions in TRAMA-00 and cannot be settled by more review: it needs the creator and the census.
