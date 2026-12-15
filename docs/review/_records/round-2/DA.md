# Devil's advocate report

## 1. Verdict

Every stage-1 property (manifest, policy check, kept bindings, replay, approvals) belongs to a closed-world host and can be had over a checked Python subset; I reproduced the manifest in 30 lines. What survives of the language is a semantics, a small deterministic and capability-closed core, not a syntax. Build the tool server and that core over a Python-subset front end first; TRAMA's notation becomes a second front end that has to earn its place.

`Ready to implement stage 1: yes, after the changes below`

## 2. Scores

- Soundness of the core design: 6. Coherent; the commonest script path (untyped results) is unspecified.
- Fit to the goal: 4. By the project's ranking, notation is the smallest cost term and carries the only known deficit.
- Quality of the evidence: 5. Honestly tagged; the 1.3× figure is misread and turns are unmeasured.
- Feasibility for one person directing agents: 4. Two stacks before the first deciding number.
- Clarity and internal consistency: 7. Clear; pin coverage and safety's place contradict across files.
- Novelty that matters: 5. The host integration is new; none of it needs the grammar.

## 3. Findings

**F1 (blocker). docs/eval, Arms; TRAMA-00, stage 1a.** The deciding comparison needs two stacks: TRAMA's parser, checker and evaluator, and a control with the same checks and kept bindings over a subset. The stop rule moves everything worth keeping to the second, which is listed last and built by the party that wants the first to win. *Change:* stage 1a is the host, a surface-neutral typed core and a Python-subset front end (I1); TRAMA's grammar is front end B over the same checker, so the comparison isolates notation and the control is free. *Rejected:* TRAMA first. *Reverses if:* a semantic census (F7) puts TRAMA's first-attempt validity within 5 points of the subset's. Confidence: high.

**F2 (blocker). docs/eval, decision rule.** No mechanism is stated by which notation lowers script cost. Second-round §3 ranks notation last; annex D has TRAMA level with Python (62/66, 134/134) and 7% ahead once escaped; the unseen-language evidence is a success deficit (annex H §4.3: 50.4% with a reference, 66.9% for the best agent). Continuing needs the interval's upper bound at or below 1.0, so a true tie fails; the likely outcome, the middle band, has no terminal state after its one repeat. *Change:* pre-register the mechanism and its measure; the middle band after the repeat means stop. *Rejected:* loosening the bound to 1.1. *Reverses if:* a paper pilot shows fewer turns for TRAMA. Confidence: high.

**F3 (major). ADR-0005; annex B §6; second-round §7, row 2.** Effects known before a run are not a language property. TRAMA-02 §4.1 defines inference as set union without row variables: for a script, the catalogued tools reachable by reference, which is the object-capability rule. `scratch-DA/manifest.py` prints `github.read('acme/web'), slack.write('#triage')` for `triage.trama` in Python and rejects aliasing and `getattr`. TypeScript's checker accumulates an Effect program's required services as a union in its third type parameter and refuses a run with one unprovided (https://effect.website/docs/requirements-management/services/). Task performance held up in TACIT's experiments with capability-checked Scala 3 (https://arxiv.org/abs/2603.00991). The snapshot surveys capability languages (annex B §6) but neither Effect nor reachability over a subset. The other claimed properties and their price on a subset: typed failure rows (a custom raises-inference, the same checker work); kept bindings and replay (a host journal, F4); hashes and laws by hash (normalised tree, static call graph, a closed world); derived signatures (a formatter pass); provenance labels (taint over a short script, coarser under mutation). *Change:* move the rule to a host contract; claim novelty only for the row compared with policy, pins and curated signatures. Confidence: high.

**F4 (major). ADR-0013, context; annex B §5.3.** Sound replay comes from routing every effect through the host, not from value semantics. Files, environment and network are out of reach inside Monty; the host answers each external call, and that is also where a run's state can be serialised (https://pydantic.dev/docs/monty/). ADR-0013's keys (tool, pin, arguments; call site for writes) carry over to a Python tree. *Change:* state the journal as a contract any front end meets. *Reverses if:* Monty's clock or randomness prove ambient. Confidence: medium.

**F5 (major). TRAMA-00, thesis; docs/eval, question.** The 1.3× handicap is not a price of unfamiliarity. Annex A §3.3's table gives GPT-5.5 1.30 for Java and 1.30 for OCaml, Sonnet 4.6 1.18 and 1.28: for frontier models the premium belongs to a compile-check loop. A typed control pays it too, and the figure for a language outside training is Cangjie's, which docs/eval itself reads as a success deficit. *Change:* cite both readings; add an arm with unannotated script bodies checked by inference, separating typed from new. Confidence: medium (abstract only confirmed).

**F6 (major). TRAMA-02 §3, `Json`; ADR-0017, context.** Most servers declare no output schema, so most results are `Json`, whose accessors are named nowhere (grammar, server instructions, skill). `r.items[0].title` parses (`scratch-DA/p/b_json.trama`) with undefined meaning; every model knows `r["items"][0]["title"]`. A recorded world with typed stubs hides this. *Change:* specify access as record syntax with an implicit failure; give schema-less tools their real-world share of tasks. Confidence: high.

**F7 (major). docs/eval, stage 0.5.** The census is parse-only and scores Python habits as valid TRAMA: `out = []` then `out.append(i.title)` parses (`scratch-DA/p/d_python_habits.trama`; TRAMA-01 §12.14 admits the form). *Change:* add a resolver pass to `check_examples.py` (prelude names, arity, method-call form, mutation methods); report the share that parses and resolves, for both languages. Confidence: high.

**F8 (major). README example; ADR-0004.** The flagship `shop.top` is a relational query; an embedded engine picks columns, vectors and threads with no directive tokens. The snapshot never weighs a query engine, Codon or AssemblyScript; its case against low-level authoring is assembly and hex against C. *Change:* performance baselines of SQL through a tool and of Rust written directly under a law oracle; plans continue only past both. *Reverses if:* plans win on kernels no engine expresses. Confidence: medium.

**F9 (major). ADR-0002, alternatives rejected.** The rejection confuses a subset with a dialect; the ADR concedes: "That argument is not a measurement". A subset only rejects or aborts; every accepted program means what CPython says, a free independent oracle. The dialect is TRAMA: `x.f(a)`, `"${name}"`, bare `name = expr`. What a subset cannot give:

- *Re-meaning*: checked 64-bit integers in TypeScript, value semantics without refusing `.append`, failures typed where Python raises anywhere. Decisive for stage 3 and label precision; small for scripts.
- *Native slots*: effect rows in higher-order types, laws and plans as definitions. Moderate, for a reviewed library.
- *A short boundary*: past some length of banned list, familiar syntax misleads. Unmeasured, and the one route by which a new surface wins.

*Change:* adopt the rule that a front end may reject or abort and never re-mean. Confidence: high.

**F10 (minor). Consistency.** TRAMA-02 §5 pins description and annotations; ADR-0005 decision 5 says their change stops nothing. AGENTS.md ranks safety fourth and also calls it a floor. Annex B §2.4's Monty is February's; the documentation now lists `try`, generators and imports, with ty bundled (https://pydantic.dev/docs/monty/limitations/language/, https://pydantic.dev/docs/monty/concepts/type-checking/). Confidence: high.

## 4. Improvements the project has not considered

**I1. One core, several surfaces.** Specify checker, evaluator, hashes and journal over a typed core tree; front ends translate a Python subset (A) and TRAMA's grammar (B) into it. The hash is the core's. The reference's first hundred lines then hold no grammar: 1–20, a script's only authority is the tools it names, every effect is a journalled host call, only a returned value reaches the model; 21–40, values, one typed failure channel, panics; 41–60, the manifest and flows as printed; 61–100, the surface's reject list, one fix per entry, by census frequency. Nearest: CaMeL's interpreter, Starlark, WIT. *Rejected:* one surface. *Reverses if:* front end B passes the rule.

**I2. Envelope before data.** A task's first call declares the scopes and targets it may ever need; approval is asked while the model writes; after the first labelled read the envelope only narrows. It gives CaMeL's plan-before-data guarantee for authority without freezing the plan, and replaces the conversation mark. Nearest: CaMeL, WASI worlds. *Reverses if:* envelopes come out too wide to mean anything.

**I3. Mutation where unobservable.** Accept `.append` and `d[k] = v` on a local that a uniqueness rule shows unaliased; otherwise reject with the rebinding fix. Accepted programs keep CPython's meaning and gain value semantics; the subset's most frequent rejection disappears. Nearest: Starlark's freeze, Swift's exclusivity, Perceus. *Rejected:* banning mutation. *Reverses if:* the rule rejects over 5% of census scripts.

**I4. Lower relational pipelines to an existing engine.** `filter`, `group_by`, `sum_by`, `sort`, `take` over records are relational algebra: compile them to a columnar engine's plan format, checked against the reference evaluator, before any own back end. Nearest: LINQ, Ibis, Substrait. *Reverses if:* the engine cannot meet the ordering and float-sum guarantees.

## 5. What to cut or postpone

TRAMA-01 as the default surface (front end B, after 1a). ADR-0015's accepted spellings, moot while the surface is Python. ADR-0011, 0012, 0014, and 0016 except the corpus: no stage-1 number needs them. Plans, `trama_bench` and fixed-size names, until F8's baselines. ADR-0009 decisions 9 and 10: its own risks say showing literals does most of it.

Keep: ADR-0005 as a host contract, 0007, 0013 decisions 1 to 4, 0017, flows as a report, laws by hash.

## 6. Choices you questioned

1. **Own surface (ADR-0002).** Attachment more than fit: the alternative was set aside on an argument the ADR calls unmeasured. Today: a Python subset over the core; Python before TypeScript because script bodies need no annotations (66 against 104 tokens, annex D §5) and an interpreter with the host contract exists. An older language, right for prior and cost, not habit. *Rejected:* TypeScript with Effect types. *Reverses if:* a census shows fewer rejections there.
2. **Value semantics and plans (ADR-0004).** Fit for stage 3; momentum in stages 1 and 2, where nothing needs them. Today: in the core, reached through I3; plans only after F8. *Rejected:* dropping value semantics (loses representation freedom). *Reverses if:* class-A plans add nothing over I4.
3. **An evaluator of its own (ADR-0008).** Rust by fit; evaluator-first by habit. Today: a Rust host and checker over an existing parser and VM (Monty or starlark-rust), an own evaluator only as the core's reference. *Rejected:* from scratch, for control of step counts. *Reverses if:* the reused VM cannot count steps deterministically.

## 7. Not checked

Token counts of my triage scripts (tokenizer unreachable). Monty's clock, randomness, step determinism and licence. Wu et al.'s per-language multipliers (abstract only). Codon, AssemblyScript, query engines, Hypothesis internals and starlark-rust are cited from memory. Model fluency in Effect-style TypeScript. Starlark as a Code Mode: one search, nothing found. Annexes C and E to H beyond the passages cited; TRAMA-03 and TRAMA-04 in part. My probes show parsing only.
