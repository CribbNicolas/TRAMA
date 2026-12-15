# probes

```trama
fn p.is_even(n: Nat) = if n == 0 { true } else { is_odd(n - 1) }
fn p.is_odd(n: Nat) = if n == 0 { false } else { is_even(n - 1) }
```

```trama
fn p.apply(f: (a) -> b, x: a) = f(x)
fn p.twice(f: (a) -> a, x: a) = f(f(x))
```

```trama
fn p.pick(xs: [a], i: Nat) = if i >= len(xs) { fail "range" } else if i == 7 { fail 7 } else { xs[i] }
```

```trama
fn p.dbl(x) = x + x
```

```trama
fn p.deep(n: Nat) = if n == 0 { 0 } else { 1 + deep(n - 1) }
```
