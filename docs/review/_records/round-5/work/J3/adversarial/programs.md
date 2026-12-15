# Adversarial programs: the specification does not determine the result, or whether the checker accepts

Reviewer J3, round 5. Every block tagged `trama` parses with the snapshot's `tools/check_examples.py`
(run: `python3 scratch-J3/tools/check_examples.py scratch-J3/adversarial`). Blocks tagged `trama-invalid`
are forms TRAMA-02 gives a meaning to and the grammar refuses.

Each group names the rule that is missing. "Proposed" is the answer I would write into TRAMA-02.

---

## A. Order of evaluation (TRAMA-02 has no rule for operands, arguments, `&&`, or the parts of an assignment)

Proposed: operands and arguments evaluate left to right; `&&` and `||` evaluate the right side only when needed;
in an assignment the index expressions of the target evaluate first (left to right), then the right side, then
the target is located (bounds check) and written.

### A1. Panic on the left, failure on the right

```trama
type Empty = | Empty

fn head(xs: [Nat]) -> Nat {
  if is_empty(xs) { fail Empty }
  xs[0]
}

fn a1(xs: [Nat]) = xs[0] + head(xs)

fn a1_caught() = a1([]) catch { Empty => 0 }
```

`a1_caught()` is 0 if the right operand runs first and a panic report if the left does. Proposed: panic.

### A2. Is `&&` short-circuit?

```trama
fn a2(xs: [Nat]) = len(xs) > 0 && xs[0] == 1

law a2_on_empty() = a2([]) == false
```

Proposed: the law passes. Without the rule it panics.

### A3. Two arguments that fail with different types

```trama
type BadA = | BadA
type BadB = | BadB

fn fa() -> Nat { fail BadA }
fn fb() -> Nat { fail BadB }
fn add(x: Nat, y: Nat) = x + y

fn a3() = add(fa(), fb()) catch {
  BadA => 1
  BadB => 2
}
```

1 or 2. Proposed: 1.

### A4. Index, right side and bounds check of one assignment

```trama
type Stop = | Stop

fn boom() -> Nat { fail Stop }

fn a4(xs: [Nat]) -> [Nat] {
  var out = xs
  out[len(out)] = boom()
  out
}

fn a4_caught() = a4([]) catch { Stop => [] }
```

The index is out of range and the right side fails. Proposed: `fail Stop` wins (the target is located last), so `a4_caught()` is `[]`.

### A5. A tuple assignment whose targets are the same element

The EBNF of TRAMA-01 §6 allows this target (`"(" target "," target ")"` with `target "[" expr "]"`); the checker refuses it
("a tuple of names"). One of the two is the grammar (TRAMA-01 §12 item 15).

```trama-invalid
fn a5(xs: [Nat], i: Nat, j: Nat) -> [Nat] {
  var out = xs
  (out[i], out[j]) = (out[j], 7)
  out
}

law a5_same_index() = a5([1, 2], 0, 0) == [7, 2]
```

Proposed: the right side is evaluated whole, then targets are written left to right; the law passes.

---

## B. A loop over a value that the body changes (nothing says the header is evaluated once, to a value)

### B1. A list that grows while it is iterated

```trama
fn b1(xs: [Nat]) -> [Nat] {
  var out = xs
  for x in out { out = push(out, x) }
  out
}

law b1_doubles() = b1([1, 2]) == [1, 2, 1, 2]
```

Proposed: the header is evaluated once and the loop runs over that value; the law passes. A translator that iterates `out` in place loops for ever or is refused by the target.

### B2. A map that gains keys while it is iterated

```trama
fn b2() -> Nat {
  var m = [1: 1]
  for (k, v) in m { m[k + 1] = v }
  len(m)
}
```

Proposed: 2.

### B3. A range whose bound is recomputed?

```trama
fn b3(xs: [Nat]) -> Nat {
  var rest = xs
  var total = 0
  for i in range(0, len(rest)) {
    rest = drop_last(rest, 1)
    if i < len(rest) { total += rest[i] }
  }
  total
}
```

Proposed: `range` is evaluated once. `b3([1, 2, 3, 4])` is 1 + 2 = 3.

---

## C. Scope and names (TRAMA-01 §6 says "no shadowing inside a function"; TRAMA-02 §3 says a name ends with its block; §12 item 16 says it is stated nowhere)

### C1. The same name after a block has ended

```trama
fn c1(n: Nat) -> Nat {
  if n > 0 {
    t = n * 2
    return t
  }
  t = 1
  t
}
```

Accepted by TRAMA-02 §3, T2004 by TRAMA-01 §6. Proposed: accepted.

### C2. The Python habit: "assigning" an immutable name from an inner block

```trama
fn c2(xs: [Int]) -> [Int] {
  best = 0
  var seen = []
  for x in xs {
    if x > best {
      best = x
      seen = push(seen, best)
    }
  }
  push(seen, best)
}
```

Under "T2004 is for binding a name twice in one block" the inner `best = x` is a new binding in a new block, it is read, so
T2006 does not fire, and the function returns the wrong answer in silence (`best` stays 0 outside). Proposed: binding a name
that is visible from an enclosing block of the same function is T2004 with the fix `var best`; only a name whose block has
ended may be bound again.

### C3. A local named like a prelude function

```trama
fn c3(text: Str) -> Nat {
  lines = lines(text)
  words = lines |> map(l => len(words(l)))
  sum(words)
}
```

TRAMA-02 §2 forbids defining a prelude name "in any namespace" and says nothing about a local. Is the right side of the
first line the function? Is `words(l)` inside the lambda a call of the local list? Proposed: T2004-style error T2011 with a
rename fix (`ls`, `counts`); the strongest alternative is a separate space for names in call position, which accepts this
program as written and is what the census should decide.

### C4. A parameter named like a prelude function

```trama
fn c4(first: Nat, last: Nat, len: Nat) -> [Nat] = take(range(first, last), len)
```

Proposed: the same rule as C3, applied at the header, where the fix is free to offer.

### C5. A lambda parameter or a pattern that reuses a visible name

```trama
fn c5(x: Nat, xs: [Nat], o: Option[Nat]) -> Nat {
  ys = map(xs, x => x + 1)
  match o {
    Some(o) => o + sum(ys)
    None => x
  }
}
```

T2004 twice, or two new scopes? Proposed: a lambda parameter and a pattern open a scope and may reuse a name (it is what every
model writes); a statement binding may not (C2).

### C6. `var` declared again over a parameter

```trama
fn c6(n: Nat) -> Nat {
  var n = n
  while n > 10 { n = n / 2 }
  n
}
```

Proposed: T2004 with the fix that renames; with ADR-0019 the spelling is `var n` in the header.

---

## D. Literals (TRAMA-02 §3 "Literals" lists Int, Nat and fixed sizes, and stops)

### D1. An integer literal where a Float is expected

```trama
fn d1(x: Float) = x * 2
```

Proposed: accepted; an integer literal may become a float type when its value is exactly representable.

### D2. One expression, three literals

```trama
fn d2() = 1 / 2 * 2.0
```

All three share one type. If D1 is accepted this is 1.0; if not it is T3001. Nothing lets it be 0.0. Proposed: 1.0.

### D3. A negative literal at Nat

```trama
fn d3(n: Nat) = n > -1
```

A panic every time it runs (§3: "going below zero in Nat is a panic"), or a type error? Proposed: T3012 at check time: a
literal out of the range of its type, the minus sign included.

### D4. The literal that only exists negated

```trama
fn d4() -> Int = -9223372036854775808

fn d4_too_big() = 9223372036854775808
```

Proposed: a `-` directly before an integer literal is part of the literal; `d4` is accepted and `d4_too_big` is T3012.

### D5. A literal at a type variable

```trama
fn d5(x: a) = x + 1

fn d5_half(x: a) = x / 2.0
```

`a: Num` is inferred, but can a literal take a rigid variable as its type? Proposed: an integer literal can (every `Num`
type has the integers that fit; the range check moves to each instance), a literal with a point cannot (T3001 unless `a` is
a float type, which v0.1 cannot say), so `d5` is accepted and `d5_half` refused.

### D6. Duration on the right

```trama
fn d6() = 2 * 30s
```

§3 lists `Duration * Int` only. Proposed: accepted, and `Int * Duration` added to the list.

---

## E. Inference order (§3: "a use ... that needs its type before anything has fixed it" makes acceptance depend on the order of traversal, which is not given)

### E1. Best so far

```trama
type Order(id: Nat, total: Int)

fn e1(orders: [Order]) -> Option[Order] {
  var best = None
  for o in orders {
    keep = match best {
      Some(b) => o.total > b.total
      None => true
    }
    if keep { best = Some(o) }
  }
  best
}
```

`b.total` is read before `best = Some(o)` is seen. Here the written return type saves it only if it is pushed into the
`var`; leave the `-> Option[Order]` out and nothing has fixed `b` at that point. Proposed: field access, indexing and `len`
on a type not yet known are deferred to the end of the function and decided then; T3011 only if still unknown.

### E2. The same without the annotation

```trama
type Item(name: Str, qty: Nat)

fn e2(items: [Item]) = {
  var best = None
  for it in items {
    bigger = match best {
      Some(b) => it.qty > b.qty
      None => true
    }
    if bigger { best = Some(it) }
  }
  best
}
```

Proposed: accepted, `Option[Item]`.

### E3. An empty list as the whole result

```trama
fn e3() = []

fn e3_typed() -> [a] = []
```

T3011 for the first; is the second accepted because the written type names a variable? Proposed: yes, and only then.

### E4. An element type that no rule needs

```trama
law e4() = len([]) == 0
```

T3011 by the letter of §3. Proposed: keep T3011; defaulting an unconstrained element type to `()` is the alternative and
hides mistakes.

### E5. A lambda that unpacks a pair, bound before it is used

```trama
fn e5(m: Map[Str, [Nat]]) -> [Nat] {
  f = (k, vs) => len(k) + len(vs)
  m |> map(f)
}

fn e5_inline(m: Map[Str, [Nat]]) -> [Nat] = m |> map((k, vs) => len(k) + len(vs))
```

TRAMA-01 §8 unpacks "a lambda with n parameters applied to an n-tuple". The inline form is accepted; is the bound one a
two-parameter function that does not fit `map`? `len(k)` on an unknown type is also deferred (E1). Proposed: unpacking is
decided where a function of n parameters meets an expected type of one tuple parameter, whatever expression supplies the
function; both are accepted.

### E6. A named function over pairs

```trama
fn weight(name: Str, qty: Nat) -> Nat = len(name) * qty

fn e6(m: Map[Str, Nat]) -> Nat = sum(m |> map(weight))
```

Proposed: accepted, by the same rule as E5.

### E7. A field of a lambda parameter with no expected type

```trama
type P(x: Int, y: Int)

fn e7(ps: [P]) -> [Int] {
  f = p => p.x + p.y
  map(ps, f)
}
```

Proposed: accepted by deferral (E1); a local lambda stays monomorphic.

---

## F. Rows of functions that are not called on the spot (§4.1)

### F1. Functions inside a parameter

```trama
fn f1(fs: [() -> Nat]) -> [Nat] = fs |> map(f => f())
```

"In a parameter `(a) -> b` with no row accepts any function; anywhere else it is pure." Is the element type of a list
parameter "in a parameter"? If it is, the row of `f1` needs a label and `fs` is not a function. Proposed: only a parameter
whose own type is a function type is open; a function type nested in another type is closed, and pure when no row is written.

### F2. A returned lambda that calls a parameter

```trama
fn f2(f: (Str) -> Nat) = s => f(s) + 1
```

The row of `f2` is empty and its return type is `(Str) -> Nat ! {f}`: a label of one signature inside a type that leaves it.
Proposed (TRAMA-01 §12 item 19, answered yes for stage 1): a function-typed parameter may be called and passed on as an
argument; returning it, storing it, or capturing it in a lambda that is returned or stored is T4005.

### F3. Catching whatever an open argument fails with

```trama
fn f3(f: () -> a, fallback: a) -> a = f() catch { _ => fallback }
```

The row is `{f}` less its failures, which no row can say. Proposed for stage 1: the row stays `{f}` (sound, and too large);
the exact form needs `..` and waits.

### F4. Recursion that wraps its function argument

```trama
fn stamp(x: Nat) -> Nat {
  t = now()
  if t == t { x } else { 0 }
}

fn f4(f: (Nat) -> Nat, n: Nat) -> Nat =
  if n == 0 { f(0) } else { f4(x => f(stamp(x)), n - 1) }
```

"Inference is a union of sets" does not say how a recursive call with a different function argument is solved.
Proposed: least fixed point of `row(f4) = {f} ∪ row(f4)[f := {f, clock}]`, which is `{f, clock}`; it terminates because
the set of labels is finite.

### F5. An open parameter stored in a field that is pure by default

```trama
type Handler(run: (Str) -> Str)

fn f5(f: (Str) -> Str) -> Handler = Handler(run: f)
```

Proposed: T4005 (F2). If item 19 is answered no, this needs `f: (Str) -> Str ! {}`.

---

## G. Failures (§4.2)

### G1. A bare name when two failure types are left

```trama
type BadA = | BadA
type BadB = | BadB

fn g1(x: Nat) -> Nat {
  if x == 0 { fail BadA }
  if x == 1 { fail BadB }
  x
}

fn g1_use(x: Nat) = g1(x) catch { e => len(to_str(e)) }
```

"a bare name ... matches whatever is left, at a type that is known only when one failure type is left". And when two are?
Proposed: T4003; `_` is the only catch-all over several types.

### G2. Failures that are not nominal

```trama
fn g2(x: Nat) -> Nat {
  if x == 0 { fail "zero" }
  if x == 1 { fail 404 }
  x
}

fn g2_use(x: Nat) = g2(x) catch {
  "zero" => 0
  code => code
}
```

A literal pattern is neither "a constructor of that type" nor "a pattern with a written type". Is `fail 404` a `Nat` or an
`Int`, given that nothing else fixes the literal? Proposed for stage 1: a failure value has a nominal type (T4007, with the
fix that declares one); then no typed pattern is needed in `catch` and the translator emits one sum per set of failures.

### G3. Two failure types with a constructor of the same name

```trama
type LookupError = NotFound | Ambiguous
type FileError = NotFound | Denied

fn g3(x: Nat) -> Nat {
  if x == 0 { fail LookupError.NotFound }
  if x == 1 { fail FileError.NotFound }
  x
}

fn g3_use(x: Nat) = g3(x) catch {
  NotFound => 0
  _ => 1
}
```

Proposed: T2001 on the unqualified `NotFound`, which lists both.

### G4. A failure whose type is a variable

```trama
fn g4(o: Option[a], e: err) -> a =
  match o {
    Some(x) => x
    None => fail e
  }

fn g4_two(a: Option[Nat], b: Option[Nat]) -> Nat = g4(a, "first") + g4(b, 2)
```

Is `fail err` a legal row? Proposed for stage 1: no (it follows from G2: a type variable is not nominal).

### G5. Does `take` stop the stages before it?

```trama
type Zero = | Zero

fn inv(x: Nat) -> Nat {
  if x == 0 { fail Zero }
  100 / x
}

fn g5() = [5, 0] |> map(inv) |> take(1)

fn g5_caught() = g5() catch { Zero => [] }
```

§4.4 orders `map` and `filter` element by element and says a binding, `sort` and `group_by` complete a stage. `take` is in
neither list: `[20]` if it stops the pipeline, `[]` if not. Proposed: every stage runs to the end of its input (`take`,
`first` and `any` included); stopping early is an optimisation allowed only where the skipped stages are total and pure.

### G6. A key function on a list that needs no comparison

```trama
type Zero = | Zero

fn key(x: Nat) -> Nat {
  if x == 0 { fail Zero }
  x
}

fn g6() = sort_by([0], key) catch { Zero => [] }
```

Proposed: a function argument of a prelude combinator is applied exactly once to every element, in index order, before any
other work; the result is `[]`.

### G7. Which function does `return` leave?

```trama
fn g7(xs: [Nat]) -> [Nat] = xs |> map(x => {
  if x == 0 { return 0 }
  x + 1
})
```

Proposed: `return` leaves the nearest lambda or `fn`, as `fail` does; `break` and `continue` inside a lambda are T2012.

---

## H. Floats (§3 says "open"; these are the cases)

### H1. Equality of lists that hold a NaN, in a function and in a law

```trama
fn same(xs: [Float], ys: [Float]) = xs == ys

law h1() {
  z = 0.0
  nan = z / z
  same([nan], [nan]) == ([nan] == [nan])
}
```

§3 gives lists the total order "inside laws": the right side is true and the left side is false, unless "inside" means
"while a law runs", in which case a function has two meanings. Proposed: one `==` everywhere, IEEE on scalars and
element by element on lists and records, so both sides are false; the total comparison is the named function `same(a, b)`.

### H2. `min` of the two zeros

```trama
fn h2() = (to_str(min(0.0, -0.0)), to_str(min(-0.0, 0.0)))
```

§4.4 says `min` does not depend on order; §3 says `-0.0` equals `0.0` in the total order. Both cannot hold, since the two
zeros print differently. Proposed: the total order puts `-0.0` below `0.0`; both are `"-0.0"`.

### H3. The two zeros as keys

```trama
fn h3() -> Nat {
  m = [0.0: "a", -0.0: "b"]
  len(m) + len(uniq([0.0, -0.0]))
}
```

Proposed: 4 (they are different keys under H2).

### H4. Division of a float by zero

```trama
fn h4(x: Float) = x / 0.0
```

§3: "dividing by zero is a panic", in a paragraph about integers; §4.4: "floats follow IEEE 754". Proposed: IEEE; no float
operation panics.

### H5. The sum of no floats

```trama
fn h5() -> Str {
  none = drop([1.0], 1)
  to_str(sum(none))
}
```

Proposed: `"0.0"`. (The IEEE identity of addition is `-0.0`, and the target's library changed its answer between versions.)

---

## I. Maps and indexes

### I1. Reading a key that is absent

```trama
fn i1(ws: [Str]) -> Map[Str, Nat] {
  var counts = [:]
  for w in ws { counts[w] += 1 }
  counts
}
```

The commonest loop a model writes. Proposed: reading `m[k]` for an absent key is a panic, `counts[w] += 1` included, and the
diagnostic of the checker (T3013, a compound assignment to a map element) offers `counts[w] = get_or(counts, w, 0) + 1`.

### I2. Updating a key keeps its place?

```trama
fn i2() -> [Str] {
  var m = ["a": 1, "b": 2]
  m["a"] = 3
  m |> map((k, v) => k)
}
```

Proposed: `["a", "b"]`; a key keeps the position of its first insertion until it is removed.

### I3. A map literal that repeats a key

```trama
fn i3() = len(["a": 1, "a": 2])
```

Proposed: T3014 when both keys are literals; otherwise the later value wins and the position is the first.

### I4. The type of an index

```trama
fn i4(xs: [Nat], i: Int) = xs[i]

fn i4_last(xs: [Nat]) = xs[len(xs) - 1]
```

Is `Int` an index? Proposed: an index is a `Nat` (T3001 for `i4`), and a literal index takes that type.

### I5. A range that runs backwards

```trama
fn i5() = len(range(5, 2))
```

Proposed: 0.

---

## J. Dropped values and blocks

### J1. A pure value dropped at the end of an inner block

```trama
fn j1(xs: [Nat], c: Bool) -> [Nat] {
  if c { push(xs, 1) }
  xs
}
```

T2007 speaks of "an expression used as a statement". Here the statement is the `if` and the value is that of its block.
Proposed: T2007 applies to the last expression of any block whose value is not used.

### J2. Updates made before a failure that is caught

```trama
type Stop = | Stop

fn j2() -> Nat {
  var t = [1]
  r = {
    t = push(t, 2)
    if len(t) > 1 { fail Stop }
    0
  } catch { Stop => 1 }
  len(t) + r
}
```

Proposed: 3. A `catch` restores nothing. This is the rule ADR-0019 inherits (see `adr-0019-rules.md`).

---

## K. ADR-0019 forms that already parse

### K1. A statement `x.f(a)` whose argument reads `x`

```trama
fn k1(xs: [Nat]) -> [Nat] {
  var out = xs
  out.push(len(out))
  out.concat(out)
  out
}
```

Proposed: arguments are evaluated to values before the update begins: `k1([5])` is `[5, 1, 5, 1]`, with one reported copy.

### K2. A field named like a function

```trama
type Queue(items: [Nat], push: (Nat) -> Nat)

fn k2(q: Queue) -> Nat {
  var copy = q
  copy.items.push(copy.push(1))
  len(copy.items)
}
```

`copy.push(1)` calls the field (today's meaning); `copy.items.push(…)` is the prelude function. Proposed: a field wins, and a
type that declares a field named like a function whose first parameter has that type is T2013.

### K3. A loop variable is not a place

```trama
type Acct(id: Nat, balance: Int)

fn k3(accts: [Acct]) -> [Acct] {
  var out = accts
  for a in out { a.balance += 1 }
  out
}
```

The Python habit. `a` is immutable: T2014 with the fix `for i in range(0, len(out)) { out[i].balance += 1 }`.

---

## Forms TRAMA-02 types and the grammar refuses

TRAMA-02 §3 gives `break`, `continue` and `return` the type `Never`, "which fits any place"; the grammar makes them statements.

```trama-invalid
fn skip(xs: [Option[Nat]]) -> Nat {
  var t = 0
  for x in xs {
    n = match x {
      None => continue
      Some(v) => v
    }
    t += n
  }
  t
}
```
