# TRAMA

A typed language. A program is a list of named definitions: `fn`, `type` and `law`. There are no imports and no declaration order. A name may be qualified: `fn shop.top(...)` puts `top` in the namespace `shop`. `//` starts a comment.

## Types

```trama
type Point(x: Float, y: Float)                       // record: declared the way it is built
type Shape = Circle(center: Point, radius: Float) | Rect(Point, Point)
type UserId = distinct Nat                           // new type, same representation
type Index = Map[Str, [Nat]]                         // alias
type Tree[a] = Leaf | Node(Tree[a], a, Tree[a])      // generic: lowercase type variables
type MeanError = | EmptyInput                        // one variant: leading `|`
```

Built in: `Bool Int Nat Float Str Duration Time ()`, sized `I8..I64 U8..U64 F32 F64`, list `[a]`, `Map[k, v]`, `Set[a]`, tuple `(a, b)`, `Option[a]` (`Some(x)` or `None`), function `(a, b) -> c`. Maps and sets iterate in insertion order. Booleans are `true` and `false`.

Numbers: `Int` and `Nat` have 64 bits. A literal is whichever its use asks for, so `var total = 0` serves both. `len`, `count` and `enumerate` give `Nat`; `to_int(n)` turns one into an `Int`. Whole division is `div(a, b)` with `rem(a, b)`, or `floor_div(a, b)` with `mod(a, b)`; `/` is for `Float`. `range(a, b)` stops before `b`.

## Functions

```trama
fn area(shape: Shape) -> Float =
  match shape {
    Circle(radius: r) => 3.14159 * r * r
    Rect(a, b) => (b.x - a.x) * (b.y - a.y)
  }

fn mean(xs: [Float]) -> Float {
  if len(xs) == 0 { fail EmptyInput }
  var total = 0.0
  for x in xs { total += x }
  total / to_float(len(xs))
}
```

Write the parameter types and the return type; a function that returns nothing writes `-> ()`.

A body is `= expression` or a block; the value of a block is its last expression. A short block goes on one line: `if n < 0 { return 0 }`. `match` covers every case and takes literals, texts among them:

```trama
fn points(card: Str) -> Int =
  match card {
    "ace" => 4
    "king" => 3
    _ if len(card) == 1 => 1
    _ => 0
  }
```

## Bindings and control flow

```trama
let limit = 10                  // immutable: binding the name again is an error
var count = 0                   // variable: can be reassigned and updated in place
count += 1
let (q, r) = divmod(17, 5)      // tuples unpack
let label = if count > limit { "many" } else { "few" }
while count < limit { count += 1 }
var out = []                    // its type comes from what it is given later
for (i, x) in enumerate(xs) { out += [x + 1] }
out[0] = 7                      // changes one element
var seen = [:]
seen["a"] = true                // adds or changes a key
```

Also `break`, `continue`, `return`. Every new name takes `let` or `var`, except those a `for`, a `match` arm or a lambda introduces. Take a value out of an `Option` with `match`.

## Pipelines and lambdas

```trama
fn top(orders: [Order], n: Nat) -> [(CustomerId, Money)] =
  orders
  |> filter(.status == Paid)
  |> group_by(.customer)
  |> map((c, os) => (c, sum_by(os, .total)))
  |> sort_desc(.1)
  |> take(n)
```

- `x |> f(a)` is `f(x, a)`, and `x |> f` is `f(x)`. After a stage write only another stage, a comparison, `&&`, `||` or `catch`. Arithmetic, a field or a call needs parentheses: `(xs |> len) + 1`, `(xs |> sort).len()`.
- `x.f(a)` is the field `f`, called, if the type of `x` has one; otherwise it is `f(x, a)`. It never updates `x`.
- Lambdas: `x => x + 1`, `(a, b) => a + b`, `() => 0`. A function goes by its name too: `map(words, lower)`. A lambda with n parameters that receives an n-tuple unpacks it.
- An argument that **starts** with `.` is a lambda over that whole argument: `filter(xs, .age > 18 && .active)`. When the dot is not at the start, as in `filter(xs, len(.items) > 2)`, write the lambda: `filter(xs, x => len(x.items) > 2)`.

## Building and updating values

```trama
let p = Point(x: 1.0, y: 2.0)
let moved = p with (y: 5.0)
let box = Rect(p, moved)
let ages = ["ana": 31, "luz": 28]   // map; `[:]` is the empty map
let first = [3, 1, 2][0]            // from 0; out of range is a panic, and so is m[k] with k absent
```

Values have no identity: binding, passing or returning one behaves like a copy, and updating a `var` never changes another name.

## Failures

```trama
fn port(config: Map[Str, Str]) -> Nat =
  match get(config, "port") {
    Some(text) => parse_nat(text) catch { _ => 8080 }
    None => 8080
  }

fn port_of(text: Str) -> Nat {
  let config = parse_config(text)
  port(config)
}
```

`fail value` stops the function. The failure passes through the callers with no mark at the call. `expr catch { Pattern => fallback }` turns it into a value. Panics (index out of range, overflow, division by zero) are bugs and cannot be caught.

## Strings

`"{name} has {len(xs)}"` interpolates; the expression inside cannot hold quotes. Escapes: `\" \\ \n \t \r \{ \} \u{41}`, and no other. There are no multi-line strings and no single quotes.

## Laws

```trama
law top_is_bounded(orders: [Order], n: Nat) = len(top(orders, n)) <= n
law top_of_empty() = top([], 3) == []
law port_default(config: Map[Str, Str]) = !has(config, "port") implies port(config) == 8080
```

A law is a boolean function whose parameters are generated. Write laws only when you are asked for them.

## Line rules

Inside `{ }` items go on separate lines, or after `;`. Inside `( )` and `[ ]` items are separated by commas and line breaks are ignored. A line continues the previous one only if it starts with `|>`, `.`, `&&`, `||`, a comparison, `+`, `*`, `/`, `%`, `catch`, `with` or `else`. A line that starts with `(`, `[`, `-` or `!` is a new statement; to split a subtraction, leave the `-` at the end of the line.

## Prelude

Everything there is, with the arguments in this order. There is no other library: define what is missing.

```text
lists    len(xs) -> Nat   is_empty(xs) -> Bool   contains(xs, x) -> Bool   push(xs, x)
         concat(a, b)   flatten(xss)   take(xs, n)   drop(xs, n)   drop_last(xs, n)
         range(from, to)   enumerate(xs)   uniq(xs)   repeat(x, n)   sum(xs)   filter(xs, f)
         map(xs, f)   group_by(xs, f)   sum_by(xs, f)   sort(xs)   sort_by(xs, f)
         sort_desc(xs, f)   reverse(xs)   uniq_by(xs, f)   any(xs, f) -> Bool
         all(xs, f) -> Bool   count(xs, f) -> Nat   first(xs) -> Option[a]
         last(xs) -> Option[a]   minimum(xs) -> Option[a]   maximum(xs) -> Option[a]
         zip(a, b) -> [(a, b)]   index_of(xs, x) -> Option[Nat]   slice(xs, from, to)
numbers  min(a, b)   max(a, b)   to_float(n)   pow(a, b)   abs(x)   sqrt(x) -> Float
         to_nat(n)   to_int(n)   round(x) -> Int
         is_nan(x) -> Bool   same(a, b) -> Bool   div(a, b) -> Int   rem(a, b) -> Int
         floor_div(a, b) -> Int   mod(a, b) -> Int   divmod(a, b) -> (Nat, Nat)
         unreachable() -> Never
text     to_str(x) -> Str   lower(s) -> Str   upper(s) -> Str   trim(s) -> Str
         lines(s) -> [Str]   words(s) -> [Str]   chars(s) -> [Str]   split(s, sep) -> [Str]
         join(xs, sep) -> Str   slice(s, from, to) -> Str   replace(s, old, new) -> Str
         ord(c) -> Nat   chr(n) -> Str   starts_with(s, p) -> Bool
         ends_with(s, p) -> Bool   pad_left(s, width, fill) -> Str   find(s, sub) -> Option[Nat]
         split_once(s, sep) -> Option[(Str, Str)]
         parse_nat(s) -> Nat   parse_int(s) -> Int   parse_float(s) -> Float   each can fail
         // a digit is read by `parse_nat(c)?`, which fails on a letter; `ord` does not
maps     get(m, k) -> Option[val]   get_or(m, k, default)   has(m, k) -> Bool   put(m, k, v)
         remove(m, k)   keys(m)   values(m)   counts(xs)
time     now() -> Time   today()
Json     is_null(j) -> Bool
         field(j, name) -> Json   at(j, i) -> Json   as_str(j) -> Str   as_int(j) -> Int
         as_float(j) -> Float   as_bool(j) -> Bool   as_list(j) -> [Json]
         as_map(j) -> Map[Str, Json]   each can fail
```

A pure call whose value is dropped (`push(xs, 2)` alone) is an error: bind it, `xs = push(xs, 2)`.
