# Translation scheme used in the spike (written before the translations)

Three levels are kept apart so that what each analysis buys can be measured.

- **v0, naive**: every heap value is counted; every use of a name takes a reference; an update tests uniqueness and copies when shared.
- **v1, mechanical** (what the examples follow): v0 plus two analyses local to one function: the last use of a name moves it, and a parameter the body only reads is borrowed. A temporary is dropped after its last use. Pipeline stages are run one after another, each producing a list.
- **v2**: v1 plus (a) the uniqueness test hoisted out of a loop that creates no second holder, (b) adjacent stages fused when the order of stops cannot be observed, (c) owned arguments reused in place by prelude functions. v3 adds (d) a group that is only folded is never built.

| TRAMA | Rust | C |
|---|---|---|
| record | `#[derive(Clone, PartialEq)] struct` | `struct` + emitted `_clone`, `_drop`, `_eq` per type |
| sum type | `enum`, exhaustive `match` | `struct { tag; union }` + emitted clone, drop, eq; `switch` with no default |
| `distinct T` | tuple struct, derives listed explicitly | `typedef` (no check in the target) |
| `Int`, `Nat` | `i64`, `u64`; every `+ - * / %` is a call to `add_i(a, b, pos)` on `checked_*` | `__builtin_*_overflow` + `tr_panic(kind, pos)` |
| `[a]` as a value | `Rc<Vec<T>>`; update through `Rc::make_mut` | header `{rc, len, cap}` + data, one instance per element type by macro; `_unique()` before a write |
| `Str` | `Rc<str>` (immutable, never copied on write) | counted header + bytes |
| `Map[k, v]` | `Rc<OMap>`: `Vec<(K, V)>` in insertion order + `HashMap<K, usize>`; equality ignores order | entries array + open-addressing index, one instance per value type by macro, `Str` keys only |
| binding, argument | v1: move at last use, `Rc::clone` otherwise; read-only parameter `&T` | v1: `rc++` unless last use; read-only parameter passed without a count |
| `x.f = e`, `xs[i] = e`, `v with (f: e)` | `at_mut`; `T { f: e, ..v.clone() }` | `_unique()` then store; struct copy + clone of the other fields |
| `fail` / `try` / `catch` | `Result<T, E>`; `try` is `?`; `catch` is a `match` whose last arm returns what is not covered | emitted `struct { bool ok; union { T v; E e; } }` per pair; `try` is test, drop of live values, return |
| row with two failure types | one emitted `enum` per distinct row, with conversions | one emitted tagged union per distinct row |
| effect (`clock`, a tool scope) | a `&mut dyn Host` parameter on every function whose row has one | a `TrHost*` parameter |
| lambda in a prelude call | closure `impl FnMut(&T) -> U`; a failing lambda needs the `try_` variant of the function | the stage is emitted as a loop with the lambda body inside (no closure object) |
| pipeline | one `let tN = stage(&tN-1, …)` per stage | one loop per stage |
| `for x in xs` | iteration over the list as it was at the start (a held reference) | index loop over a held reference |
| law | `fn law_…(inputs) -> bool` (or `Result<bool, E>`), run by `run_law` with `catch_unwind` | function + runner; a panic ends the process (or `longjmp`, leaking) |
| panic | `trama_panic(kind, pos)`, `pos` a constant naming definition, line and column | the same, `_Noreturn` |
| depth limit | an extra `depth` argument on functions that are part of a cycle of calls | the same |
