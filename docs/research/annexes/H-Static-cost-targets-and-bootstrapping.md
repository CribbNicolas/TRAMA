# Research H — Knowing cost before running, reaching other ecosystems, and bootstrapping a new language

Date: 2026-12-14. Target: TRAMA, a general-purpose, performance-oriented language whose primary author is an AI agent.
Claims are tagged **VERIFIED** (primary source fetched this session, URL given) or **INFERRED** (reasoning / secondary sources / prior knowledge).

A number in brackets is an entry of *Sources*, which carries the URL. "Abstract-level" means only the abstract page was fetched. Figures were read by an automated reader: re-check a number at its source before it enters an ADR. Not repeated here: counted memory, result-preserving schedules, layout, feedback for optimisation and back ends (annex C); the token cost of an unfamiliar language (annex A §3.3); in-context learning of unseen languages (KEDO annex G §3.3). This annex weighs five ideas that have no ADR: (a) an inferred cost class echoed with every signature, (b) a `diverge` effect, (c) emitting host languages, (d) import by checked translation, (e) a public conformance corpus.

---

## 1. Static resource analysis

### 1.1 Amortised resource analysis and Resource Aware ML

VERIFIED [1] (abstract and PDF), [2], [3]

- **What it infers.** RaML derives worst-case bounds for OCaml programs as multivariate polynomials in the sizes of the inputs, for higher-order polymorphic code with user-defined inductive types. Inference is ordinary type inference plus a linear program given to an off-the-shelf solver. The resource is a parameter: evaluation steps, heap cells or user-placed ticks [1].
- **How fast.** As read from its Table 1: 243 library and textbook functions took about 72 s in all for the step metric, with a bound for 239 of them and 225 asymptotically tight; 164 functions from 13 CompCert files took about 1,300 s, with a bound for 138. The abstract totals 411 functions and 6,018 lines [1].
- **Where it stops, by the authors' account** [1]. Bounds are polynomials and the user picks the maximum degree. Tree height is not tracked. A cost that depends on data captured in a closure is not derived, so a partial application can fail. An argument function of unknown cost is assumed free. Cost may not depend on values held in references or arrays. Modules, objects, records and strings were unsupported in 2016.
- **The survey of the field** [2] adds that closures cannot carry potential, which favours uncurried code; that logarithmic bounds need non-linear constraints and stay hard; and that laziness and object graphs need much heavier machinery. A list of lists already gives n·m with linear potential.
- **Descendants.** RaRust infers linear bounds for Rust programs with borrows, as a prototype ([4], abstract-level). Liquid Resource Types reach value-dependent bounds through annotations on data declarations ([5], abstract-level). The newest release on RaML's site is 1.5.0, June 2020 [3].

### 1.2 Bounds for integer programs

- VERIFIED [6] (abstract and PDF). **Loopus** abstracts C loops to vector addition systems, finds a lexicographic ranking function and reads an amortised bound from it. On cBench (211,892 lines) it bounded 3,205 of 4,210 loops, 76%, in under 20 minutes; 58% among loops with more than one path. Stated limits: functions are inlined, recursion is unsupported, pointers and data structures are handled by optimistic assumptions.
- VERIFIED [7] (abstract and technical report). **CoFloCo** analyses cost equations, treating loops and recursion alike after control-flow refinement. On 631 problems from KoAT's set, no bound was produced for 318 (CoFloCo), 339 (KoAT) and 406 (PUBS). Linear recursion and linear constraints only.
- VERIFIED [8] (abstract-level). **KoAT** alternates between bounding run time and bounding the *sizes* of values; the 2022 version adds multiphase ranking functions and control-flow refinement. The abstract gives no figures.

### 1.3 Cost as a gate in industrial tools

- VERIFIED [9]. **Infer's cost checker** computes per procedure a symbolic upper bound, a polynomial in input sizes with its degree, for C, C++, Objective-C and Java: a numeric value analysis, a loop-bound analysis, then a constraint solver. Stated limits: affine intervals, no recursion, and an unmodelled library call makes the bound "top". The issue meant for review, `EXECUTION_TIME_COMPLEXITY_INCREASE`, exists only in differential mode: two reports are compared and a rise in degree is flagged. `INFINITE_EXECUTION_TIME` means that no bound was found; it is off by default and its documented examples are labelled false positives.
- VERIFIED [10]. On deployment (Infer in general, not its cost analysis): the same findings had a fix rate near 0% as an offline list and over 70% as comments on a diff. The authors keep false positives low because engineers stop reading noisy tools, and aim at 15 to 20 minutes per diff.
- VERIFIED [12], [13]. **CEL** puts cost in the language definition: programs cannot loop forever; each construct and standard function has a stated time and space complexity; without macros the bound is O(P·I) for expression size P and input size I; nested comprehension macros can be exponential. **Kubernetes** gates on it. When a resource definition with CEL rules is created, the API server estimates each rule's worst case from declared limits (`maxItems`, `maxLength`), assumes the worst where none is declared, and rejects a rule that exceeds its budget by more than 100 times. A run-time budget backs the estimate.
- VERIFIED [11] (abstract-level). A VSCode extension displayed Infer's cost results as inline annotations. It was evaluated by overhead and one case study, not with users.

### 1.4 Cost stated per library function

| Where | What is stated | Standing | Tag |
|---|---|---|---|
| C++ standard library | a *Complexity* element per function | normative upper bound; a faster implementation conforms | VERIFIED [14] |
| Haskell `containers` | O(…) under each signature; amortised; n is the number of entries | documentation | VERIFIED [15] |
| Futhark array combinators | work and span, with the cost of the function argument as a factor: `map` has work O(n·W(f)) | documentation, with a warning that constants hide a lot | VERIFIED [16] |
| CEL | per construct and function | part of the specification | VERIFIED [12] |

INFERRED: a table is the only scheme here that yields `n log n` for a sort without solving anything, and it says nothing about a hand-written loop.

### 1.5 A narrow detector

VERIFIED [17]. **Clarity** looks for one pattern: a loop that traverses, on each iteration, a collection that does not change between iterations. On nine Java code bases (about 1.08M lines) it reported 92 bugs with 5 false positives, using 28 hand-annotated traversal methods plus inferred ones. It does not see traversals inside recursive functions.

### 1.6 Does showing a bound change what the author does?

- INFERRED. No controlled study was found, for people or for models, of the effect of displaying an inferred complexity bound. The nearest evidence is [10] (where and when a finding appears decides whether it is acted on) and [13] (a hard gate makes authors declare sizes).
- VERIFIED [18] (abstract and v2 HTML). Models do not track complexity reliably by themselves. BigO(Bench) has 3,105 problems with classes inferred by profiling at growing input sizes (92% agreement with human labels for time on a 50-item check). The best model wrote code meeting every time class requested for a problem 4.8% of the time and predicted them 41.4% of the time. Python only; labels rest on noisy timings.

### 1.7 Side by side (INFERRED synthesis)

| Approach | Gets | Misses | Cost |
|---|---|---|---|
| AARA (RaML) | polynomial bounds through data structures, amortised | logarithms, captured closures, value-dependent loops | under a second per function in its own suite |
| Ranking functions (Loopus, CoFloCo, KoAT) | integer loops and counters, amortised | data structures; half of a hard benchmark | minutes for 200,000 lines |
| Differential degree (Infer) | regressions at review | whatever sits behind an unmodelled call | inside a 15 to 20 minute bot |
| Table per library function | exact classes, logarithms included | loops and recursion written by hand | none |

---

## 2. Termination and totality

### 2.1 Systems that reject a definition they cannot show terminating

| System | Accepted with no help | When that fails | Escape | Tag |
|---|---|---|---|---|
| Rocq | a structurally decreasing argument, found by trying each one, under a syntactic guard | a measure through `Program` or `Function` | `bypass_check(guard)` | VERIFIED [25] |
| Agda | structural recursion, lexicographic order, mutual recursion (Foetus) | rewrite to be structural | `TERMINATING`, barred in safe mode | VERIFIED [23] |
| Lean 4 | structural recursion, then a well-founded measure closed by default tactics (`omega`, size lemmas) | `termination_by`, `decreasing_by` | `partial` (inhabited type, opaque to proofs), `unsafe` | VERIFIED [24] |
| Idris 2 | covering, structurally decreasing, strictly positive | `assert_smaller`, `assert_total` | `partial`; `%default total` flips the default | VERIFIED [22] |

- VERIFIED [22], [24], [25]. Lean, Idris and Rocq give the same reason: a term that loops could inhabit the empty type and prove anything.
- VERIFIED [22], [24]. The checks are conservative. Idris cannot see that the filtered tail in quicksort is smaller than the list, so the author asserts it. Lean's default tactic does not backtrack on lexicographic goals.

### 2.2 Systems that label it

- VERIFIED [19], [20]. **Koka** infers a `div` effect. A recursive function gets it unless every recursive call shrinks an inductive argument; matching on a general recursive type adds it; `while` is a library function whose type carries it. `total` is the empty effect and `pure` is `exn` with `div`. For its core calculus the paper proves that an expression typed without `div` evaluates to an answer. It calls the analysis "quite limited and syntactically fragile", and reports that nearly every function of a Markdown processor was inferred total. State matters: a function read from a reference can loop with no recursion, so the calculus gives every read `div`.
- VERIFIED [21]. **F\*** separates `Tot` from `Dv`. Total code may stand where divergent code is expected, never the reverse, and divergent terms cannot appear in specifications. `Dv` code keeps partial correctness.
- VERIFIED [26]. **Dafny** proves termination by default from `decreases` measures. It guesses `B - A` for `while A < B` and the parameters for self-recursion; tuples compare lexicographically. `decreases *` opts a loop out and must then be written on the enclosing method too. Its example of a loop nobody can prove is Collatz.
- INFERRED. The burden differs. Where non-termination is rejected the author pays in rewrites, measures or assertions. Where it is a label the author pays nothing, and the cost moves to the callers that need totality.

### 2.3 Total by construction

- VERIFIED [30]. **Starlark** has no recursion and no `while`: every loop iterates a finite sequence, so programs are not Turing-complete. It is deterministic, dictionaries keep insertion order, and values freeze after a module loads so that modules evaluate in parallel without locks.
- VERIFIED [12]. **CEL** is terminating by design (§1.3).
- VERIFIED [28]. **Turner's** total discipline: complete case analysis, covariant type recursion, recursion only on a syntactic sub-component. The price he states: no Turing completeness, and no interpreter for the language in itself.

### 2.4 What is cheap to decide

- VERIFIED [29]. Size-change termination is decidable from local size relations between calls and handles lexicographic and permuted arguments with no supplied order. The problem is PSPACE-complete.
- INFERRED. In rising cost: (1) no recursion and no loop except `for` over a finite value, a syntactic check (Starlark); (2) structural recursion on declared inductive types, also syntactic (Rocq, Agda, Koka); (3) size-change graphs; (4) measures discharged by arithmetic tactics or a solver (Lean, Dafny), where annex C §5.3 on brittle proofs applies.
- VERIFIED [12]. Bounded iteration gives termination and not a polynomial: CEL's definition records exponential time and space from nested macros.

### 2.5 Why optimisers care

- VERIFIED [27]. LLVM tracks three separate facts about a function. `willreturn`: a call comes back. `mustprogress`: a loop with no observable interaction may be assumed to end, so it can be deleted. `speculatable`: no effects and no undefined behaviour, so a call may be executed where the source would not have executed it.
- VERIFIED [28]. In a total language every reduction order reaches the same normal form, so the implementation is free to choose the order.
- INFERRED. Purity alone does not license dropping, hoisting or speculating a call. Termination is needed, and for speculation so is the absence of traps: a language with uncatchable panics needs "cannot panic" or masked execution before it evaluates a branch the source would have skipped.

---

## 3. One source, several targets

### 3.1 Compilers with several targets

| Language | Targets, with stated status | What a target loses | Tag |
|---|---|---|---|
| Dafny | C#, Java, JavaScript, Go, Python, C++; a newer Rust back end | of 47 listed features C++ lacks 33, Java 7, JavaScript and Go 5, C# and Python 4. Rust: at most 22% slower than hand-written Rust on 9 of 10 benchmarks (abstract-level) | VERIFIED [31], [33] |
| Haxe | JavaScript, C++, JVM, HashLink, PHP, Lua, Python and more, in tiers; C# and Java in the lowest | integer overflow is left to each target for speed; exact 32- and 64-bit behaviour costs extra through library types | VERIFIED [34] |
| Fable (F#) | JavaScript, TypeScript stable; Python, Dart beta; Rust alpha; PHP, Erlang experimental | on JavaScript most numbers become doubles, 32-bit overflow differs from .NET, generics are erased, reflection is partial | VERIFIED [36] |
| Kotlin Multiplatform | Android, iOS, JVM, Kotlin/JS stable; Kotlin/Wasm beta | through Objective-C headers: generics on classes only, collections copied at the boundary, exceptions need `@Throws`. Direct Swift export is beta | VERIFIED [35] |
| Nim | C, C++, Objective-C, JavaScript | JavaScript: no manual memory, unsafe casts, threads or files. C callers initialise the runtime and manage references by hand | VERIFIED [39] |
| ReScript | JavaScript only, one output file per source file | nothing per target; a small runtime | VERIFIED [37] |
| PureScript | JavaScript by default | six community back ends pinned to differing compiler versions, eleven more listed as stale | VERIFIED [38] |

INFERRED: every multi-target compiler above documents a feature gap or a semantic difference per target, and numbers are the first casualty on JavaScript.

### 3.2 Dafny in production at AWS

VERIFIED [32] (abstract page and PDF)

- A replacement for the AWS authorization engine, invoked about a billion times a second, was written and proved in Dafny, compiled to Java and deployed in 2024 after about four years. Decisions became about three times faster.
- The stock Java back end was not used. Its output (boxed types, opaque names, a runtime library of immutable collections in place of Java's own) was hard for the engineers who operate the service to review. The team defined a restricted subset with no lambdas and wrote a compiler of about 30 passes that emits idiomatic Java.
- Effort split about evenly between proofs and implementation, compilation, and testing. That compiler is unverified and is part of the trusted base, as are roughly 1,500 lines of axioms modelling Java library types.
- Confidence came from differential and shadow testing against the old engine on a very large production sample. Shadow runs exposed seven mismatches, all in the specification.

### 3.3 One implementation, generated bindings

- VERIFIED [40]. **jsii**: a library is written once in TypeScript and used from Python, Java, C# and Go with the same API; the AWS CDK is built on it. Its page says marshalling costs and the lack of a shared collector make such modules "best suited for development and build tools".
- VERIFIED [41]. **UniFFI** generates Kotlin, Swift and Python bindings for one Rust library from an interface file or macros. Ruby is maintained without new features; third-party generators may lag.

### 3.4 WebAssembly components and WIT in December 2026

- VERIFIED [45]. WIT describes contracts and no behaviour. Types: integers, floats, `bool`, `char`, `string`, `list`, `option`, `result`, `tuple`, records, variants, enums, flags, resource handles and, since 0.3, `stream`, `future` and a restricted `map`. User-defined types cannot be generic. A world lists what a component imports and exports.
- VERIFIED [42], [43]. WASI 0.2.0 shipped in January 2024, with a patch release every two months. WASI 0.3.0 shipped on 11 June 2026 and makes async native to the component model (`async func`, `stream<T>`, `future<T>`); 0.3.1 followed in August. No date is given for 1.0.
- VERIFIED [44]. Named as work before Component Model 1.0: a new ABI replacing the current reallocation scheme, native support in at least two browser engines (under evaluation, not committed) and a smaller specification. Today a component runs in a browser through JavaScript glue generated by `jco transpile`.
- VERIFIED [43], [45], [46]. Tooling at the 0.3 launch: Wasmtime 45 ran the release candidate and 46 was to enable it by default; `jco` covered all of 0.3; Rust and Go bindings handled async; Python, JavaScript, C# and C were in progress. Rust's `wasm32-wasip3` target was tier 3 in the 2026 goal text. The documentation lists C/C++, C#, Dart, Go, JavaScript, Python, Rust and MoonBit as guest languages.
- VERIFIED [47], [48], [44]. Who ships: Spin, a CNCF sandbox project, builds services out of components. The Bytecode Alliance board draws on Mozilla, Fastly, F5, Microsoft and UCSD. [44] says modules and components are in production use and names no user.

---

## 4. Bootstrapping a language that models have not seen

### 4.1 Performance follows public code, unevenly

- VERIFIED [49] (abstract and PDF). MultiPL-E translated two Python benchmarks into 18 languages. Codex was reliably worse outside the four most frequent ones, yet passed over 40% in Lua, which had 0.2% of GitHub activity. The commonest static error was an undefined identifier: functions and keywords borrowed from elsewhere. Type annotations had no detectable overall effect.
- VERIFIED [55] (abstract-level). EsoLang-Bench: 80 problems that top models solve fully in Python scored 0 to 11% in five esoteric languages with 340 to 60,000 times fewer repositories; few-shot prompting and self-reflection did not close the gap. These languages are hard by design, so this is a floor. VERIFIED [56] (abstract-level): the strongest agents coped by writing Python that generates the target code.

### 4.2 Manufactured, validated training data

VERIFIED [50] (abstract and v6 HTML; the HTML gives OOPSLA 2024)

- **Method.** MultiPL-T has a model write tests for documented Python functions, keeps functions with a passing test and at least 90% line coverage, has a model translate each one into the target language, and keeps a translation only if the tests pass. Of 22.3M functions about 133,000 survived the first half; each of Julia, Lua, OCaml, R and Racket ended with 37,000 to 48,000 validated items.
- **What it bought** (pass@1 on MultiPL-E, StarCoderBase-15B): OCaml 6.9 to 19.9, Racket 11.8 to 21.0, Lua 26.6 to 31.0. More epochs on the language's natural code barely helped.
- **The check is the method.** Fine-tuning on translations that were not test-filtered gave 11.6 for Racket, below the base of 11.8.
- **Stated limits.** Only first-order values under simple equality can be compared; items are single functions; idiomatic style slipped a little (13.4 to 12.8 of 15 on a Racket rubric).
- VERIFIED [51] (abstract-level). The idea is older: automated unit tests filtered machine translations into a tested parallel corpus and cut the error rate by over 35%.

### 4.3 Fine-tuning, or a reference in context

- VERIFIED [52] (abstract-level; ICPC 2025). R and Racket, six models: fine-tuning is the best choice for small models; for large ones in-context information always helps and fine-tuning can hurt.
- VERIFIED [54]. **Cangjie**, a conventional language first released in 2024; 248 tasks, six large models. Unaided, five models passed under 7%, and 83.9% of failures on description-to-code were invalid syntax that mirrors another language. A syntax reference of 2,146 tokens moved GPT-5 from 4.8% to 50.4% on description-to-code; retrieval gave it 33.9% over crawled code and 26.2% over documentation. The best agent, with documentation and a compiler, reached 66.9%; the other agent settings averaged 18% to 40%. A prompt with the reference is about 3,300 tokens, and the paper puts agents at 10 to 120 times the cost of a single prompt. (Re-read at the source on 2026-12-14; the per-agent token counts differed between two automated readings and are left out.)
- VERIFIED [53]. A second Cangjie study gave an agent documentation browsing plus compile and test tools. Generation rose from 45.2% to 81.9% for Claude Sonnet 4.5 and from 7.7% to 73.6% for Qwen3-Max; removing the compile tools cost Qwen3-Max 20 points. A fine-tuned specialist model scored 34.8%. One language; small self-contained tasks.

### 4.4 Translation checked by tests or verification

| Work | Setting | Check | Result | Tag |
|---|---|---|---|---|
| Pan et al. 2023 | 1,700 samples, five languages | tests | 2.1% to 47.3% correct, by model | VERIFIED [57], abstract |
| VERT 2024 | competitive programs to Rust | property tests, then bounded model checking, against an oracle compiled through WebAssembly | Claude 2: 54% pass tests, 42% pass bounded checking | VERIFIED [58], abstract |
| Eniser et al. 2024 | 408 functions with dependencies, C and Go to Rust | differential fuzzing, values passed as JSON | best model 47%; falls past about 100 lines | VERIFIED [59] |
| Zhang et al. 2024 | Go projects to Rust, up to 6,600 lines | I/O equivalence per function | 73% of functions validated on average | VERIFIED [60], abstract |
| Syzygy 2024 | Zopfli, about 3,000 lines of C | tests translated with the code | equivalent on the inputs tried | VERIFIED [61], abstract |
| AlphaTrans 2024 | ten projects, 17,874 fragments | translated tests | 25% validated functionally; 34 hours per project | VERIFIED [62], abstract |
| CRUST-Bench 2025 | 100 C repositories to safe Rust | hand-written interfaces and tests | best model: 15 solved in one shot | VERIFIED [63], abstract |
| ORBIT 2026 | 24 CRUST-Bench programs, most over 1,000 lines | the same tests | all compile, 91.7% pass | VERIFIED [64], abstract |

- VERIFIED [58] (PDF). VERT's checks run in sequence, each on the survivors of the one before, and a verifier time-out counts as a failure. The gap between its two rates therefore mixes real divergence with time-outs. Collections are tested only up to the sizes seen in a sample call.
- VERIFIED [59]. Counterexamples sent back to the model helped little; starting again helped more. The authors describe fuzzing as heuristic evidence.
- VERIFIED [66], [65] (abstract-level). DARPA's TRACTOR aims at C-to-Rust translation of the quality a skilled developer would write, combining program analysis with models. MIT Lincoln Laboratory published its benchmark in September 2026, with metrics for correctness, safety, idiom and performance. Neither page gives results.

### 4.5 Documentation at inference time

- VERIFIED [67] (abstract-level), [68]. DocPrompting retrieves documentation before generating and raised a small model's pass@1 on CoNaLa by 2.85 points. EVOR built tasks in two long-tail languages: ChatGPT passed 3.7% (Ring) and 1.8% (Pony) alone, 8.4% and 2.7% with retrieved documentation, and 36.6% and 13.5% when documentation, snippets and execution feedback were refined over several rounds, for four to six times the tokens.
- VERIFIED [69], [70] (abstract-level). It is not automatic. Prepending the documentation of an API change did not make open models use it (CodeUpdateArena). Enterprise models passed 48 to 51% of 328 version-pinned Python tasks (GitChameleon 2.0).
- VERIFIED [71]. `llms.txt` is a proposal and not a standard: a Markdown index at a site root for agents to fetch at inference time. Its page reports adoption and no measurement.
- VERIFIED [72], a vendor's own benchmark of 50 questions built around changes after a model's cut-off: answers failed to run 26% of the time unaided and 2% with a documentation server.

---

## 5. What made a notation universal

| Notation | Tests | Implementations required | Body | Tag |
|---|---|---|---|---|
| WebAssembly | a suite in the specification repository, next to a reference interpreter | phase 4: two or more Web VMs and one toolchain pass the suite | W3C community group, then working group | VERIFIED [73] |
| ECMAScript | test262: over 50,000 files in May 2025; its maintainers do not call coverage complete | stage 4: two compatible implementations pass | Ecma TC39 | VERIFIED [74], [75] |
| CommonMark | 652 examples inside the specification, run as tests by a script | none | one named author, open licence | VERIFIED [76] |

- VERIFIED [42], [48]. WASI releases come from a subgroup of the WebAssembly community group, on a two-month train; 0.3.0 shipped after a subgroup vote. The tooling is hosted by the Bytecode Alliance, whose board is drawn from member organisations and contributors.
- VERIFIED [76]. CommonMark was written because the original description left cases open, implementations diverged, and nobody noticed, since Markdown has no syntax errors.
- INFERRED. In all of them, what a second implementation is held to is the executable examples and not the prose.

---

## 6. Takeaways for TRAMA (INFERRED)

### 6.1 (a) Cost class: adapt. A table-driven upper bound, reported when it matters

- **For.** Specifications already carry cost per library function (§1.4), one production system rejects code on a static estimate (§1.3), and models do not track complexity by themselves (§1.6).
- **Against.** Outside its sweet spot every analyser answers "unknown" often (§1.2, §1.3), and a false alarm costs an agent turns (annex A §3.3).
- **Three traps specific to TRAMA.**
  1. Naive composition mislabels the README example. `group_by |> map((c, os) => (c, sum_by(os, .total)))` is linear because the group sizes add up to the input; "up to N groups" times "up to N per group" reports a quadratic. Each combinator needs a size relation for its output (equal, at most, parts add up to), which is the amortised reasoning of §1.1 and §1.2 in table form.
  2. Under counted memory an update is constant when the value is unique and linear when it is shared (annex C §1.6). A class is honest only where uniqueness is shown statically, as `inplace` demands; elsewhere the label has to name its assumption.
  3. Bounded loops terminate and can still be exponential (§2.4), so the sizes of intermediate values have to be tracked.
- **Smallest version.** Give each library combinator a cost formula and an output-size relation in its reference entry, in Futhark's form. Compose over pipelines and `for … in`. Answer `unknown` for `while`, non-structural recursion and tools. Define the class as an upper bound on reference-executor steps that holds under any plan, and say whether it is worst-case, amortised or expected. Do not echo it on every signature: report it when it is superlinear or rose against the previous hash of the definition, which is Infer's differential issue, and on request in `trama_view`. Keep it out of the canonical text until measured, because a change deep in the graph would rewrite every caller (the noise ADR-0003 accepts for effects). Let `trama_bench` fit step counts over generated sizes as the *tested* counterpart.
- Affects: a new ADR; ADR-0003, ADR-0004, ADR-0007.

### 6.2 (b) `diverge`: adopt. Inferred, never required

- **For.** Koka and F\* show the label form working with nothing to annotate, and TRAMA's formatter already writes rows. Starlark and CEL show that hosts want "cannot hang" before running. Above all, class B plans are legal on *pure* stages (TRAMA-02 §7.1), and today a pure stage may loop. With `diverge` in the row, pure means total, which is the property reordering needs (§2.5).
- **Against.** Koka calls its own check fragile; some terminating recursion will be labelled; the label spreads up call chains and lengthens reviews.
- **Two limits.** A total function can still run for exponential time, so the label does not replace the step budget or idea (a). Panics are outside the row (TRAMA-02 §4.3), so speculation needs a "cannot panic" fact as well.
- **Smallest version.** Three syntactic rules: no `diverge` when a function has no `while`, iterates only finite values, and has no recursion or recursion that is structural on a declared recursive type. No solver, no annotation, and no escape hatch, because nothing is rejected. The specification has to say that `for x in xs` iterates the value `xs` had on entry. Host policy treats `diverge` like any scope: allowed, ask or denied. Later and optional: `while … decreases e`, checked by the executor at run time, which turns a wrong measure into a panic and needs no proof.
- Affects: ADR-0005, ADR-0004, TRAMA-02 §4.1 and §7.1.

### 6.3 (c) Host languages: adapt. One artifact and a derived interface, not four emitters

- **For.** The demand is real: a verified engine shipped as Java (§3.2), a toolkit consumed from four languages through jsii (§3.3).
- **Against.** Every multi-target compiler in §3.1 documents semantic drift, numbers first. TRAMA promises identical results bit for bit (TRAMA-02 §4.4), so each source target would need a runtime that re-implements checked 64-bit integers, ordered maps and ordered float reductions, and each one multiplies the work of (e). AWS needed a restricted subset, its own compiler and a third of a four-year project to get Java that people would review.
- **The fit with WIT is unusually good.** Values without identity are what a component boundary passes. `fail T` is a `result`. The effect row is the import list of a world, so the sandbox enforces what the type states. Exports have to be monomorphic.
- **Smallest version.** Derive a WIT world and a C header from a namespace as pure functions of the canonical text; build through the C path ADR-0008 recommends; accept the artifact only when it agrees with the reference executor on the inputs of the laws. TypeScript, Python and C# bindings then come from existing generators. Emit TypeScript source only if the evaluation finds a host that cannot load a component.
- **Risk.** Components are before 1.0, guest toolchains trail the runtime, browsers are not committed.
- Affects: ADR-0008 question 1, TRAMA-02 §10.

### 6.4 (d) Checked translation: adopt for the library and the evaluation corpus

- **For.** MultiPL-T is this idea, and its ablation shows that the filter is what makes the data useful (§4.2). In 2026 an agent passes the tests of translated programs of over 1,000 lines (§4.4). Purity and determinism reduce the check to a `law` over recorded input and output vectors.
- **Limits.** Agreement on generated inputs is evidence and not equivalence (§4.4; annex C §5.1): call it *tested*. Source semantics differ (unbounded integers, exceptions, mutated arguments, set order), so acceptance must record the input domain. Only first-order values compare easily. Translated code keeps the idiom of its source, and a corpus of index loops would teach models code that plans cannot use. Regenerate instead of repairing with counterexamples. Record source, licence and model for every definition.
- **What it does not buy.** The project cannot fine-tune closed frontier models, and for large models a reference in context did better than fine-tuning in both studies found (§4.3).
- **Smallest version.** A few hundred pure functions from permissively licensed Python libraries, each saved with its vectors, a law and its provenance.
- Affects: ADR-0006, `docs/eval`, a new ADR on the standard library.

### 6.5 (e) Conformance corpus: adopt first. It is the cheapest item

- **For.** Each notation in §5 is defined in practice by executable examples, and TRAMA already parses every block of its specification. Determinism makes each expected value exact on any implementation and under any plan, so one corpus also checks back ends, the artifacts of (c) and the imports of (d).
- **Caveat on "doubles as examples".** Conformance cases are edge cases, and in §4.3 a compact reference beat retrieval over code. Keep two executed sets: conformance, which defines the language, and idiomatic examples, which the reference quotes.
- **Smallest version.** Give every specification example its inputs, the expected value or diagnostic code, and the expected signature. Define a runner contract over the command line's JSON so that a second implementation can be scored.
- Affects: a new ADR; ADR-0007, ADR-0008.

### 6.6 What "a universal language for frontier models" would take

1. The precedents in §5 required a public specification, a public suite and two independent implementations before a feature counted, under a body that no vendor controls. TRAMA has one author and no implementation. That is an order of work and not a flaw, but universality is an outcome of adoption and governance, not of design.
2. Presence in training data cannot be commanded. The base case to plan for is permanent in-context use. In §4.3 a syntax reference of about 2,000 tokens took one frontier model from about 5% to 50% on a conventional unseen language, and an agent loop with a compiler took it to 67%, at 10 to 120 times the cost of a single prompt by the paper's own range. Tokens are priority 1.
3. The claim that can be tested is narrower: with the served reference and the five tools, models from at least three vendors solve the evaluation suite within a stated multiple of their cost in Python. An open specification, the corpus and a second implementation are what could later widen it.

---

## Not verified

- The extended abstract on Infer's cost analysis at Facebook (Çiçek, Bouaziz, Cho, Distefano, SAS 2020) is behind a paywall. No figure on cost regressions was read; the fix rates in §1.3 are for Infer as a whole.
- RaML: the two rows of Table 1 used here add up to 407 functions and the abstract says 411. BigO(Bench): figures come from the v2 HTML, whose space-prediction numbers disagree with each other and are not used.
- VERT: the abstract gives 1,394 programs and 54%; the reader's sum over the paper's table gave 1,430 and about 50%.
- AWS: the production sample reads "1015" in the copy fetched, presumably 10^15; no number is given in §3.2 for that reason.
- Venue and year of [29] and [19]: the copies name none (POPL 2001 and MSFP 2014 from prior knowledge).
- WASI's proposal rules (phases, portability criteria) could not be fetched. The WIT page is silent on whether `map` keeps insertion order and on function-typed parameters.
- [4], [5], [8], [33], [65] and most rows of §4.4 are abstract-level. Translation success rates per language in MultiPL-T, the per-language ablation in EVOR, and the date and venue of [53] were not found.
- Who runs components in production besides Spin; the limits of Kotlin's Swift export; Haxe's differences beyond overflow.
- No study was found that measures the effect, on people or on models, of showing an inferred complexity bound, and none on `llms.txt`.

## Sources (primary, fetched this session)

Resource analysis

1. Hoffmann, Das, Weng (2016). *Towards Automatic Resource Bound Analysis for OCaml*. arXiv. https://arxiv.org/abs/1611.00692
2. Hoffmann, Jost (2022). *Two decades of automatic amortized resource analysis*. Mathematical Structures in Computer Science. https://par.nsf.gov/servlets/purl/10336771
3. Hoffmann (2020). *Resource Aware ML*, project site. https://www.raml.co/
4. Lian, Wang (2025). *Automatic Linear Resource Bound Analysis for Rust via Prophecy Potentials*. arXiv. https://arxiv.org/abs/2502.19810
5. Knoth, Wang, Reynolds, Hoffmann, Polikarpova (2020). *Liquid Resource Types*. arXiv. https://arxiv.org/abs/2006.16233
6. Sinn, Zuleger, Veith (2014). *A Simple and Scalable Static Analysis for Bound Analysis and Amortized Complexity Analysis*. arXiv. https://arxiv.org/abs/1401.5842
7. Flores-Montoya, Hähnle (2014). *Resource Analysis of Complex Programs with Cost Equations*. APLAS 2014. https://aeflores.github.io/publication/2014/11/01/FMH14 ; technical report https://download.hrz.tu-darmstadt.de/pub/FB20/Dekanat/Publikationen/SE/APLAS14techReport.pdf
8. Giesl, Lommen, Hark, Meyer (2022). *Improving Automatic Complexity Analysis of Integer Programs*. arXiv. https://arxiv.org/abs/2202.01769
9. Infer documentation (author not stated). *Cost: Runtime Complexity Analysis*; *List of all issue types*. https://fbinfer.com/docs/checker-cost/ ; https://fbinfer.com/docs/all-issue-types/
10. Distefano, Fähndrich, Logozzo, O'Hearn (2019). *Scaling Static Analyses at Facebook*. Communications of the ACM 62(8). Copy hosted by an MIT course: https://6826.csail.mit.edu/2020/papers/facebook-infer-cacm.pdf
11. Beigelbeck, Aniche, Cito (2021). *Interactive Static Software Performance Analysis in the IDE*. arXiv. https://arxiv.org/abs/2105.02023
12. CEL project (author not stated). *Language Definition*. https://raw.githubusercontent.com/google/cel-spec/master/doc/langdef.md
13. Kubernetes documentation (author not stated). *Extend the Kubernetes API with CustomResourceDefinitions*, "Resource use by validation functions". https://kubernetes.io/docs/tasks/extend-kubernetes/custom-resources/custom-resource-definitions/
14. C++ working draft (author not stated). *[structure.specifications]*. https://eel.is/c++draft/structure.specifications
15. Haskell `containers` (author not stated). *Data.Map.Strict*. https://hackage.haskell.org/package/containers/docs/Data-Map-Strict.html
16. Futhark prelude documentation (author not stated). *soacs*. https://futhark-lang.org/docs/prelude/doc/prelude/soacs.html
17. Olivo, Dillig, Lin (2015). *Static Detection of Asymptotic Performance Bugs in Collection Traversals*. PLDI 2015. https://www.cs.utexas.edu/~lin/papers/pldi15.pdf
18. Chambon, Roziere, Sagot, Synnaeve (2025). *BigO(Bench): Can LLMs Generate Code with Controlled Time and Space Complexity?* arXiv. https://arxiv.org/abs/2503.15242 ; https://arxiv.org/html/2503.15242v2

Termination

19. Leijen (2014, by the arXiv identifier). *Koka: Programming with Row-polymorphic Effect Types*. https://arxiv.org/pdf/1406.2061
20. Koka project (author not stated in the part read). *The Koka Programming Language*. https://koka-lang.github.io/koka/doc/book.html
21. F\* tutorial (author not stated). *Divergence, or Non-Termination*. https://fstar-lang.org/tutorial/book/part4/part4_div.html
22. Idris 2 documentation (author not stated). *Theorem Proving*. https://idris2.readthedocs.io/en/latest/tutorial/theorems.html
23. Agda documentation (author not stated). *Termination Checking*. https://agda.readthedocs.io/en/latest/language/termination-checking.html
24. Lean language reference (author not stated). *Recursive Definitions*. https://lean-lang.org/doc/reference/latest/Definitions/Recursive-Definitions/
25. Rocq reference manual 9.0 (author not stated). *Inductive types and recursive functions*. https://rocq-prover.org/doc/V9.0.0/refman/language/core/inductive.html
26. Dafny documentation (author not stated). *Termination*, online tutorial. https://dafny.org/dafny/OnlineTutorial/Termination
27. LLVM project (author not stated). *LLVM Language Reference Manual*, function attributes. https://llvm.org/docs/LangRef.html
28. Turner (2004). *Total Functional Programming*. Journal of Universal Computer Science 10(7). https://www.jucs.org/jucs_10_7/total_functional_programming/jucs_10_07_0751_0768_turner.pdf
29. Lee, Jones, Ben-Amram (year not on the copy). *The Size-Change Principle for Program Termination*. Copy hosted by a university course: https://khoury.northeastern.edu/~pete/courses/Formal-methods/2008-Fall/readings/lee01sizechange.pdf
30. Starlark project (author not stated). *Starlark Language Specification*. https://github.com/bazelbuild/starlark/blob/master/spec.md

Targets

31. Dafny reference manual (author not stated). *Supported features by target language*; §1. https://github.com/dafny-lang/dafny/blob/master/docs/DafnyRef/Features.md ; https://dafny.org/latest/DafnyRef/DafnyRef
32. Chakarov, Geldenhuys, Heck, Hicks, Huang, Jaloyan, Joshi, Leino, Mayer, McLaughlin and 28 more names on the page (2025). *Formally Verified Cloud-Scale Authorization*. ICSE 2025. https://www.amazon.science/publications/formally-verified-cloud-scale-authorization ; https://cdn.amazon.science/bb/40/22ac44f84f6d8eb625ac9666a00f/formally-verified-cloud-scale-authorization.pdf
33. Mayer, Madge, Laddad, Somayyajula, Tristan (2025). *Performant, Readable and Interoperable Rust from Dafny*. Dafny workshop at POPL 2025. https://popl25.sigplan.org/details/dafny-2025-papers/14/Performant-Readable-and-Interoperable-Rust-from-Dafny
34. Haxe documentation (author not stated). *Compiler targets*; manual, *Overflow*. https://haxe.org/documentation/introduction/compiler-targets.html ; https://haxe.org/manual/types-overflow.html
35. Kotlin documentation (author not stated). *Supported platforms*; *Interoperability with Swift/Objective-C*; *Swift export*. https://kotlinlang.org/docs/multiplatform/supported-platforms.html ; https://kotlinlang.org/docs/native-objc-interop.html ; https://kotlinlang.org/docs/native-swift-export.html
36. Fable documentation (author not stated). https://fable.io/docs/ ; https://fable.io/docs/javascript/compatibility.html
37. ReScript documentation (author not stated). *Introduction*. https://rescript-lang.org/docs/manual/latest/introduction
38. PureScript documentation (author not stated). *Alternate backends*. https://github.com/purescript/documentation/blob/master/ecosystem/Alternate-backends.md
39. Nim documentation (author not stated). *Nim Backend Integration*. https://nim-lang.org/docs/backends.html
40. jsii documentation (author not stated). https://aws.github.io/jsii/
41. UniFFI user guide (author not stated). https://mozilla.github.io/uniffi-rs/latest/
42. WASI project (author not stated). *Roadmap*; repository README. https://wasi.dev/roadmap ; https://github.com/WebAssembly/WASI
43. Hayes, Wuyts (2026). *WASI 0.3 Launched*. Bytecode Alliance. https://bytecodealliance.org/articles/WASI-0.3
44. Gregory (2026). *The Road to Component Model 1.0*. Bytecode Alliance. https://bytecodealliance.org/articles/the-road-to-component-model-1-0
45. Component Model documentation (author not stated). *WIT reference*; *language support*. https://component-model.bytecodealliance.org/design/wit.html ; https://component-model.bytecodealliance.org/language-support.html
46. Rust project goals 2026 (author not stated; owners named include Crichton and Wuyts). *Wasm components*. https://goals.rust-lang.org/2026/wasm-components.html
47. Spin project site (author not stated). https://spinframework.dev/
48. Bytecode Alliance (author not stated). *About*. https://bytecodealliance.org/about

Bootstrapping

49. Cassano, Gouwar, Nguyen, Nguyen, Phipps-Costin, Pinckney, Yee, Zi, Anderson, Feldman, Guha, Greenberg, Jangda (2022). *MultiPL-E: A Scalable and Extensible Approach to Benchmarking Neural Code Generation*. arXiv. https://arxiv.org/abs/2208.08227
50. Cassano, Gouwar, Lucchetti, Schlesinger, Freeman, Anderson, Feldman, Greenberg, Jangda, Guha (2023). *Knowledge Transfer from High-Resource to Low-Resource Programming Languages for Code LLMs*. OOPSLA 2024. https://arxiv.org/abs/2308.09895v4 ; https://arxiv.org/html/2308.09895v6
51. Roziere, Zhang, Charton, Harman, Synnaeve, Lample (2021). *Leveraging Automated Unit Tests for Unsupervised Code Translation*. arXiv. https://arxiv.org/abs/2110.06773
52. Giagnorio, Martin-Lopez, Bavota (2025). *Enhancing Code Generation for Low-Resource Languages: No Silver Bullet*. ICPC 2025. https://arxiv.org/abs/2501.19085
53. Shen, Cheng, Yang, Zhang, Wu, Hu (2026, by the arXiv identifier). *Bridging the Knowledge Void: Inference-time Acquisition of Unfamiliar Programming Languages for Coding Tasks*. https://arxiv.org/html/2602.06976v1
54. Cheng, Liu, Li, Wu, Jiang, Zhang (2026). *Can LLM Coding Assistants Support Emerging Programming Languages? An Empirical Study on Cangjie*. ESEM 2026. https://drops.dagstuhl.de/storage/00lipics/lipics-vol394-esem2026/LIPIcs.ESEM.2026.44/LIPIcs.ESEM.2026.44.pdf
55. Sharma, Chopra (2026). *EsoLang-Bench: Evaluating Genuine Reasoning in Large Language Models via Esoteric Programming Languages*. arXiv. https://arxiv.org/abs/2603.09678
56. Sharma, Thorat, Chopra (2026). *Frontier Coding Agents Use Metaprogramming to Adapt to Unfamiliar Programming Languages*. arXiv. https://arxiv.org/abs/2606.10933
57. Pan, Ibrahimzada, Krishna, Sankar, Wassi, Merler, Sobolev, Pavuluri, Sinha, Jabbarvand (2023). *Lost in Translation: A Study of Bugs Introduced by Large Language Models while Translating Code*. arXiv. https://arxiv.org/abs/2308.03109
58. Yang, Takashima, Paulsen, Dodds, Kroening (2024). *VERT: Verified Equivalent Rust Transpilation with Large Language Models as Few-Shot Learners*. arXiv. https://arxiv.org/abs/2404.18852
59. Eniser, Zhang, David, Wang, Christakis, Paulsen, Dodds, Kroening (2024). *Towards Translating Real-World Code with LLMs: A Study of Translating to Rust*. arXiv. https://arxiv.org/abs/2405.11514 ; https://arxiv.org/html/2405.11514v3
60. Zhang, David, Wang, Paulsen, Kroening (2024). *Scalable, Validated Code Translation of Entire Projects using Large Language Models*. arXiv. https://arxiv.org/abs/2412.08035
61. Shetty, Jain, Godbole, Seshia, Sen (2024). *Syzygy: Dual Code-Test C to (safe) Rust Translation using LLMs and Dynamic Analysis*. arXiv. https://arxiv.org/abs/2412.14234
62. Ibrahimzada, Ke, Pawagi, Abid, Pan, Sinha, Jabbarvand (2024). *AlphaTrans: A Neuro-Symbolic Compositional Approach for Repository-Level Code Translation and Validation*. arXiv. https://arxiv.org/abs/2410.24117
63. Khatry, Zhang, Pan, Wang, Chen, Durrett, Dillig (2025). *CRUST-Bench: A Comprehensive Benchmark for C-to-safe-Rust Transpilation*. arXiv. https://arxiv.org/abs/2504.15254
64. Farrukh, Coskun, Palit, Polychronakis (2026). *ORBIT: Guided Agentic Orchestration for Autonomous C-to-Rust Transpilation*. arXiv. https://arxiv.org/abs/2604.12048
65. Okhravi, Ogden, Luther, McQuoid, Mak, Burow (2026). *TRACTOR Benchmark for Evaluating C to Rust Translators*. arXiv. https://arxiv.org/abs/2609.25121
66. DARPA (author not stated). *TRACTOR: Translating All C to Rust*, program page. https://www.darpa.mil/research/programs/translating-all-c-to-rust
67. Zhou, Alon, Xu, Wang, Jiang, Neubig (2022). *DocPrompting: Generating Code by Retrieving the Docs*. arXiv. https://arxiv.org/abs/2207.05987
68. Su, Jiang, Lai, Wu, Shi, Liu, Liu, Yu (2024). *EVOR: Evolving Retrieval for Code Generation*. arXiv. https://arxiv.org/abs/2402.12317
69. Liu, Pandit, Ye, Choi, Durrett (2024). *CodeUpdateArena: Benchmarking Knowledge Editing on API Updates*. arXiv. https://arxiv.org/abs/2407.06249
70. Misra, Islah, May, Rauby, Wang, Gehring, Orvieto, Chaudhary, Muller, Rish, Kahou, Caccia (2025). *GitChameleon 2.0: Evaluating AI Code Generation Against Python Library Version Incompatibilities*. arXiv. https://arxiv.org/abs/2507.12367
71. Howard (2024). *The /llms.txt file*, proposal. https://llmstxt.org/
72. Deniz (2026). *Context7 vs Static LLM Knowledge: Benchmarking Coding Assistants in Air-Gapped Environments*. Upstash blog. https://upstash.com/blog/context7-vs-static-llm-knowledge-benchmarking-coding-assistants

Standards

73. WebAssembly Community Group (author not stated). *WebAssembly W3C Process*, phases; specification repository README. https://github.com/WebAssembly/meetings/blob/main/process/phases.md ; https://github.com/WebAssembly/spec
74. Ecma TC39 (author not stated). *The TC39 Process*. https://tc39.es/process-document/
75. Ecma TC39 (author not stated). *test262*, README. https://github.com/tc39/test262
76. MacFarlane (2024). *CommonMark Spec*, version 0.31.2. https://spec.commonmark.org/0.31.2/
