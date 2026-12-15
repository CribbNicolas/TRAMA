# Syntax (pilot zero/a)

- Function: `fn name(p: T, q: U) -> R { stmts; last_expr }` or `fn name(p: T) -> R = expr`. Last expression is the value; `return e` exits early. Default args: `initial: int = 0`. Overloading by parameter types allowed.
- Return type: `-> R` after the parameter list; omitted means unit `()`.
- Bindings: `let x = e` immutable, `var x = e` mutable; optional annotation `var m: {str: int} = {:}`. Compound assignment `+=` etc.
- In-place parameter: `mut c: Lru` in the definition; caller passes a `var` plainly (`c.put(k, v)`). Stdlib mutators (`push`, `pop`, `remove`) take `mut`; everything else (`sort`, `reverse`, `take`) returns a new value.
- Types: `int float str bool bytes`, list `[T]`, map `{K: V}`, set `#{T}`, tuple `(A, B)`, option `?T`, function `(A) -> B`.
- Record type: `type Sale = { region: str, amount: int }`; construct `Sale { region: "x", amount: 1 }`; field `s.region`; update `s with { amount: 2 }`.
- Sum type: `type Token = Ident(str) | Num(int) | LParen`; variants are bare constructors.
- Match: `match e { Pat => expr  Pat if guard => expr  A | B => expr  _ => expr }`, one arm per line; patterns: literals, constructors, tuples `(a, _)`, `Some(x)`, `None`. Exhaustive.
- Lambda: `|x| expr`, `|(a, b)| expr` destructures; named functions are values (`map(median)`).
- Chaining: uniform call syntax, `x.f(a)` == `f(x, a)`; e.g. `xs.sort_by(|p| p.0).take(k)`.
- Fail: `fail Variant(args)` — an expression of type never; error types are ordinary sum types.
- Propagate/catch: failures propagate by default (no marker). Handle with `e catch Pat => fallback` or `e catch { Pat => a  _ => b }`; the fallback may itself `fail`.
- Optional: `Some(x)` / `None`; `opt ?? default` (default may be `fail E`); match on it.
- Loops: `for x in xs {}`, `for (i, x) in xs.enumerate() {}`, `for i in 0..n {}` (`..=` inclusive), `while c {}`, `break`, `continue`.
- Literals: list `[1, 2]`, repeated `[0; n]`, map `{"a": 1}`, empty map `{:}`, set `#{1, 2}`, tuple `(1, "a")`, range `a..b`. Index `xs[i]` (out of range fails), slice `xs[a..b]`.
- Statements: newline or `;` separated; blocks `{}` are expressions; `if c { a } else { b }` is an expression. Comments `//`.
- Laws: `law name = bool_expr` (example) or `law name(x: T, y: U) = bool_expr` (compiler generates inputs).
