# TRAMA-02 — Semantics v0.1

Revised: 2026-12-13 · Status: **v0.1 proposed**, pending acceptance by the creator. Based on annexes [A](../docs/research/annexes/A-Languages-for-agents.md), [B](../docs/research/annexes/B-Code-Mode-MCP-and-sandboxed-execution.md) and [C](../docs/research/annexes/C-Performance-without-low-level-authoring.md); decisions in [ADR-0001](adr/0001-canonical-text-and-derived-graph.md) and [ADR-0003](adr/0003-short-input-elaborated-canonical-text.md) to [ADR-0006](adr/0006-laws-as-part-of-the-program.md). Syntax is in [TRAMA-01](TRAMA-01-Grammar.md) and the tools in [TRAMA-03](TRAMA-03-MCP-Surface.md).

This document fixes what a program means. It does not fix how it is implemented: where it names a technique (reference counting, hash tables) it is to show that the semantics can be met with good performance, not to require it.

## 1. The program is a graph of definitions

- A **node** is a definition: `fn`, `type`, `law`, `plan` or `tool`. It has a unique qualified name and a content hash.
- The **hash** is structural, as in Unison (annex A §4.1): it is computed over the elaborated definition, with every reference replaced by the hash of what it names. Formatting, comments and the definition's own name are left out. Two definitions with the same hash are the same definition, and renaming changes no hash.
- The **edges** come from references: a function depends on what it calls, a law on what it mentions, a plan on its function.
- **Invariant: the saved graph always type-checks.** A change goes in whole or not at all (TRAMA-03 §3.3). An agent never finds the program half broken.
- **Storage.** The source of truth is canonical text in Git: one file per namespace (`src/shop.trama`), definitions in canonical order, one format. The graph is an index derived from that text, addressed by hash and kept out of Git. It is never edited on its own, so it cannot drift from the text. Agents do not edit the files: they read and write through the tools, which maintain the text ([ADR-0001](adr/0001-canonical-text-and-derived-graph.md)).

The hash does three jobs: it keys the cache of checking, law results and measurements; it detects a write based on a stale version; and it pins external tools (§5). A fast hash is enough for the first two. A tool pin is a security control and uses a cryptographic hash.

## 2. Names and resolution

- Qualified names are unique, and there is no `import`. A definition belongs to the namespace written in its header: `fn shop.top` is `top` in `shop`.
- A short name resolves, in this order, to a local binding, to a definition of the same namespace, or to the only definition with that name in the graph. With more than one candidate at the last step it is T2001, which lists them qualified; with none it is T2002, which lists the closest names with their signatures.
- In `a.b`, if `a` is a local name the dot is field access; otherwise it is qualification. Locals always win, so adding a namespace never changes the meaning of code that already exists.
- A constructor resolves by unique name or by the type expected at that place. `Type.Variant` disambiguates.
- References are stored resolved. The canonical text shows the shortest name that is unambiguous today.

## 3. Types

| Type | What it is |
|---|---|
| `Bool`, `Str`, `()` | Boolean; immutable UTF-8 text; unit |
| `Int`, `Nat` | 64-bit signed and unsigned integers. Overflow, or going below zero in `Nat`, is a panic (§4.3) |
| `Float` | 64-bit IEEE 754 |
| `I8 I16 I32 I64 U8 U16 U32 U64 F32 F64` | Fixed sizes, to control representation |
| `Duration`, `Time` | A duration and an instant. `now()` has the `clock` effect |
| `[a]` | List: a contiguous sequence |
| `Map[k, v]`, `Set[a]` | Map and set that **iterate in insertion order** |
| `(a, b, …)` | Tuple |
| `Option[a]` | `Some(a) \| None`. There is no `null` |
| `Json` | The dynamic value returned by tools that declare no output schema. It is read through accessors that can fail |

- **Nominal types.** Records, sums and `distinct`. `distinct T` makes a new type with the representation of `T`: it keeps equality, ordering and hashing and inherits nothing else. It is built with `Name(value)` and taken apart with the pattern `Name(x)`.
- **Generics.** Type variables are lowercase and are quantified implicitly in the signature: `fn first(xs: [a]) -> Option[a]`.
- **Constraints.** v0.1 has a closed set: `Eq`, `Ord`, `Hash`, `Num` and iterable (lists, sets, ranges, and maps as pairs). They are inferred and shown in the canonical signature (`where a: Num`); new ones cannot be declared.
- **Inference.** Local: with the parameters annotated, the type of every expression is deduced inside the function. Return type and effects are derived; a recursive function does not need them written.
- **No** subtyping, no user overloading (a name has one signature) and no implicit conversions: `Int` becomes `Float` through `to_float`.

The standard library is not memorised: it is queried with `trama_find`, by name or by type shape. The minimal prelude of v0.1 is fixed when this specification is accepted.

## 4. Effects, failures and panics

### 4.1 Effect rows

Every function has an effect row: the set of things it may do besides computing. Empty means pure.

| Label | Meaning |
|---|---|
| `clock`, `random` | Reads the clock or asks for randomness. The host provides both |
| `fail T` | May fail with a value of type `T` |
| `server.scope` | Calls an external tool of that scope (§5) |

- **There are no ambient effects.** No function can read the clock, ask for randomness or touch network or disk without the label appearing in its type.
- **Rows are inferred.** The row of a function is the union of the rows of what it calls, minus what it handles with `catch`. Higher-order functions take the effects of their arguments: `map(xs, f)` has those of `f`.
- **A written row is a bound.** `! {clock}` in a signature states that the function does nothing else; if the inferred row does not fit it is T4001. `! {}` asserts purity. A missing row asserts nothing.

### 4.2 Failures and `try`

`fail v` ends the function with `v` and adds `fail T` to its row. The failure propagates through the calls. `expr catch { arms }` evaluates `expr`; if it fails, the arm whose pattern matches the value is chosen. If the arms cover every value of `T`, `fail T` leaves the row; otherwise it stays.

A failure is part of a function's contract: malformed input, a missing resource. The caller sees it in the type and decides.

**`try` is a derived mark.** It changes nothing about what the program does. The formatter writes it at the start of the nearest enclosing statement, arm or lambda body of every call that can fail and is not handled there, and removes it where it stopped applying. An explicit `fail` needs no mark. The result is that the canonical text shows every point where control can leave a function, without the author having written any of them ([ADR-0005](adr/0005-inferred-effects-and-pinned-tools.md)).

### 4.3 Panics

A panic is a bug in the program: an index out of range, an overflow, a division by zero, `unreachable()`. It is not in the row and cannot be caught. It aborts the run with a structured report (T7002), and inside a law it counts as a failure of the law, with its counterexample.

### 4.4 Determinism

Given the same inputs and the same answers from the host to each effect, a program gives the same result bit for bit, on any machine and under any plan. This holds because every observable is defined by the language and not by the execution (annex C §2.4 and §5.4):

- Maps and sets iterate in insertion order. Addresses, capacities and hash order cannot be observed.
- Floats follow IEEE 754, with no reordering and no fused operations.
- Library reductions are specified so that their order cannot be observed where the mathematics allows it: `sum` over integers panics only if the total does not fit; `min`, `max`, `any`, `all` and `count` do not depend on order. Reductions over floats go left to right.
- When several elements of a collection could fail, panic or match, the one reported is that of the lowest index.

The only exception is `approx` in a plan (§7), which is explicit and bounded.

## 5. External tools

A `tool` definition is the signature of an MCP tool inside the graph:

```trama
tool github.issues(repo: Str, state: IssueState) -> [Issue] ! {github.read, fail ToolError}
```

- **The catalogue generates it**, not an agent. The parameters come from the tool's input schema and the return type from its output schema (`Json` when it declares none). The namespace and the name are assigned by the catalogue, because MCP names are unique only within a server and server names are not unique. The scope of the effect (`github.read`) is assigned at curation; tool annotations are untrusted hints and do not define it.
- **The model sees the curated signature, never the upstream description.** `trama_find` and `trama_view` return this typed definition and a documentation line written at curation. The prose a server publishes about its own tool does not reach the model, which closes the main channel of tool poisoning (annex B §4 and §7.8).
- **Pin.** Every `tool` definition carries a cryptographic hash of the canonical form of the interface it was curated from: the identity the catalogue gave the server, the upstream tool name, its description, input schema, output schema and annotations. If the server later publishes anything different, the pin no longer matches and the tool stops resolving (T2010) until someone curates it again. The pin is part of the definition's identity, so everything that uses the tool is re-checked when it changes. It is shown next to the tool's signature and in an approval request, not in effect rows: a pin in a row costs five tokens every time the row is read (annex D §8).
- **What the pin covers, and what it does not.** It covers a change of description or schema after approval. It does not cover what the server does behind an unchanged interface, malicious content inside a result, a look-alike server, or a description that was already malicious when it was curated.
- **Results are untrusted data.** A result is checked against the pinned output schema and fails with `ToolError` if it does not match. It stays inside the script as a typed value: only what the script returns reaches the model's context.
- **Grants.** The host decides per scope: allowed, ask, or denied. A script is type-checked before it runs; its row says everything it can touch, and if it asks for something denied it does not start (TRAMA-03 §5). A grant is never an argument the model fills in.

## 6. Laws

```trama
law shop.top_is_bounded(orders: [Order], n: Nat) = len(top(orders, n)) <= n
law shop.top_of_empty() = top([], 3) == []
```

- A law is a function that returns `Bool` and whose only possible effect is `fail` (T5001 otherwise). With no parameters it is an example; with parameters it is a property.
- **Generation.** Parameters are generated from their types, with a seed derived from the hash of the law: the same law over the same code always tries the same inputs. Generated floats are finite unless the law asks otherwise.
- **Shrinking.** When an input breaks the law, it is reduced to the smallest one that still breaks it, and that is the one reported, with the value obtained (T5002). The counterexample is kept on the law node and tried first on every later run.
- **`implies`.** `a implies b` discards inputs that do not satisfy `a`. Every result reports the discard rate; when nearly everything is discarded the law proves nothing and is T5003.
- **A failure or a panic** inside a law makes it fail, with the input that caused it.
- **When it runs.** A law is a node: it runs again when the hash of something it depends on changes, and its result is stored by hash. What did not change is not tested again.
- **What it blocks.** A broken law does not block saving a definition; it stays marked in its signature (`laws 3/4`) and in the answer. With `strict` it does block.
- **A law can be wrong.** In a study where an agent wrote property tests for 100 Python packages, 56% of its bug reports were valid on manual review (annex C §5.2). A failing law is therefore evidence to read and not a verdict, which is why the answer always carries the shrunk input and the value obtained.

## 7. Plans

```trama
plan shop.top {
  orders: columns
  filter, sum_by: simd
  group_by: presized
  self: par
}
```

A plan says **how** to run a function. It never changes **what** the function returns.

### 7.1 The guarantee, by class

Every system that promises a result-preserving schedule gets there by restricting what a program can observe (annex C §2.4). TRAMA states the promise in three classes (annex C §8.1):

| Class | Directives | Why the result is preserved |
|---|---|---|
| **A. Representation** | `columns`, `rows`, `presized`, `arena`, `inline`, `noinline`, `specialize` | By construction: the language exposes no address, capacity, hash order or allocation identity (§4.4). Holds for any code |
| **B. Reordering** | `simd`, `par`, `per_chunk` | Legal only on pure stages whose combining operation is associative. By construction for library combinators and integer reductions (§4.4); **tested** when associativity rests on a law of a user-defined combiner |
| **C. Substitution of an algorithm** | none | Not expressible in a plan. Replacing `sort_desc \|> take(n)` by a top-k selection is a rewrite rule of the toolchain, or a change to the code proposed by `trama_bench` and checked by the laws |

- **A directive that cannot be applied is an error**, never silently ignored (T6002), and one that would change the result is rejected (T6003).
- **`approx(tol)`** is the only way to relax the guarantee: on a reduction of floats it allows reordering and fused operations, and the result may differ from the unplanned one by at most that relative tolerance.
- **The tool says which level applied**: `by construction` or `tested`.
- **A second line of defence.** When a plan is saved, the planned version is compared against the unplanned one on the inputs of the function's laws and on generated inputs. A difference rejects the plan with the counterexample (T6004). This guards against bugs in the toolchain; it is not what the guarantee rests on.
- **The unplanned version is the reference.** It defines the meaning, and everything else is measured against it.
- **A plan is never needed.** An implementation may ignore every plan and still be correct. That is why v0.1 fixes the syntax even though the first executor does not optimise.

### 7.2 Directives of v0.1

| Directive | Target | What it does | Precondition |
|---|---|---|---|
| `columns`, `rows` | A parameter or variable that is a list of records | Stores the fields in columns, or in rows | None |
| `presized`, `presized(n)` | A stage that builds a map, a set or a list | Reserves the capacity ahead | None |
| `arena` | `self` | Temporaries go to a region that is freed on exit | What escapes is copied out |
| `inline`, `noinline` | A called function | Controls inlining | None |
| `specialize` | A parameter | Generates a version for each concrete value or function | None |
| `simd` | A stage or `loop` | Vectorises | Independent iterations. Reducing floats needs `approx` |
| `par`, `par(n)` | `self`, a stage or `loop` | Splits into chunks of `n` elements and combines them in the original order | Pure body. Associative combiner |
| `per_chunk` | The accumulator variable of a `par` loop | One accumulator per chunk, combined at the end | The combination is known and associative: sum, minimum, maximum, union |
| `approx(tol)` | A stage that reduces floats | Allows reordering the reduction | The tolerance is explicit |
| `inplace` | A parameter, a variable or a stage | Asserts that updates never copy the value | Uniqueness is shown statically; otherwise the plan is rejected |

The arguments of a directive are expressions over the function's parameters: `presized(len(orders) / 4)`.

Directives stay coarse on purpose. In Exo, a scheduling language fine enough to place every loop, one kernel of 11 statements carries 162 scheduling directives (annex C §2.2). That is the wrong economy for an author who pays per token. Chunk sizes and similar choices belong to a bounded, cached search inside `trama_bench`.

## 8. Values and memory

- **Value semantics.** Binding, passing or returning a value behaves like copying it. There are no pointers, no references and no identity: two names never designate something one can change and the other can see.
- **`var`** is a local variable. Changing it, or one of its fields or elements, affects no other name.
- **Lambdas capture by value**, the one at the moment they are created.
- **No collector and no lifetime annotations.** Values cannot form cycles, so counting references is enough, and an update of a value nobody else holds happens in place: the code reads as immutable and does not copy. This is what Koka and Lean 4 do (annex C §1).
- **The cliff is a silent copy.** When a value is still shared, the update copies it: the result is correct and the cost is not. The `inplace` directive turns that into a compile-time demand, and `trama_bench` counts copies and names the binding that kept the value alive (annex C §8.3).
- **No concurrency in the surface.** Parallelism comes only from a plan, on pure code, and so it cannot change results. Calling tools in parallel is outside v0.1.

## 9. Canonical text and projections

The canonical text is the elaborated form: what the author wrote plus what the compiler derived, in the one format the formatter produces ([ADR-0003](adr/0003-short-input-elaborated-canonical-text.md)). It is what Git holds and what a person reviews, and it reads without any tool. The formatter always writes the return type, writes the effect row when it is not empty, and writes each `try` mark.

`trama_view` offers:

| Detail | What it returns |
|---|---|
| `sig` | One line: name, full signature, effects, state of its laws and hash |
| `body` | The canonical text of the definition |
| `full` | The canonical text plus the type of every binding, with leading-dot arguments expanded to lambdas and names qualified |
| `deps`, `uses` | Signatures of what it uses and of what uses it |
| `laws` | Its laws, with the state of each one |

```text
shop.top : ([Order], Nat) -> [(CustomerId, Money)]  pure  laws 4/4  @a3f9
```

The formatter has no options: `trama_put` always saves the canonical form, formatting twice gives the same text, and formatting never changes a hash.

## 10. Outside v0.1

- An interface to C and to WebAssembly components. It will arrive as `tool` definitions with an effect of their own.
- Concurrency with effects: several tools at once inside a script.
- User-defined interfaces.
- Different plans per architecture.
- Effect bounds that persist across edits made in the short form.
- Packages: sharing and versioning definitions between graphs.
- Macros and reflection are not planned for any version.
