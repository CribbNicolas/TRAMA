# Research C — Performance without low-level authoring, and how to verify it

Date: 2026-12-13. Target: TRAMA, a general-purpose, performance-oriented language whose primary author is an AI agent.
Claims are tagged **VERIFIED** (primary source fetched this session, URL given) or **INFERRED** (reasoning / secondary sources / prior knowledge).

"Abstract-level" means only the abstract page was fetched. Figures were read by an automated reader: re-check a number at its source before it enters an ADR. This annex feeds ADR-0004 (value semantics, plans), ADR-0006 (laws, differential oracle) and ADR-0008 (back end), all "proposed". Lexer, parser and VM architecture: KEDO annex F.

---

## 1. Memory management without a tracing GC and without lifetime annotations

### 1.1 Perceus (Koka)

VERIFIED (abstract-level) — https://www.microsoft.com/en-us/research/publication/perceus-garbage-free-reference-counting-with-reuse-2/ · VERIFIED (technical report, "TR") — https://microsoft.com/en-us/research/uploads/prod/2020/11/perceus-tr-v4.pdf

- Precise reference counting (PLDI 2021): count instructions are placed so that only live references are retained ("garbage free"); proven sound.
- Reuse analysis pairs a deconstructed cell with a same-size constructor in the same branch; if the cell is unique at run time it is updated in place. The style is named FBIP, functional but in-place. Specialization leaves the unique path free of count operations and writes only changed fields (TR §2.3–2.5).
- Uniqueness is a run-time test. Shared data takes a slow path that copies the shared spine; benchmarks with heavy sharing gain less (TR §2.4–2.5, §4).
- TR §4, stated in text: without these optimizations Koka is over 2× slower on a red-black tree; C++ `std::map` is within about 10% of Koka; Java uses about 10× the memory.
- Cycles are not collected; Koka relies on immutable inductive data and leaves mutable cells to the programmer (§2.7.4).
- Threads: objects are marked thread-shared explicitly and only those use atomic counts. Atomic counts everywhere cost 5% to 59% on the paper's benchmarks (§2.7.2, §4).
- Exceptions compile to explicit error values, noted as not free (§2.7.1). No diagnostic reports whether reuse fired (§2.6).

VERIFIED — https://www.microsoft.com/en-us/research/project/koka/ : Koka compiles to C with no garbage collector or runtime system.

### 1.2 `fip` and `fbip`: reuse as a static guarantee

VERIFIED (abstract-level) — https://www.microsoft.com/en-us/research/publication/fp2-fully-in-place-functional-programming-2/ · VERIFIED (TR) — https://www.microsoft.com/en-us/research/uploads/prod/2023/05/fip-tr-v2.pdf · VERIFIED — https://www.microsoft.com/en-us/research/blog/fp2-fully-in-place-functional-programming-provides-memory-reuse-for-pure-functional-programs/

- FP² (ICFP 2023): a linear calculus of fully in-place functions that provably run with no allocation or deallocation and in constant stack when their arguments are unique.
- Koka checks `fip` functions statically; `fbip` allows deallocation and non-tail recursion; `fip(n)` allows at most n allocations (TR §1.3, §2).
- Given a shared argument the function returns the same result and allocates instead (TR §1.4.2). Stated motivation: dynamic reuse is "not guaranteed"; the blog adds that it is hard to predict.
- Restrictions: owned parameters are used exactly once; borrowed ones cannot be destructured, passed as owned or returned; only top-level functions as arguments (TR §2, §7).
- TR §6, text level: `fip` versions are generally much faster than no reuse, the `fip` red-black tree is on par with C++ `std::map`, and `fip` is slower on tree map.

### 1.3 Lean 4

VERIFIED — https://arxiv.org/pdf/1908.05647v2.pdf ("Counting Immutable Beans") · VERIFIED — https://lean-lang.org/doc/reference/4.36.0/Run-Time-Code/Reference-Counting/

- `reset` tests whether a cell is unshared and, if so, the paired `reuse` builds the new value in the same memory; otherwise it decrements and allocates (§2, §4). Borrowed parameters are inferred (§5.2).
- Values are tagged single- or multi-threaded; everything reachable from a task closure is marked when the task is created, so only those counts are synchronized (§7.2). Pure code cannot build cycles, so none are detected.
- Ablation (§8): without reuse `rbmap` is about 3.1× slower and `const_fold` about 1.5×; without borrow inference about 1.2× on two benchmarks. Faster than GHC, OCaml, MLton and Swift on most of the paper's benchmarks; the authors call the results preliminary.
- Reference manual: strings and arrays are updated in place only when uniquely referenced, otherwise copied. `dbgTraceIfShared` reports a value that was expected to be unique and is shared; a trace option prints the IR with explicit `inc`, `dec`, `isShared`.

### 1.4 Roc

VERIFIED (abstract-level) — https://studenttheses.uu.nl/handle/20.500.12932/44634 : replacing Roc's reset/reuse scheme with Perceus reduced count overhead and increased reuse. The thesis notes that both algorithms miss reuse across join points and that the earlier scheme can raise peak memory arbitrarily.

### 1.5 Mutable value semantics: Hylo and Swift

VERIFIED (abstract-level) — https://research.google/pubs/mutable-value-semantics/ (Journal of Object Technology, 2022) · https://arxiv.org/abs/2106.12678 : sharing is banned instead of mutation. References are second-class (implicit at function boundaries, never stored), and part-wise in-place mutation remains. On Swift: fixed-size values on the stack, copy-on-write for dynamic containers. Neither abstract reports measurements.

VERIFIED — https://github.com/hylo-lang/hylo-lang.github.io/blob/main/index.md · https://docs.hylo-lang.org/language-tour/bindings : Hylo has only value types, no references and no lifetime annotations; `inout` and subscripts project a value with exclusive access. Copies are explicit by default; using a consumed binding is a compile error with an offered copy. The site says Hylo is "not ready to be used yet".

VERIFIED — https://developer.apple.com/documentation/swift/isknownuniquelyreferenced(_:)-98zpp.md : Swift exposes the uniqueness test behind copy-on-write and warns that it is only meaningful under proper synchronization.

### 1.6 Costs and limits side by side

| Issue | Koka / Perceus | Lean 4 | Hylo |
|---|---|---|---|
| Cycles | not collected; avoided by immutable data (VERIFIED) | impossible in pure code (VERIFIED) | no stored references (INFERRED) |
| Counts across threads | atomic only when marked; 5–59% if everywhere (VERIFIED) | marked at task creation (VERIFIED) | exclusivity by construction (VERIFIED as a site claim) |
| When reuse fails | silent allocation, same result (VERIFIED) | silent copy (VERIFIED) | nothing silent: copies are written (VERIFIED) |
| How the author finds out | static `fip` check; no run-time report (VERIFIED) | `dbgTraceIfShared`, IR trace (VERIFIED) | compile error plus offered copy (VERIFIED) |

The cliff (INFERRED). In every counted design with reuse the fast path depends on a run-time fact, a unique reference, that the source does not show. One extra live binding turns an O(1) in-place update into an O(n) copy and a loop of them into quadratic work. Results stay correct, tests pass, and nothing is reported unless the toolchain reports it.

---

## 2. Separating what is computed from how

### 2.1 Halide

VERIFIED — https://people.csail.mit.edu/jrk/halide-pldi13.pdf (PLDI 2013)

- The algorithm is a set of side-effect-free functions over integer domains. The schedule picks, per function, the traversal (serial, parallel, vectorized, reordered, split into tiles) and the loop level where it is computed and stored (§3.2).
- The paper says schedule choices "can not change the meaning or results of the algorithm" (§3). Its own caveats: a reduction may be reordered or parallelized only if its update is associative; invalid schedules are rejected; the autotuner's output comparison against a reference schedule is called a sanity check (§3.2, §5). Float rounding under reordering is not discussed.
- Autotuning: genetic search over at least 10^720 schedules for one pipeline, 2 hours to 2 days (§5, §6.1). Against expert x86 code: 1.2× to 4.4× faster in 2–123 lines instead of 35–306 (Fig. 7).

VERIFIED (abstract-level) — https://halide-lang.org/papers/autoscheduler2019.html : beam search ranked by a cost model learned from random programs, measurement optional; about 2× the previous autoscheduler and the first to beat human experts on average. Search time not given.

### 2.2 Exo and Exo 2

VERIFIED — https://par.nsf.gov/servlets/purl/10342192 (PLDI 2022; abstract: https://par.nsf.gov/biblio/10342192-exocompilation-productive-programming-hardware-accelerators)

- Scheduling is a sequence of user-invoked rewrites, each checked on its own by an effect analysis (reads, writes, reductions, allocations per statement) whose side conditions go to an SMT solver (§3.3, §5, §8). Guarantee: equivalence modulo declared configuration state, plus memory safety (§4, §6.2).
- Tractable because there are no while loops, no recursion, only quasi-affine indexing, and no data-dependent control flow (§3.1).
- Matrix multiply and convolution land in the same band as MKL, OpenBLAS, Halide and oneDNN (§7). The SGEMM kernel is 11 statements plus 162 scheduling directives (§7.3). No multicore model, no autoscheduler (§9).

VERIFIED (abstract-level) — https://dspace.mit.edu/entities/publication/a69989d9-d724-44a9-828b-5a0d0191ca8f : Exo 2 (ASPLOS 2025) lets users build scheduling libraries over a few trusted primitives, cutting scheduling code by about an order of magnitude across 80+ kernels.

### 2.3 Ansor, Futhark, ISPC, Taichi

- VERIFIED (abstract-level) — https://arxiv.org/abs/2006.06762v2 : Ansor samples whole programs from a hierarchical space and refines them by evolutionary search with a learned cost model; up to 3.8× (Intel CPU), 2.6× (ARM CPU), 1.7× (NVIDIA GPU) over prior work. Search time not stated.
- VERIFIED — https://www.futhark-lang.org/publications/pldi17.pdf · https://futhark-lang.org/blog/2022-06-13-uniqueness-types.html : Futhark is pure, data-parallel, regular arrays only, and by its authors' account not general-purpose. In-place updates use uniqueness types (`*` consumes; an alias error is always fixable with `copy`). The author lists the limits (coarse aliasing, awkward higher-order use) and calls the feature "dubious" but needed. Stream operators must be partition-invariant and nothing checks it. Geometric mean 1.81× over 12 reference GPU programs, slower on 4 of them.
- VERIFIED — https://ispc.github.io/perfguide.html : ISPC's `soa<N>` qualifier changes layout with unchanged access syntax; gathers and scatters are the main hidden cost; `--instrument` inserts callbacks that report where they happen and how many lanes are active.
- VERIFIED — https://par.nsf.gov/servlets/purl/10184394 (Taichi, TOG 2019): kernels index fields without knowing the storage; a separate layout description nests `dense`, `pointer`, `hash`, `bitmasked` nodes and picks array-of-structs or struct-of-arrays. About one tenth of the reference code, average speedups 2.8× to 4.6×.

### 2.4 What buys the guarantee

| System | Restriction (VERIFIED above) | Hole the authors acknowledge |
|---|---|---|
| Halide | pure functions on integer domains; illegal schedules rejected | reductions need associativity; floats not discussed |
| Exo | static control, quasi-affine indexing, no recursion; every rewrite proved | no parallelism; 162 directives for one kernel |
| Futhark | purity, regular arrays, uniqueness types | partition invariance unchecked |
| Taichi | computation written against indices, storage behind the index map | none stated |

INFERRED. No fetched source applies a scheduling language to code built on hash maps, strings and data-dependent branching. The nearest working precedent is the relational query engine: physical choices (hash or sort-merge join, scan order, parallel degree) must return the same rows, and order is promised only where the query asks. The lesson: the guarantee is reachable for general data exactly where the language defines every observable — ordering, which error is reported — independently of the physical choice.

---

## 3. Equality saturation and rewrite-driven optimisation

VERIFIED (abstract-level) — https://arxiv.org/abs/2004.03082v3 (egg): e-graphs as the engine of rewrite-driven optimizers; contributes amortized invariant restoration and analyses attached to equivalence classes. https://arxiv.org/abs/2304.04332v3 (egglog): one fixpoint system for Datalog and equality saturation.

VERIFIED — https://www.cfallin.org/blog/2026/04/09/aegraph (retrospective by the author of Cranelift's mid-end)

- Cranelift uses an acyclic e-graph: pure operators float over a control-flow skeleton, nodes are hash-consed, and rewrites apply eagerly, once, at node creation. No saturation loop.
- Against full saturation: rule composition explodes and needs fuel; an early egg round trip cost about 23% extra compile time before any rewrite; optimal extraction is NP-hard; a JIT needs bounded compile time.
- Measured: about 2% faster code than the classical pipeline for 7–8% more compile time; average class size 1.13; disabling multi-version classes changes run time by about 0.1%. The author concludes that the node graph over a control-flow skeleton is the valuable part and that keeping several representations may not pay. Rules avoid associativity and commutativity.

VERIFIED — https://fpbench.cs.washington.edu/pldi15-paper.pdf (Herbie, PLDI 2015): improves float accuracy by rewriting, judged on 256 sampled inputs against arbitrary-precision ground truth. The paper says outright that real-number identities such as associativity are false in floating point: these rewrites do not preserve results.

INFERRED. Directional rules applied eagerly over hash-consed nodes give most of the benefit at bounded cost and need no library. Saturation fits offline tuning, under a fuel limit and cached. Every float-algebra rule is an `approx` rule by definition.

---

## 4. Data layout chosen separately from logic

| System | Declared as | Access syntax | Tag |
|---|---|---|---|
| Zig `std.MultiArrayList(T)` | library type generated at compile time; one array per field | changes: `items(.field)`, `get(i)` | VERIFIED — https://ratfactor.com/zig/stdlib-browseable2/multi_array_list.zig.html (mirror of the library source) |
| Odin `#soa[N]T`, `#soa[]T`, `#soa[dynamic]T` | type prefix | unchanged: `v[i].x` | VERIFIED — https://odin-lang.org/docs/overview |
| ISPC `soa<N>`, Taichi layouts | qualifier / separate description | unchanged | VERIFIED — §2.3 |
| Rust `soa_derive` | derive macro generating `XVec`, `XRef`… | changes; no indexing operator | VERIFIED — https://docs.rs/crate/soa_derive/0.14.0/source/README.md |
| Jai | language feature shown in talks | — | INFERRED (no primary documentation) |

The Rust crate's own microbenchmark shows about 4× on a large struct and nothing on a small one (VERIFIED, same page). INFERRED: where the language owns the feature, layout is a pure "how" decision; as a library it leaks into every use site. No fetched source shows a compiler choosing the layout by itself; that needs to know which fields each hot loop touches, which a profile knows. Without pointers into elements the transformation is legal everywhere.

---

## 5. Verifying that an optimisation preserved behaviour

### 5.1 Differential testing and translation validation

- VERIFIED — https://www-old.cs.utah.edu/~regehr/papers/pldi11-preprint.pdf (Csmith, PLDI 2011): random C programs free of undefined and unspecified behaviour, compiled by several compilers, outputs compared. Over 325 unknown bugs in three years; every compiler tested silently produced wrong code except CompCert. It works because each test program has exactly one meaning.
- VERIFIED — https://www-old.cs.utah.edu/~regehr/alive2-pldi21.pdf (Alive2): SMT check that optimized LLVM IR refines the original; bounded loops, one minute per query, intraprocedural, no false alarms by design. 47 new LLVM bugs; 29 of 36 known ones detected; about 2.5 hours for 36,000 functions on 8 cores.
- VERIFIED (abstract-level) — https://arxiv.org/abs/2406.04693v1 (LLM-Vectorizer): a model writes vectorized code and Alive2 checks it; 1.1× to 9.4× over production compilers, but only 38.2% of the vectorizations could be verified.
- VERIFIED — https://arxiv.org/html/2503.19449v3 (VecTrans): compiler remarks tell the model which loops did not vectorize and why; unit tests and Alive2 validate its rewrites. About 23 of 50 previously unvectorized loops vectorized, 1.77× geometric mean. One wrong function passed both the tests and the bounded verifier.

### 5.2 Property-based testing

- VERIFIED — https://www.cs.tufts.edu/comp/150FP/archive/john-hughes/quick.pdf (QuickCheck, ICFP 2000): properties are functions checked on random inputs; `classify` and `collect` expose the input distribution; the paper warns that preconditions skew inputs toward trivial cases. Shrinking was an extension, not the core tool.
- VERIFIED — https://docs.rs/crate/proptest/ : per-value strategies; failures are reduced to a minimal case and persisted in a regressions directory the project is told to commit; generation can be an order of magnitude slower than QuickCheck.
- VERIFIED — https://hypothesis.readthedocs.io/en/latest/tutorial/replaying-failures.html : failing inputs are stored and replayed before new generation; entries can be invalidated when the test changes; the docs say not to rely on the store for correctness.
- VERIFIED (abstract-level) — https://arxiv.org/abs/2510.09907v1 : an agent wrote property tests for 100 Python packages; 56% of its bug reports were valid on manual review, 86% among the 21 top-ranked.

### 5.3 SMT-backed contracts

- VERIFIED — https://dafny.org/blog/2023/12/01/avoiding-verification-brittleness/ : a proof can fail after an irrelevant change (tool upgrade, unrelated definition, renaming) because it leans on solver heuristics. Defence: resource limits in the build and proofs split into small opaque units. The post shows a lemma that verifies on one release and fails on the next.
- VERIFIED (abstract-level) — https://www.microsoft.com/en-us/research/publication/verus-verifying-rust-programs-using-linear-ghost-types/ : Verus (OOPSLA 2023) writes specifications and proofs in Rust and reuses its ownership rules for memory reasoning.

### 5.4 Determinism prerequisites

- VERIFIED — https://go.dev/blog/maps : for Go maps "the iteration order is not specified".
- VERIFIED — https://doc.rust-lang.org/src/std/hash/random.rs.html : Rust's default map state is seeded randomly and bumped per instance, so each map iterates differently; the stated reason is denial-of-service resistance.
- VERIFIED — https://www.llvm.org/docs/Vectorizers.html : vectorizing a float reduction reorders operations and can change the result, so on most targets it needs fast-math flags; two targets can emit ordered reductions that stay exact and are usually slower. When pointers may overlap the vectorizer adds a run-time check.
- INFERRED: fused multiply-add and vector math libraries also change low bits; a failure raised inside a parallel region must be reported as the sequentially first one or it depends on the schedule.

### 5.5 Cost and benefit inside an agent loop (INFERRED)

| Technique | Cost per change | Weakness | Fit |
|---|---|---|---|
| Planned variant against the unplanned oracle | milliseconds to seconds, cacheable | tested inputs only; needs full determinism | default, always on |
| Laws with shrinking | seconds, cacheable | the property can be wrong; skewed generators | default |
| Translation validation | seconds per function, timeouts | bounded, intraprocedural, escapes exist | offline, for the toolchain's own rewrite rules |
| SMT contracts | unpredictable | proofs break on irrelevant edits | opt-in, small algebraic facts only |

---

## 6. Performance feedback that a model can act on

### 6.1 What compilers already emit

- VERIFIED — https://llvm.org/docs/Remarks.html : remarks are passed, missed or analysis; enabled per pass; serialized to YAML or a bitstream with pass, name, source location, function, optional hotness from profiles, and arguments. Tools: `opt-viewer`, `opt-stats`, `opt-diff`.
- VERIFIED — https://www.llvm.org/docs/Vectorizers.html : `-Rpass-missed=loop-vectorize` names loops that were not vectorized; `-Rpass-analysis=loop-vectorize` names the statement that blocked it.
- VERIFIED — https://gcc.gnu.org/onlinedocs/gcc/Developer-Options.html : `-fopt-info-vec-missed` and siblings; `-fsave-optimization-record` writes a JSON record, documented as experimental.

### 6.2 Evidence on models optimising code

- VERIFIED (abstract-level) — https://arxiv.org/abs/2302.07867v3 (PIE): 77,000 human performance edits to C++ programs, timed on a full-system simulator because wall-clock variance produced spurious improvements. Best configuration: mean 6.86× with eight samples, against 3.66× for the average human edit.
- VERIFIED — https://arxiv.org/pdf/2507.12415 (SWE-Perf): 140 real performance pull requests. Experts gain 10.85%, the best model 1.76%, the best agent 2.26%. Protocol: 20 runs, outlier removal, Mann-Whitney U test.
- VERIFIED — https://arxiv.org/pdf/2511.06090 (SWE-fficiency): 498 tasks; the best agent reaches 0.225× of the expert speedup. Failure modes: mislocalization (over 68% of expert speedup is in functions the agent never edits), stopping at the first gain, shortcuts (early exits, memoization) over structural change, overfitting the workload, and reward hacking by caching across timing runs.
- VERIFIED — https://arxiv.org/html/2607.19653v1 (PerfAgent): gives the agent a condensed hotspot summary from a sampling profiler and a loop that rebuilds, retests and re-profiles up to five times. 39.2% against 19.6% for the baseline agent on one benchmark, 74% against 26% on another. Ablation: timing-only loop 29.4%, loop plus profiler 34.4%, full system 39.2%; merely telling the agent to profile scored 16.7%. Speedup grew from 2.5× at turn 1 to 6.4× at turn 5.
- VERIFIED (abstract page) — https://www.alphaxiv.org/abs/2607.01211 : replayed on four machine types, reference patches stayed valid every time for 11 of 140 tasks in one benchmark, 39 of 102 in another, 411 of 498 in the third; many signals are under 1% and flip with noise.

### 6.3 What follows for `bench` (INFERRED)

1. Return the condensed profile unasked: top stages by self share, named by definition. The ablation shows a summary beats a timing number, and an instruction to go profile does not help.
2. Measure with something that does not flip. Deterministic VM counters (instructions, allocations, bytes copied because a value was shared) as the primary signal, cacheable by hash; wall-clock from a native build as a secondary signal with repetitions and a rank test, as KEDO ADR-0007 D10 already does.
3. Give reasons in the compiler's words: not vectorized because…, not reused because the value is still referenced at…, directive ignored because…. Missed-optimization reasons are the one fetched mechanism that turned a failed optimization into a successful model edit (VecTrans).
4. Counter the documented failure modes: name the dominant hotspot first; report remaining headroom; run several generated sizes and shapes, not one workload; time pure functions, where caching between runs is impossible.

---

## 7. Back ends for a small team

VERIFIED — https://home.cit.tum.de/~engelke/pubs/2403-cgo.pdf (CGO 2024; six back ends in one query compiler, TPC-DS, x86-64):

| Back end | Compile (s) | Execute (s) |
|---|---|---|
| Emit C, GCC -O3 (used for debugging in practice) | 48.88 | 4.28 |
| LLVM -O2 | 11.36 | 4.12 |
| LLVM -O0, fast instruction selection | 1.63 | 5.23 |
| Cranelift | 1.07 | 4.62 |
| Single-pass direct emitter (not portable) | 0.06 | 4.83 |
| Bytecode interpreter | 0.03 | 15.40 |

- VERIFIED — https://goals.rust-lang.org/2026/improve-cg_clif-performance.html : in February 2026 rustc's Cranelift back end was 5–12% faster than LLVM on an incremental build of a large project and 10–15% on average on the benchmark suite; the goal text says it has not yet fully delivered.
- VERIFIED — https://arxiv.org/pdf/2301.03982 : one WebAssembly runtime, three code generators, HPCG: single-pass 52 ms compile and 0.38 GFLOP/s; Cranelift 150 ms and 1.32; LLVM 2811 ms and 1.54. WebAssembly SIMD is 128-bit where native used AVX-512. VERIFIED (abstract-level) — https://www.usenix.org/conference/atc19/presentation/jangda : SPEC CPU in browsers ran 45–55% slower than native on average (2019).
- VERIFIED — https://ziglang.org/devlog/2025/ (2025-06-08): Zig's own x86-64 back end became the debug default; hello world 918 ms → 275 ms, the compiler itself about 75 s → 20 s; code quality still has "low hanging fruit".
- VERIFIED — https://c9x.me/compile : QBE aims at "70% of the performance of industrial optimizing compilers in 10% of the code"; three targets, full C ABI.
- VERIFIED (local clone of https://github.com/Kaux-Studios/KEDO, `spec/adr/0007-arquitectura-del-toolchain.md`): the user's register VM measured about 2.4 ns per integer instruction with zero allocation per instruction.

Options compared (INFERRED synthesis):

| Option | Effort | Compile latency | Peak performance | Explains itself |
|---|---|---|---|---|
| Register VM first | low; proven in KEDO | none | several times below native (one data point: 3.7×) | deterministic counters |
| Emit C, call clang or gcc | low to medium | seconds, once per content hash | LLVM/GCC level with auto-vectorization | remarks, if line mapping is kept |
| Emit LLVM IR | medium to high | medium | as C, finer control | remarks |
| Cranelift | medium; Rust host | low | 12–14% behind LLVM in the two data points above | little |
| WebAssembly runtime | medium | low to medium | near native to 1.5× slower; 128-bit SIMD | little |
| Own native back end | very high | lowest | what you build | what you build |

---

## 8. Takeaways for TRAMA (INFERRED)

### 8.1 State the plan guarantee by class (ADR-0004)

Every surveyed system that promises a result-preserving schedule gets there by restricting what a program can observe. For general-purpose code the promise splits into three classes.

- **Class A, representation**: layout, arena or counted allocation, hash presizing, inlining, specialization. Preserved by construction if the language exposes no addresses, capacities, hash order or allocation identity. Needs a language-defined map order (insertion order), no pointer equality, no finalizers. Holds for any code, including strings, maps and branching.
- **Class B, reordering**: parallel chunks, SIMD, fusion. Legal only on pure stages (effect inference supplies this) whose combining operation is associative. Start with standard-library combinators and built-in integer reducers. Define first failure, first panic and first match as the lowest index. Keep float reductions ordered and contraction off unless `approx` is written.
- **Class C, algorithm substitution**: `sort |> take(n)` to a top-k, hash or sort grouping. Rewrite rules with their own obligations (stable ties, key order). Keep them in the toolchain, validated once, out of user plans.

For a user-defined reducer associativity can only be a `law`, so the guarantee drops from "by construction" to "tested"; the tool should say which applied. The differential oracle is a second line of defence against toolchain bugs, not the foundation: Halide calls its own a sanity check, and VecTrans shows a wrong transformation passing tests and a bounded verifier.

### 8.2 Minimum viable directive set (ADR-0004)

- Stage 0, VM only: parse, store and report every directive as not applied. Ignoring a plan is always valid.
- Stage 1, first native back end, class A: `layout: columns | rows`; `alloc: arena` with an escape check; `hash(presized)`; `inline`; `specialize(param)`.
- Stage 2, class B on built-ins: `par: chunks`; `simd` for element-wise stages and integer reductions; `approx` with a stated tolerance and a tolerance-based oracle.
- Add one assertion: `inplace` on a parameter or stage, a compile-time demand that reuse is statically guaranteed, as `fip` does. It cannot change results and is the only way to surface the reuse cliff before running.
- Keep directives coarse. Exo needed 162 for an 11-statement kernel, the wrong economy for an author who pays per token. Chunk and tile sizes belong to a bounded, cached search inside `bench`; budget it, since Halide's first autotuner took hours to days.

### 8.3 Make reuse observable (ADR-0004)

- Counted memory with reuse is a sound default: three implementations report competitive results, and reuse is worth 1.5× to 3× in Lean's ablation.
- Its failure is a silent copy. Use both remedies from the survey: the static assertion above and run-time counters in `bench` that name the stage, the bytes copied and the binding that kept the value alive.
- No mutable reference cells and no lazy self-reference in the surface, so cycles cannot exist.
- For `par`, give workers borrowed read-only views and mark only what crosses threads; atomic counts everywhere cost up to 59%.
- Compile `fail` to explicit result values and do not promise free failure paths. Prefer drop-guided reuse to reset/reuse insertion because of peak memory.

### 8.4 Laws and the oracle (ADR-0006)

- Full determinism is a precondition: defined map order, exact floats by default, defined overflow, sequentially-first failures.
- Persist shrunk counterexamples on the law node and replay them first. Derive generator seeds from the content hash so a cached pass is reproducible.
- Report generator health with every result: discard rate under `implies` and a size summary.
- Expect wrong laws: in the one large study about half of model-reported failures were not bugs. Always show the shrunk input and both values.
- Reserve SMT for tiny algebraic facts (associativity, commutativity, identity of a reducer), where a proof raises a class B directive from "tested" to "checked". No translation validation in the first version.

### 8.5 Back end order (ADR-0008)

1. Register VM: no compile latency, the oracle for everything after it, and the source of deterministic counters.
2. Emit C for release and `bench` builds: the cheapest route to LLVM/GCC-level code and to their remarks. Value semantics lets the emitter mark buffers as non-aliasing, removing the vectorizer's overlap checks.
3. WebAssembly as a sandbox artifact through the same C path; its 128-bit SIMD caps `simd` there.

Cranelift does not serve the goal on this evidence, and an own native back end is a multi-year item. Use directional rewrites in the compile path and keep saturation for offline tuning. Auto-vectorization is not a contract: report `simd` as applied only when the back end's remark confirms it.

### 8.6 Main risks

1. Over-promising: "never changes the result" without the classes is falsified by the first user reducer or float pipeline.
2. Silent reuse cliffs: quadratic code with correct results.
3. `bench` on noisy wall-clock time rewards noise or hacks.
4. Directive creep toward an Exo-sized scheduling language.
5. The determinism tax of ordered maps and ordered float reductions is unmeasured.
6. Remarks refer to generated C; without line mapping they are useless to the author.

---

## Sources (primary, fetched this session)

- Memory: https://www.microsoft.com/en-us/research/publication/perceus-garbage-free-reference-counting-with-reuse-2/ ; https://microsoft.com/en-us/research/uploads/prod/2020/11/perceus-tr-v4.pdf ; https://www.microsoft.com/en-us/research/project/koka/ ; https://www.microsoft.com/en-us/research/publication/fp2-fully-in-place-functional-programming-2/ ; https://www.microsoft.com/en-us/research/uploads/prod/2023/05/fip-tr-v2.pdf ; https://www.microsoft.com/en-us/research/blog/fp2-fully-in-place-functional-programming-provides-memory-reuse-for-pure-functional-programs/ ; https://arxiv.org/pdf/1908.05647v2.pdf ; https://lean-lang.org/doc/reference/4.36.0/Run-Time-Code/Reference-Counting/ ; https://studenttheses.uu.nl/handle/20.500.12932/44634 ; https://research.google/pubs/mutable-value-semantics/ ; https://arxiv.org/abs/2106.12678 ; https://github.com/hylo-lang/hylo-lang.github.io/blob/main/index.md ; https://docs.hylo-lang.org/language-tour/bindings ; https://developer.apple.com/documentation/swift/isknownuniquelyreferenced(_:)-98zpp.md
- Schedules: https://people.csail.mit.edu/jrk/halide-pldi13.pdf ; https://halide-lang.org/papers/autoscheduler2019.html ; https://par.nsf.gov/servlets/purl/10342192 ; https://par.nsf.gov/biblio/10342192-exocompilation-productive-programming-hardware-accelerators ; https://dspace.mit.edu/entities/publication/a69989d9-d724-44a9-828b-5a0d0191ca8f ; https://arxiv.org/abs/2006.06762v2 ; https://www.futhark-lang.org/publications/pldi17.pdf ; https://futhark-lang.org/blog/2022-06-13-uniqueness-types.html ; https://ispc.github.io/perfguide.html ; https://par.nsf.gov/servlets/purl/10184394
- Rewriting and layout: https://arxiv.org/abs/2004.03082v3 ; https://arxiv.org/abs/2304.04332v3 ; https://www.cfallin.org/blog/2026/04/09/aegraph ; https://fpbench.cs.washington.edu/pldi15-paper.pdf ; https://ratfactor.com/zig/stdlib-browseable2/multi_array_list.zig.html ; https://odin-lang.org/docs/overview ; https://docs.rs/crate/soa_derive/0.14.0/source/README.md
- Verification: https://www-old.cs.utah.edu/~regehr/papers/pldi11-preprint.pdf ; https://www-old.cs.utah.edu/~regehr/alive2-pldi21.pdf ; https://arxiv.org/abs/2406.04693v1 ; https://arxiv.org/html/2503.19449v3 ; https://www.cs.tufts.edu/comp/150FP/archive/john-hughes/quick.pdf ; https://docs.rs/crate/proptest/ ; https://hypothesis.readthedocs.io/en/latest/tutorial/replaying-failures.html ; https://arxiv.org/abs/2510.09907v1 ; https://dafny.org/blog/2023/12/01/avoiding-verification-brittleness/ ; https://www.microsoft.com/en-us/research/publication/verus-verifying-rust-programs-using-linear-ghost-types/ ; https://go.dev/blog/maps ; https://doc.rust-lang.org/src/std/hash/random.rs.html ; https://www.llvm.org/docs/Vectorizers.html
- Feedback: https://llvm.org/docs/Remarks.html ; https://gcc.gnu.org/onlinedocs/gcc/Developer-Options.html ; https://arxiv.org/abs/2302.07867v3 ; https://arxiv.org/pdf/2507.12415 ; https://arxiv.org/pdf/2511.06090 ; https://arxiv.org/html/2607.19653v1 ; https://www.alphaxiv.org/abs/2607.01211
- Back ends: https://home.cit.tum.de/~engelke/pubs/2403-cgo.pdf ; https://goals.rust-lang.org/2026/improve-cg_clif-performance.html ; https://arxiv.org/pdf/2301.03982 ; https://www.usenix.org/conference/atc19/presentation/jangda ; https://ziglang.org/devlog/2025/ ; https://c9x.me/compile ; local clone of https://github.com/Kaux-Studios/KEDO

## Not verified in this session

- Verus systems paper (proof-to-code ratios, verification times): the PDF could not be fetched.
- Search time of the 2019 Halide autoscheduler and of Ansor; per-cell figures in the Perceus and FP² benchmark charts.
- Jai's layout feature; whether Cranelift auto-vectorizes.
- The query-engine analogy in §2.4: prior knowledge only.
- The run-time cost of insertion-ordered maps and ordered float reductions: no source found.
- No study was found comparing deterministic cost counters with wall-clock time as feedback for a model.
