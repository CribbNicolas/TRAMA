# TRAMA-02 — Semantics v0.1

Revised: 2026-12-15 · Status: **v0.1 proposed**, pending acceptance by the creator. Based on annexes [A](../docs/research/annexes/A-Languages-for-agents.md), [B](../docs/research/annexes/B-Code-Mode-MCP-and-sandboxed-execution.md) and [C](../docs/research/annexes/C-Performance-without-low-level-authoring.md); decisions in [ADR-0001](adr/0001-canonical-text-and-derived-graph.md) and [ADR-0003](adr/0003-short-input-elaborated-canonical-text.md) to [ADR-0006](adr/0006-laws-as-part-of-the-program.md). Syntax is in [TRAMA-01](TRAMA-01-Grammar.md) and the tools in [TRAMA-03](TRAMA-03-MCP-Surface.md).

This document fixes what a program means. It does not fix how it is implemented: where it names a technique (reference counting, hash tables) it is to show that the semantics can be met with good performance, not to require it.

## 1. The program is a graph of definitions

- A **node** is a definition: `fn`, `type`, `law` or `tool` (and `plan` from stage 4). It has a unique qualified name and three hashes.
- The **self hash** covers the definition's qualified name and its elaborated body, with every reference written as the qualified name and the signature hash of what it names. It changes when the definition changes or when something it uses changes its signature, and not when a helper changes its body. It is what `base` compares (TRAMA-03 §3.3).
- The **deep hash** identifies behaviour and keys every cache: checking, law results, measurements. For a function or a law it is computed over the **elaborated term**: every literal with its type, every operator and prelude reference with the instance it resolved to, every `fail` with its type, local names replaced by positions, and every reference replaced by the deep hash of what it names. Annotations, the derived row and the words `let` and `var` are not in it, so the text an agent sends and the canonical text of one definition have one hash, and renaming a function runs no law again. For a type the qualified name is part of it: two types with the same structure and different names are different types, which a store that leaves names out can only get by adding a unique value to each (annex A §4.1). Definitions that refer to each other are hashed as one group.
- The **signature hash** of a definition covers its parameter types, its return type and its row.
- **Three layers.** Text; a named tree with names, documentation and the forms the author chose, which is what the formatter prints and the tools show; and the elaborated term, which is what is hashed. Which different spellings are the same term (a `return` in tail position, `x += e`, a labelled constructor argument) is the normal form of the language. It is not written yet; it is fixed with the first implementation and published as pairs of text and hash, and until then no hash in this repository is normative.
- Formatting and comments are in no hash. All use SHA-256, prefixed by the version of the inference rules. A hash is shown as its shortest prefix that is unique in the graph, six digits at least.
- The **edges** come from references: a function depends on what it calls, a law on what it mentions, a plan on its function.
- **The graph is a function of one working tree.** The tools read and write the text of the tree they run in and never commit; branches are Git's business. A change through `trama_put` goes in whole or not at all (TRAMA-03 §3.3). A hand edit or a merge can still leave a definition that does not check: it is marked `broken`, it and what depends on it are left out of resolution, and work elsewhere in the tree continues.
- **Storage.** The source of truth is canonical text in Git: one file per namespace (`src/shop.trama`), one format. Definitions stay in the order they were written, a new one is added at the end of its file, and the formatter never reorders. The graph is an index derived from that text, addressed by hash and kept out of Git. It is never edited on its own, so it cannot drift from the text ([ADR-0001](adr/0001-canonical-text-and-derived-graph.md)).
- **Stored text has three kinds of part, and each has one rule.**
  - *Asserted*: parameter types, the return type, a row written with `only`, the values stated in a law. Never rewritten by a tool. A mismatch is an error with a fix that a person or an agent applies.
  - *Derived*: a row without `only`. It can be erased and regenerated at any time; a stale one is rewritten and is never an error.
  - *Observed*: values the tool filled in ([ADR-0010](adr/0010-examples-and-law-strength.md)). Kept as they are; a mismatch is a failing law and is never accepted automatically.
  The return type is always written by the author (TRAMA-01 §4); a `trama_put` without one is T1016, whose fix writes the type of the body.
- **Merging.** Git's line merge conflicts on derived text that neither branch wrote, and cannot repair a row that depends on another file. `trama merge` splits each file into definitions, erases the derived parts, merges definition by definition, and then regenerates the derived parts in one pass over the whole tree. `trama check` exits with an error on text that is not canonical and is the gate in continuous integration; `trama check --fix` rewrites derived parts only.

## 2. Names and resolution

- Qualified names are unique (T2012), and there is no `import`. A definition belongs to the namespace written in its header: `fn shop.top` is `top` in `shop`.
- In canonical text a short name is a local binding, a definition of the same namespace, or a name of the prelude. Everything else is written qualified. The meaning of a file therefore depends on that file, the prelude and the definitions it names, and never on what else exists in the graph.
- On input an agent may write a short name for a definition of another namespace when exactly one has that name; the formatter writes it qualified. With more than one candidate it is T2001, which lists them qualified; with none it is T2002, which lists the closest names with their signatures.
- A prelude name cannot be defined again in any namespace, and neither can the words the tools answer to (`reference`, any diagnostic code) or a name inside the namespace of a catalogued tool (T2013). A local binding named like a tool namespace that the same function calls is T2009.
- In `a.b`, if `a` is a local name the dot is field access; otherwise it is qualification. Locals always win, so adding a namespace never changes the meaning of code that already exists.
- **`x.f(a)`**, with `x` any expression that does not name a namespace: if the type of `x` has a field `f`, it is that field, called with `a`; otherwise it is the function `f` with `x` as its first argument, exactly `f(x, a)`, resolved as any short name is. It never updates `x`; the form that updates in place needs the mark on the first parameter, which [ADR-0019](adr/0019-in-place-update-and-static-ownership.md) keeps out of the grammar until both forms are measured. A field always wins, so adding a function named like a field never changes the meaning of code that already exists.
- A constructor resolves by unique name or by the type expected at that place. `Type.Variant` disambiguates.

## 3. Types

| Type | What it is |
|---|---|
| `Bool`, `Str`, `()` | Boolean; immutable UTF-8 text; unit |
| `Int`, `Nat` | 64-bit signed and unsigned integers. Overflow, or going below zero in `Nat`, is a panic (§4.3) |
| `Float` | 64-bit IEEE 754 |
| `I8 I16 I32 I64 U8 U16 U32 U64 F32 F64` | Fixed sizes, to control representation. Reserved until they are needed: the first performance tasks need `U8` and a byte list, so these arrive with stage 1 if the census confirms it |
| `Duration`, `Time` | A duration and an instant. `now()` has the `clock` effect |
| `[a]` | List: a contiguous sequence |
| `Map[k, v]`, `Set[a]` | Map and set that **iterate in insertion order** |
| `(a, b, …)` | Tuple |
| `Option[a]` | `Some(a) \| None`. There is no `null` |
| `Json` | The dynamic value returned by tools that declare no output schema. It is read through accessors that can fail |

- **Nominal types.** Records, sums and `distinct`. `distinct T` makes a new type with the representation of `T`: it keeps equality, ordering and hashing and inherits nothing else. It is built with `Name(value)` and taken apart with the pattern `Name(x)`.
- **Generics.** Type variables are lowercase and are quantified implicitly in the signature: `fn first(xs: [a]) -> Option[a]`.
- **Constraints.** v0.1 has a closed set: `Eq`, `Ord`, `Hash` and `Num`. What a `for` or a pipeline can iterate is a fixed list of types (lists, sets, ranges, and maps as pairs), not a constraint a signature can name. They are inferred and shown in the canonical signature (`where a: Num`); new ones cannot be declared.
- **Inference.** Checking is bidirectional: a type that is known at a place (a parameter, a written return type, the argument position of a known function) is pushed into the expression, and otherwise the type is synthesised. Unknowns are unification variables that live inside one function body and must all be solved by its end. A local lambda is not generalised. Functions that call each other are inferred together and are monomorphic inside their group; polymorphic recursion and types that grow at each recursive use are refused.
- **The return type.** Written by the author on every `fn` (TRAMA-01 §4). It is an annotation: the body is checked against it, and it steers the inference of literals and empty collections in the body. A return type that no longer fits is T3010 with a fix. No tool applies it unasked, because the return type is asserted text (§1).
- **Literals.** An integer literal has a type variable that may become `Int`, `Nat` or a fixed size, and defaults to `Int` when the body leaves it free; a literal with a point or an exponent likewise defaults to `Float`. `[]`, `[:]` and `None` have a variable for their element type that the rest of the body must solve; where nothing does it is T3011.
- **Operators.** Both operands of an arithmetic or comparison operator have the same type. The exceptions are fixed: `Time - Time` is a `Duration`, `Time ± Duration` is a `Time`, `Duration * Int` and `Duration / Int` are a `Duration`. Integer `/` is an error, decided by the creator (TRAMA-00, "Decisions"): an integer division is written with a named function, `div(a, b)` and its remainder `rem(a, b)`, which round towards zero, or `floor_div(a, b)` and `mod(a, b)`, which round down; `divmod(a, b)` gives the pair and takes `Nat` only for now. `%` is an error on `Int`, decided by the creator, with `rem(a, b)` and `mod(a, b)` as its fixes, and stays on `Nat`, where every reading agrees. Dividing by zero is a panic. The languages models write disagree here in silence, Python rounding down where the others truncate, and a name makes the choice written.
- **`Never`.** `fail`, `return`, `break`, `continue` and `unreachable()` have the type `Never`, which fits any place, so an arm that fails can sit next to an arm that returns a value.
- **Ordering and equality.** `Str` orders by code point. Two maps are equal when they hold the same pairs, in any order; `sort` is stable.
- **Floats.** `==`, `!=`, `<` and the rest are those of IEEE 754 everywhere: a NaN equals nothing, itself included, and `is_nan(x)` tests for one. No operation on floats panics: dividing by zero gives an infinity or a NaN. Where a total order is needed (`sort`, `min`, `max`, keys of maps, members of sets) the language uses one in which `-0.0` is below `0.0` and every NaN is one class above all numbers; `same(a, b)` asks whether two values are equal in that order, which is what a law about floats should use.
- **Open, and to be closed by executable cases before stage 1**: the rounding of `round` and what it does out of range; conversions between number types; the text of a float (`to_str`); what `trim` and `lower` do outside ASCII; `lines` on a final line break; what `parse_nat` accepts. Two translations of one example disagreed on one of these (a no-break space), so the prelude is defined by a table of cases with its own data, never by the library of a target.
- **Scope.** Every new name a statement introduces takes `let` (or `var`); `=` on a name never declared is T2011, with the fix that adds `let`. A name bound inside a block ends with the block. An immutable name bound again is T2004: `let` on a name that is visible at that point, from the same block or an enclosing one, or `=` on a name bound with `let` or on a parameter; the fix makes the first binding a `var` and the second an assignment. A name whose block has ended may be used again, so two loops may each bind `x`. The parameters of a lambda, and the names of a `match` arm and of a `for`, open a scope of their own; the names of a `let` pattern belong to the block of the `let`. A `let` pattern must always match (TRAMA-01 §6): one that can fail, such as `let Some(a) = g()`, is T3012, with the fix that rewrites it as a `match`. A local named like a prelude function that the same function calls (`let lines = lines(text)`) is T2009 with a rename.
- **Rules a first attempt meets.** `len` is defined on lists, text, maps and sets; it is the one prelude name with a signature per collection. `range(a, b)` is the list from `a` up to and not including `b`, as far as a program can tell. A literal `[]`, `[:]` or `None` given as an argument of a constructor or of a function takes its type from the parameter. A use of an empty collection that needs its type before anything has fixed it (a field of an element, say) is T3011, and the fix is the annotation that TRAMA-01 §12 still has to give a spelling. A local named like the namespace of a function it calls is T2009, whatever the namespace. A lambda cannot assign to a variable of the function around it (T2008): it holds a copy, and the assignment would be lost.
- **No** subtyping, no user overloading (a name has one signature) and no implicit conversions: `Int` becomes `Float` through `to_float`.

The prelude is large, about eighty to a hundred and twenty names, as the creator decided (TRAMA-00, "Decisions"), and its signatures are part of the reference, because a model writes code before it searches (TRAMA-03 §2). Its names and the order of its arguments are fixed from what models write unprompted in the census of stage 0.5 ([docs/eval](../docs/eval/README.md)); the names used in this specification are provisional until then. The rest of the library is found with `trama_find`, by name or by type shape.

The provisional prelude, as the reference serves it, generated from its one data file, [spec/prelude/prelude.toml](prelude/prelude.toml), where every name has its signature, what it does and what is still open ([spec/prelude](prelude/README.md)). The prelude combinators that take a function (`map`, `filter`, `sum_by` and the rest) are intrinsics: the translator emits them as loops, which is what lets the row and the failures of the argument pass through and gives the order of §4.4.

It holds the names this specification uses, the ones a reviewer reached for while writing two dozen scripts from the reference alone, and their counterparts (`max` next to `min`); a name on this list costs tokens in every conversation, so the census removes the ones nobody writes and adds the ones the baselines' answers call. Asked for in review and waiting for that count: searching and inserting into a sorted list, removing at an index, `pop`, removing a key and listing keys and values of a map, counting occurrences, splitting text once, classes of characters, a `range` with one argument or a step, aggregation by key without building groups, and bit operations and wrapping arithmetic as named functions:

<!-- prelude: generated by tools/prelude.py from spec/prelude/prelude.toml; edit that file, not this region -->
```text
lists    len(xs) -> Nat   is_empty(xs) -> Bool   contains(xs, x) -> Bool   push(xs, x)
         concat(a, b)   flatten(xss)   take(xs, n)   drop(xs, n)   drop_last(xs, n)
         range(from, to)   enumerate(xs)   uniq(xs)   repeat(x, n)   sum(xs)   filter(xs, f)
         map(xs, f)   group_by(xs, f)   sum_by(xs, f)   sort(xs)   sort_by(xs, f)
         sort_desc(xs, f)   reverse(xs)   uniq_by(xs, f)   any(xs, f) -> Bool
         all(xs, f) -> Bool   count(xs, f) -> Nat   first(xs) -> Option[a]
         last(xs) -> Option[a]   minimum(xs) -> Option[a]   maximum(xs) -> Option[a]
numbers  min(a, b)   max(a, b)   to_float(n)   to_nat(n)   to_int(n)   round(x) -> Int
         is_nan(x) -> Bool   same(a, b) -> Bool   div(a, b) -> Int   rem(a, b) -> Int
         floor_div(a, b) -> Int   mod(a, b) -> Int   divmod(a, b) -> (Nat, Nat)
         unreachable() -> Never
text     to_str(x) -> Str   lower(s) -> Str   upper(s) -> Str   trim(s) -> Str
         lines(s) -> [Str]   words(s) -> [Str]   chars(s) -> [Str]   split(s, sep) -> [Str]
         join(xs, sep) -> Str   slice(s, from, to) -> Str   starts_with(s, p) -> Bool
         ends_with(s, p) -> Bool   pad_left(s, width, fill) -> Str   find(s, sub) -> Option[Nat]
         split_once(s, sep) -> Option[(Str, Str)]
         parse_nat(s) -> Nat   parse_int(s) -> Int   parse_float(s) -> Float   each can fail
maps     get(m, k) -> Option[val]   get_or(m, k, default)   has(m, k) -> Bool   put(m, k, v)
         counts(xs)
time     now() -> Time   today()
Json     is_null(j) -> Bool
         field(j, name) -> Json   at(j, i) -> Json   as_str(j) -> Str   as_int(j) -> Int
         as_float(j) -> Float   as_bool(j) -> Bool   as_list(j) -> [Json]
         as_map(j) -> Map[Str, Json]   each can fail
```
<!-- prelude: end of the generated region -->

Still open, and needed before stage 2: a way to state the type of a binding and of a lambda parameter, the `where` clause as input, a form that turns a failure into a value, and strings that hold braces and quotes without escapes (TRAMA-01 §12).

## 4. Effects, failures and panics

### 4.1 Effect rows

Every function has an effect row: the set of things it may do besides computing. Empty means pure.

| Label | Meaning |
|---|---|
| `clock`, `random` | Reads the clock or asks for randomness. The host provides both |
| `fail T` | May fail with a value of type `T` |
| `server.scope` | Calls an external tool of that scope (§5) |
| `f`, the name of a parameter of function type | Whatever that argument does |

- **There are no ambient effects.** No function can read the clock, ask for randomness or touch network or disk without the label appearing in its type.
- **Rows are inferred.** The row of a function is the union of the rows of what it calls, minus what it handles with `catch`. Inference is a union of sets; the only variables are the names of function-typed parameters (below).
- **A function that calls its argument names it in its row.** `fn map(xs: [a], f: (a) -> b) -> [b] ! {f}` does whatever `f` does, and at a call the label is replaced by the row of the argument. This is a row variable with the parameter's name; no other variable exists.
- **A function handed on to another function.** Calling a function-typed value contributes its label and also the row of every argument that is itself a function, because whatever was passed may call what it is given. With `fn apply2(g: ((a) -> b) -> c, h: (a) -> b) -> c = g(h)`, the row is `{g, h}`; without this rule the label `g` would be replaced at the call by a row that names a parameter of some other function, and a script that passes a lambda which posts to a channel would lose `slack.write` from its manifest. A binding that may hold functions with different rows has their union. Whether function parameters should instead be barred from being stored or returned, which removes the case, is open.
- **A function type always has a row.** In a parameter, `(a) -> b` with no row accepts any function; `(a) -> b ! {}` accepts only pure ones. Anywhere else (a field, a return type, a binding) a function type with no row is pure, and the formatter writes the row out. A function whose row is smaller fits where a larger row is expected; that inclusion is the only subtyping in the language.
- **Handling part of what an argument does.** A function that catches a failure of its argument writes what it expects and leaves the rest open: `fn retry(n: Nat, f: () -> a ! {fail ToolError, ..}) -> a ! {f}`. Inside, `f` may be caught for `ToolError`; the `..` stands for whatever else the argument does, which still reaches the caller through `{f}`.
- **Derived and asserted have different spellings.** `! {clock}` is derived: the formatter writes it, and it is derived again every time the text is read, so a stale one is rewritten and never an error. `! only {clock}` is an author's bound: if the inferred row does not fit it is T4001, and the formatter keeps it. `! only {}` asserts purity. The meaning of a text therefore never depends on a previous version of it. The word is not in the grammar yet (TRAMA-01 §12); until it is, every written row is read as derived.

### 4.2 Failures and `try`

**Behind a decision.** The creator decided that failures are inferred tags: `fail EmptyInput` needs no declared type, and the row lists the cases. This section still describes declared failure types; [T-019](../docs/tasks/README.md) rewrites it, with the grammar, the skill and the examples it touches.

`fail v` ends the function with `v` and adds `fail T` to its row. The failure propagates through the calls. `expr catch { arms }` evaluates `expr`; if it fails, the arm whose pattern matches the value is chosen.

A row may hold several failure types. Each arm of a `catch` matches one of them, by a constructor of that type or by a pattern with a written type; a bare name or `_` is allowed only as the last arm and matches whatever is left, at a type that is known only when one failure type is left. A failure type leaves the row when the arms cover every value of it; the others stay.

A failure is part of a function's contract: malformed input, a missing resource. The caller sees it in the type and decides.

**A failure propagates without a mark.** The `fail` types in a function's row say that a failure can leave it; nothing at the call says so, and stored text has no `try` (TRAMA-01 §10). A `try` written on input is accepted where an expression starts, changes nothing about what the program does, and the formatter drops it ([ADR-0003](adr/0003-short-input-elaborated-canonical-text.md), [ADR-0005](adr/0005-inferred-effects-and-pinned-tools.md)).

### 4.3 Panics

A panic is a bug in the program: an index out of range, an overflow, a division by zero, recursion past the depth limit, `unreachable()`. It is not in the row and cannot be caught. It aborts the run with a structured report (T7002), and inside a law it is an outcome of its own, apart from a law that holds and one that is broken (§6).

### 4.4 Determinism

Given the same inputs and the same answers from the host to each effect, a program gives the same result bit for bit, on any machine and under any plan. This holds because every observable is defined by the language and not by the execution (annex C §2.4 and §5.4):

- Maps and sets iterate in insertion order. Addresses, capacities and hash order cannot be observed.
- Floats follow IEEE 754, with no reordering and no fused operations; a target that fuses by default has that turned off.
- **Order of evaluation.** Operands and arguments are evaluated left to right. `&&` and `||` evaluate their right side only when it is needed. In an assignment the indexes of the place are evaluated first, then the right side, then the place is located and written. The header of a `for` is evaluated once, to a value, before the first iteration, so a loop over `out` that changes `out` still walks the original. Each of these can be observed, as the difference between a panic and a failure that can be caught.
- **A stage of a pipeline consumes all of its input**, `take` included: in `xs |> map(f) |> take(3)`, `f` is applied to every element. A function given to a combinator is applied once to each element, in order of index.
- **A pipeline of `map` and `filter` stages runs element by element.** In `xs |> map(f) |> map(g)`, `g` is applied to the first element before `f` is applied to the second. So when two stages could stop the program, the one that stops it is the one reached first in that order, and a translator may fuse the stages into one loop without changing what a program does. A binding, a `sort` and a `group_by` complete a stage. Without this rule one program panics when run stage by stage and returns a catchable failure when fused.
- Library reductions are specified so that their order cannot be observed where the mathematics allows it: `sum` over integers panics only if the total does not fit; `min`, `max`, `any`, `all` and `count` do not depend on order. Reductions over floats go left to right.
- When several elements of a collection could fail, panic or match, the one reported is that of the lowest index.

The only exception is `approx` in a plan (§7), which is explicit.

**No pure value is dropped in silence.** An expression used as a statement, with an empty row and a value that is not unit, is T2007, with the fix that binds it: `push(xs, 2)` alone does nothing under value semantics, and is the mistake a habit of mutation produces. A call with effects may stand alone, whatever it returns: `slack.post(channel, text)` is a statement.

### 4.5 Steps

A step is defined on the language and not on an executor, so that a budget, a counter and a cost class mean the same thing on every implementation:

- one step for each call, each arm tested by a `match` or a `catch`, each iteration of a loop, and each operator applied to scalars;
- for an operator or a function over a collection or a text, one step for each element or byte it reads or writes: comparing two lists costs their length, and so does joining two texts. Steps therefore bound work and memory, which a count of operations alone would not;
- for a prelude function, the steps its reference entry states, as a function of the sizes of its arguments ([ADR-0014](adr/0014-cost-termination-and-counted-approvals.md));
- nothing for binding a name or for a literal.

The depth of calls has a limit set by the host; passing it is a panic. Every cached counter is keyed by the version of this definition of a step.

## 5. External tools

A `tool` definition is the signature of an MCP tool inside the graph:

```trama
tool github.issues(repo: Str, state: IssueState) -> [Issue] ! {github.read, fail ToolError}
```

- **The catalogue generates it**, not an agent ([ADR-0017](adr/0017-the-catalogue.md)). The parameters come from the tool's input schema and the return type from its output schema (`Json` when it declares none). The namespace and the name are assigned by the catalogue, because MCP names are unique only within a server and server names are not unique. The scope of the effect (`github.read`) is assigned at curation; tool annotations are untrusted hints and do not define it.
- **The model sees the curated signature, never the upstream description.** `trama_find` and `trama_view` return this typed definition and a documentation line written at curation. The prose a server publishes about its own tool does not reach the model, which closes the main channel of tool poisoning (annex B §4 and §7.8).
- **Pin.** Every `tool` definition carries a cryptographic hash of what can change a call: the identity the catalogue gave the server, the upstream tool name, the input schema and the output schema. If the server later publishes anything different there, the pin no longer matches and the tool stops resolving (T2010) until someone curates it again; a change of description or annotations notifies the curator and stops nothing ([ADR-0017](adr/0017-the-catalogue.md)). The pin is part of the definition's identity, so everything that uses the tool is re-checked when it changes. It is shown next to the tool's signature, not in effect rows: a pin in a row costs five tokens every time the row is read (annex D §8).
- **What the pin covers, and what it does not.** It covers a change of schema or identity after approval. It does not cover what the server does behind an unchanged interface, malicious content inside a result, a look-alike server, or a description that was already malicious when it was curated.
- **`Json` is read through a fixed set of accessors**, each of which can fail: `field(j, name)`, `at(j, index)`, `as_str(j)`, `as_int(j)`, `as_float(j)`, `as_bool(j)`, `as_list(j)`, `as_map(j)`, and `is_null(j)`. Dot access and indexing are not defined on `Json`. The names are provisional, like the rest of the prelude (§3).
- **Results are untrusted data.** A result is checked against the pinned output schema and fails with `ToolError` if it does not match. It stays inside the script as a typed value: only what the script returns reaches the model's context. That includes failures and panics: when a value in a failure or a panic report derives from a tool, the report gives its type and size and not its content (TRAMA-03 §3.4).
- **`ToolError` is a closed type** with the cases `Timeout`, `Refused`, `NotFound`, `InvalidResult`, `RateLimited` and `Other`. It carries no text from upstream, so a server cannot speak to the model through an error.
- **Grants.** The host decides per scope: allowed, ask, or denied. A script is type-checked before it runs; its row says everything it can touch, and if it asks for something denied it does not start (TRAMA-03 §5). A grant is never an argument the model fills in.

## 6. Laws

```trama
law shop.top_is_bounded(orders: [Order], n: Nat) = len(top(orders, n)) <= n
law shop.top_of_empty() = top([], 3) == []
```

- A law is a function that returns `Bool` and whose only possible effect is `fail` (T5001 otherwise). With no parameters it is an example; with parameters it is a property.
- **Generation.** Every input is decoded from a sequence of choices, and a generator is an ordinary function from choices to a value, derived from the type. The seed comes from the law's elaborated term with references abstracted, so the cache and the inputs agree: neither a rename nor editing the function under test changes the inputs a law is tried on.
- **A law changed together with the code it covers is reported as that.** A model that cannot make a test pass sometimes changes the test (annex I §2.8), and a law is text that the same call can rewrite or delete. When one call changes or removes a law and also changes something the law covers, the answer says so as a fact, runs the previous law against the new code and reports the result. A replacement that fewer mutants fail is reported as weaker ([ADR-0010](adr/0010-examples-and-law-strength.md)). The mark for a law known to fail, with its reason, is the honest way out and has to exist for that reason.
- **A law has three outcomes**, decided by the creator: it holds, it is broken, or it stopped, when a panic ended it. The law `top_is_bounded` of the first example stops on two totals past 2^63, and is not broken by them. **Open: whether generated integers reach the limits.** The proposal: they do, at a stated rate, since laws that avoid the limits miss the overflow errors the language is meant to catch.
- **A counterexample is committed.** When a law fails, the tool can write the input it found as a law without parameters marked as found, next to the law it broke, so that a reviewer and a fresh clone try it too. A law known to fail is marked as such in the text; an unmarked failing law fails `trama check`. The spellings of both marks are open. When the whole domain is small it is enumerated, and the answer says `exhaustive`. Generated floats are finite unless the law asks otherwise. Parameters of function type and `Json` parameters are not generated in v0.1 (T5005).
- **Shrinking** works on the sequence of choices, so no type needs a shrinker of its own. When an input breaks the law, the smallest one that still breaks it is reported, with the value obtained (T5002). The counterexample is kept as its sequence of choices and tried first on every later run.
- **An implementation always tries the same inputs for the same law; two implementations need not agree.** Making generation identical everywhere would turn a random generator, a size schedule and every pass of a shrinker into specification. The conformance corpus stores the inputs it wants tried, and a stored counterexample is a value that any implementation can run ([ADR-0016](adr/0016-other-languages-and-a-public-corpus.md)). The input reported is a small one that still breaks the law, not necessarily the smallest.
- **`implies`.** `a implies b` discards inputs that do not satisfy `a`. Every result reports the discard rate; when nearly everything is discarded the law proves nothing and is T5003.
- **A failure** inside a law breaks it, and **a panic** stops it; both are reported with the input that caused them.
- **When it runs.** A law is a node: it runs again when the hash of something it depends on changes, and its result is stored by hash. What did not change is not tested again.
- **What it blocks.** A broken law does not block saving a definition; it stays marked in its signature (`laws 3/4`) and in the answer. With `strict` it does block.
- **A law can be wrong.** In a study where an agent wrote property tests for 100 Python packages, 56% of its bug reports were valid on manual review (annex C §5.2). A failing law is therefore evidence to read and not a verdict, which is why the answer always carries the shrunk input and the value obtained.

## 7. Plans

**Stage 4.** Plans are not part of the surface of stages 1 and 2: the word is reserved, a `plan` definition is refused (T6000), and nothing in this section is implemented or tested until a native back end exists. The design is recorded here so that the rest of the language is not specified in a way that rules it out.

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
| **B. Reordering** | `simd`, `par`, `per_chunk` | Legal only on pure stages whose combining operation is associative **as the language defines it, panics included**. That is true by construction for `min`, `max`, `any`, `all`, `count` and for integer sums computed in a wider accumulator and checked once at the end. A loop that adds with a check at every step is not associative: `[-1, MAX, 1]` gives `MAX` in order and panics when split. Everything else is **tested** |
| **C. Substitution of an algorithm** | none | Not expressible in a plan. Replacing `sort_desc \|> take(n)` by a top-k selection is a rewrite rule of the toolchain, or a change to the code proposed by `trama_bench` and checked by comparing behaviour ([ADR-0012](adr/0012-rewrites-and-behaviour-reports.md)): the laws alone do not tell, since three readings of the sort in `shop.top` pass all four of its laws |

- **A directive that cannot be applied is an error**, never silently ignored (T6002), and one that would change the result is rejected (T6003).
- **The guarantee, exactly**: if the unplanned run returns a value, the planned run returns the same value; if the unplanned run panics, the planned run panics.
- **`approx(tol)`** is the only way to relax it: on a reduction of floats it allows reordering and fused operations. The tolerance is relative to the sum of the absolute values of the terms, and the plan is accepted as **tested**, never by construction: a reordered sum of single-precision floats can differ from the sequential one by far more than a small tolerance relative to the result, and the sequential one is usually the less accurate.
- **The tool says which level applied**: `by construction` or `tested`.
- **A second line of defence.** When a plan is saved, the planned version is compared against the unplanned one on the inputs of the function's laws and on generated inputs. A difference rejects the plan with the counterexample (T6004). This guards against bugs in the toolchain; it is not what the guarantee rests on.
- **The unplanned version is the reference.** It defines the meaning, and everything else is measured against it.
- **A plan is never needed.** An implementation may ignore every plan and still be correct. 

### 7.2 Directives proposed for stage 4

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
- **No concurrency in the surface.** Parallelism comes only from a plan, on pure code, from stage 4. Calling tools in parallel is outside v0.1 ([ADR-0013](adr/0013-runs-as-values.md) proposes it and postpones it).

## 9. Canonical text and projections

The canonical text is the elaborated form: what the author wrote plus what the compiler derived, in the one format the formatter produces ([ADR-0003](adr/0003-short-input-elaborated-canonical-text.md)). It is what Git holds and what a person reviews, and it reads without any tool. The formatter keeps the return type the author wrote, writes the effect row when it is not empty, and drops any `try`.

`trama_view` offers:

| Detail | What it returns |
|---|---|
| `sig` | One line: name, full signature, effects, state of its laws and self hash |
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
- Effect bounds that persist across edits made without them.
- Packages: sharing and versioning definitions between graphs.
- Macros and reflection are not planned for any version.
