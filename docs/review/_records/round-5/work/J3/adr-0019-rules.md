# ADR-0019 worked out: the rules as they should appear in TRAMA-02 §8

Reviewer J3, round 5. Blocks are tagged `text` because the frozen grammar has no `var` parameter
(`fn f(var xs: [Nat])` fails in `tools/check_examples.py` at 1:6).

## 1. Where "the same as taking the value and binding the result back" is false

ADR-0019 decision 1 says a call with a `var` parameter "is the same as taking the value and binding the result back".
Four cases where the two differ, or where the ADR's own restrictions make them differ:

| # | Case | "Bind the result back" | In place (what a `&mut` gives) |
|---|---|---|---|
| 1 | The callee fails after a partial update and the caller catches | The binding never happens: the caller's variable is unchanged | The caller sees the partial update |
| 2 | An argument reads the variable that is updated: `out.concat(out)` | Defined: `out = concat(out, out)` | Refused by the ADR ("two arguments of one call cannot overlap"), as in Hylo and Mojo |
| 3 | Two `var` arguments that may be one element: `swap(xs[i], xs[j])` | Defined for every `i`, `j` | Must be refused without knowing `i != j` |
| 4 | A lambda reads a `var` parameter | A read of a value, like any other | Refused by the ADR ("cannot be ... captured"), although the same lambda over a `var` local is legal (§8: capture by value) |

Case 1, as a program:

```text
type Zero = | Zero

fn add_all(var total: [Nat], xs: [Nat]) {
  for x in xs {
    if x == 0 { fail Zero }
    total.push(x)
  }
}

fn observe() -> Nat {
  var t = [1]
  t.add_all([2, 0]) catch { Zero => () }
  len(t)                      // 2 in place; 1 under "bind the result back"
}
```

What the others do, at their documentation:

- **Swift.** The reference defines in-out as copy-in copy-out and tells authors not to depend on the by-reference
  optimisation (The Swift Programming Language, Declarations, "In-Out Parameters"). On a thrown error the access ends
  normally and partial mutations of stored memory remain (McCall, "Clarifying the semantics of abnormally terminating a
  storage access", forums.swift.org/t/16244). The write access to an in-out argument begins after the other arguments
  have been evaluated (Memory Safety), so `out.concat(out)` is legal Swift and copies. Two in-out arguments that name the
  same variable are a compile error; two fields of one local struct are allowed; elements of one array are not.
- **Hylo.** `inout` arguments must be unique; `offset_inout(&v, by: v)` is an error and the fix is a written `v.copy()`;
  an `inout` parameter must be valid at entry and exit and is described as move-in/move-out
  (docs.hylo-lang.org/language-tour/functions-and-methods).
- **Mojo.** `mut` is described as an optimised replacement for copying and returning; a value passed `mut` may not be
  passed again in the same call, mutably or not, and the check is a compile error, not applied to trivial register types
  (mojolang.org/docs/manual/values/ownership).
- **Rust.** `&mut` is exclusive for its lifetime, checked statically; after `Err` or a caught unwind the referent holds
  whatever was written (Rustonomicon, "Exception Safety": a structure may be observed inconsistent, never unsafe).
- **Futhark** (not in the ADR's prior work). A `*` parameter is consumed and the caller may not use the argument or any
  alias afterwards, checked statically (language reference §3.11). It is the design "ownership, no in-place parameter".

Swift and Rust keep a partial update when the callee fails; neither is transactional. The Hylo and Mojo pages read do not
say what a failure leaves behind, and I did not look further. In all four, "the same as binding back" is stated or implied
only for calls that complete.

## 2. The decision this forces, and my answer

**A failure carries the state out.** The alternative, restoring the variable when a failure is caught, needs a snapshot at
every `catch` whose body updates a variable that is read afterwards: one whole copy per caught call, which in
`for t in txs { ledger.apply(t) catch { _ => () } }` is the quadratic loop the ADR exists to remove. It would be free only
with persistent collections (a HAMT map, an RRB vector), which give up the constant factor that the third pillar is judged
on. Models' habit agrees with the cheap answer: in Python, JavaScript, Rust, Swift and Go a mutation made before an
exception stays. What would change my mind: a census in which models, shown the program above, predict 1 more often than 2;
or translated code with persistent collections inside the 1.25 factor of docs/eval.

The existing language already has this rule and does not say so: updates to a local `var` inside an expression under
`catch` (program J2 in `adversarial/programs.md`).

## 3. Text proposed for TRAMA-02 §8 (replacing "the same as binding the result back")

**8.1 Modes.** A parameter of a `fn` is *read* (the default) or *updated* (`var`). In stage 1 only the first parameter may
be `var`. Laws, tools and lambdas have read parameters only, and a function type has no modes: a function whose first
parameter is `var` is not a value (T4006; pass a lambda).

**8.2 Meaning.** `fn f(var p: T, q…) -> R ! {fail E, ρ}` denotes the function
`f° : (T, Q…) -> (T, Result[R, E]) ! ρ`. It returns the final value of `p` on every exit, a failure included.
Hashes, laws and steps are defined on `f°`. "In place" is how a translator implements it and is not observable.

**8.3 The in-place call.** `place.f(args)` where the first parameter of `f` is `var`:

1. the index expressions inside `place` are evaluated, left to right;
2. `args` are evaluated, left to right, each to a value;
3. `place` is located (an index out of range or an absent key panics here);
4. `f°` is applied to the value at `place` and the values of step 2;
5. the first component of the result is written to `place`;
6. the call has the value `R`, or fails with `E`. Step 5 happens in both cases.

It may be a statement or an operand (`top = stack.pop()`). T2007 does not apply to it.

**8.4 The value call.** `f(e, args)`, and `e |> f(args)`, where the first parameter of `f` is `var`: `e` is any
expression. The call has the value `T` when `R` is `()`, and `(T, R)` otherwise. If `f` fails, the call fails and nothing
is updated. So `xs = push(xs, x)` means what it meant (ADR-0019 decision 5) with one definition of `push` and one signature,
`push(xs, 2)` alone is still T2007, and `x.f(a)` and `x = f(x, a)` are the same term exactly when `f` cannot fail.

**8.5 Places.** A place is a `var` local or a `var` parameter, followed by any number of `.field`, `.n` and `[index]`.
An immutable binding, a loop variable, a pattern variable and a temporary are not places (T2014, with the fix: `var`, or an
index loop).

**8.6 Nothing else can reach a place.** There are no globals and no references; a lambda cannot assign to a variable of the
function around it, and that rule (T2008) now covers in-place calls and `var` parameters. A lambda may *read* either: it
captures the value at its creation (§8), and the translator borrows it when the lambda is a literal argument of a prelude
combinator. So the only overlap is between a place and the arguments of the same call, and step 2 of 8.3 settles it: the
arguments are values before the update begins. `out.concat(out)` is legal and is reported (`copies out (passed while
updated, 4:14)`). No exclusivity diagnostic exists in stage 1.

**8.7 Passing on.** A `var` parameter is a place in the callee: `p.g(…)`, `p.field.g(…)`, assignment to a path, recursion.
Its value may be returned, stored or captured like any value; each is a copy unless it is the last read, and is reported.

**8.8 Loops.** The header of `for` is evaluated once, to a value. Updating the iterated variable in the body does not change
the iteration, and costs one reported copy.

**8.9 Effects.** Updating a parameter is not an effect and adds nothing to a row. A law may call such a function on its own
locals. The mode is part of the signature and of the signature hash; TRAMA-02 §1 ("the word `var` is not in [the deep
hash]") is restricted to local variables.

**8.10 Ownership, and the report of copies.** The rule is part of the language, so that the report is the same on every
implementation, a cached answer stays true, and a step can be charged for a copy (§4.5):

- a read parameter is borrowed: the callee never copies in order to read;
- a value moves at its last read on every path; a read inside a loop of a name bound outside it is a last read only when the
  name is assigned again before the next iteration on every path (`xs = f(xs)`);
- storing, returning or capturing a value that is read again, or a borrowed parameter, copies it; the copy is reported at
  that position with the later read;
- copies of types of fixed size (numbers, `Bool`, tuples and records of those) are not reported.

The report of a definition is therefore a function of its body and of the signatures it uses, never of another body. A
derived "consumed" mode for parameters that are stored (Nim's `sink`, Lean's borrow inference) removes copies this rule
keeps; it would be a derived part of the signature, in the signature hash, and waits for a measurement that asks for it.

## 4. The cases the brief names, under these rules

| Case | Program (sketch) | Result |
|---|---|---|
| Two arguments that overlap, one updated | `out.concat(out)` | Legal; argument is a value first; one reported copy (8.6) |
| Two updated arguments | `swap(xs[i], xs[j])` | Not expressible in stage 1 (8.1). `(xs[i], xs[j]) = (xs[j], xs[i])` is the form, once the checker accepts the target the EBNF allows |
| Argument is a part of the place | `ledger.audit(ledger.balances)` | Legal; copies `ledger.balances` (reported) |
| Index of the place is changed by an argument | `xs[len(xs) - 1].f(xs.pop())` | Index first (step 1), then `pop`, then locate: panics, out of range |
| Captured by a lambda, read | `xs \|> filter(x => !contains(seen, x))` with `var seen` | Legal; borrowed in translation |
| Captured by a lambda, updated | `xs \|> map(x => { seen.push(x); x })` | T2008, fix: a `for` loop |
| Passed on | `fn fill(var memo: Map[Nat, Nat], n: Nat) -> Nat { … memo.fill(n - 1) … }` | Legal (8.7) |
| Inside a pipeline, as a stage | `ledger \|> deposit(a, 5) \|> deposit(b, 3)` | Value calls (8.4): a new ledger; `ledger` unchanged |
| Inside a law | `law l(xs: [Nat]) { var ys = xs; ys.push(1); len(ys) == len(xs) + 1 }` | Legal; `xs` is not a place |
| Across a `catch` in the caller | `t.add_all([2, 0]) catch { Zero => () }` | `t` is `[1, 2]` (8.3 step 6) |
| A `catch` inside the callee | `p.step() catch { _ => () }` then more updates | All updates remain |
| Failure half-way, value call | `u = add_all(t, [2, 0]) catch { Zero => t }` | `u == t == [1]`; `t` is read again in the arm, so one reported copy |
| Failure half-way, nobody catches | propagates to the owner of the variable and beyond | Not observable |
| Panic half-way | aborts the run (§4.3) | Not observable; inside a law, the law fails |
| A loop variable | `for a in accts { a.balance += 1 }` | T2014 |
| The iterated variable | `for x in out { out.push(x) }` | Doubles `out`; one reported copy (8.8) |
| Effect rows | `fn log_all(var out: [Str], f: (Nat) -> Str, xs: [Nat]) { for x in xs { out.push(f(x)) } }` | Row `{f}`; if `f` fails at the third element, `out` holds two new items |
| Hashing | `out.push(x)` and `out = push(out, x)` | One term (`push` cannot fail) |
| Hashing | `t.add_all(ys)` and `t = add_all(t, ys)` | Two terms (they differ under `catch`) |
| A function value | `fold(xs, [], push)` | T4006; `(acc, x) => push(acc, x)` |
| A field named like the function | `q.push(1)` where `Queue` has a field `push` | The field (today's meaning); declaring such a field is T2013 |
| Text built in a loop | `var s = ""; for p in parts { s += p }` | Must be linear: a `var` of type `Str` is an owned buffer in translation. ADR-0019 decision 3 ("counts remain only for text") would make this loop quadratic |

## 5. What stage 1 does not need if these are taken

No exclusivity checker, no dynamic check, no new syntax at call sites, no second definition of any prelude function. The
translation to Rust is direct: `var` parameter is `&mut T`, a read parameter is `&T` (by value for fixed-size types), a
failure is `Result<R, E>` returned beside the `&mut`, and the value call is a three-line wrapper that takes `T` by value.

## 6. The strongest alternative, and why I did not choose it

**No `var` parameter at all: only the statement `x.f(a)` as sugar for `x = f(x, a)`, with moves.** It has one calling
convention, no modes, and the same tokens at the call. A translator moves `x` in and the result out, which is in place.
It fails on two things: a function that updates and also returns something (`pop`, a memo table) must return a pair at
every level of a recursion; and under `catch` the meaning is the transactional one, so a caught call copies. If the
census shows that functions of the shape "update and return" are rare in what models write, this is the better design and
8.1 to 8.4 shrink to one line.
