# Hand translation TRAMA -> Rust (scheme S, written before translating)
S1 Int -> i64, Nat -> u64; compile with -C overflow-checks=on (overflow, Nat below zero = panic). `/` `%` -> Rust `/` `%` (TRAMA-02 s3: truncating).
S2 Str -> String, [a] -> Vec<a>, tuple -> tuple, Option -> Option, record -> struct, sum -> enum (derive Clone, PartialEq, Debug).
S3 Parameters are owned. A value read again later is cloned at the earlier use; the last read moves. Prelude calls borrow read-only arguments.
S4 `x = e` -> `let x = e;`  `var x = e` -> `let mut x = e;`  `xs[i]` -> `xs[i as usize]`.
S5 A function that contains `fail` or calls one that fails returns Result<T, E>; `fail v` -> `return Err(v)`; a failing call -> `?`;
   `e catch { p => f }` -> `match e { Ok(v) => v, Err(p) => f }`. The tail expression is wrapped in Ok.
S6 "{a}{b}" -> format!("{}{}", a, b).
S7 Prelude names -> functions of module `p`, one fixed meaning each. Where TRAMA-02 s3 leaves the meaning open the shim records a CHOICE (C1..C10 in shim.rs).
S8 Types of literals, of `[]` and of derived returns are inferred BY HAND with the rules of TRAMA-02 s3 (literal defaults to Int unless unified). Each such inference is a judgment and is logged.
S9 The translator may not repair: a name that does not resolve, a type that does not unify, or a construct the semantics does not define is recorded as NOT TRANSLATABLE (= not solved), never fixed.
