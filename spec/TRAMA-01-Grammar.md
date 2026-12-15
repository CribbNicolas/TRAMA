# TRAMA-01 — Grammar v0.1

Revised: 2026-12-14 · Status: **v0.1 proposed**, pending acceptance by the creator. Based on annexes [A](../docs/research/annexes/A-Languages-for-agents.md), [C](../docs/research/annexes/C-Performance-without-low-level-authoring.md) and [D](../docs/research/annexes/D-NERD-and-token-measurements.md).

Every block tagged `trama` in this repository is parsed by `tools/check_examples.py`; blocks tagged `trama-invalid` must fail. The checker parses and does not type-check.

## 1. General shape

A program is a set of named definitions: `fn`, `type`, `law` and `tool`, and `plan` from stage 4 (TRAMA-02 §7; until then the word is reserved and a plan is refused). There is no file header, no `import` and no order among definitions. The text an agent sends to `trama_put` holds one or more definitions; a script for `trama_run` holds statements and, when needed, local definitions ([TRAMA-03](TRAMA-03-MCP-Surface.md)).

Every construct starts with a keyword or with `name =`, and the parser decides in one pass with two tokens of lookahead (§11).

An agent writes the **short form**. The formatter saves the **canonical text**, which adds whatever the compiler derived: the return type, the effect row and the `try` marks ([ADR-0003](adr/0003-short-input-elaborated-canonical-text.md)). Both forms are valid input.

```trama
// Short form: what an agent sends.
fn shop.top(orders: [Order], n: Nat) =
  orders
  |> filter(.status == Paid)
  |> group_by(.customer)
  |> map((c, os) => (c, sum_by(os, .total)))
  |> sort_desc(.1)
  |> take(n)
```

```trama
// Canonical text: what is saved, and what a reviewer reads in Git.
type shop.Status = Pending | Paid | Refunded(reason: Str)
type shop.CustomerId = distinct Str
type shop.Money = Int                  // cents
type shop.Order(id: Nat, customer: CustomerId, total: Money, status: Status)

/// The `n` customers who paid the most, highest first.
fn shop.top(orders: [Order], n: Nat) -> [(CustomerId, Money)] =
  orders
  |> filter(.status == Paid)
  |> group_by(.customer)
  |> map((c, os) => (c, sum_by(os, .total)))
  |> sort_desc(.1)
  |> take(n)

law shop.top_is_bounded(orders: [Order], n: Nat) = len(top(orders, n)) <= n

plan shop.top {
  orders: columns
  filter, sum_by: simd
  group_by: presized
  self: par
}
```

## 2. Lexical rules

| Element | Rule |
|---|---|
| Encoding | UTF-8 without BOM. Line breaks are `\n` (the formatter normalises `\r\n`) |
| Whitespace | Insignificant, except the line break, which ends statements (§3). Indentation never means anything |
| Comments | `// line` and `/// documentation`. A comment alone on its line belongs to what follows it; a comment after code belongs to that line. No block comments |
| Name | `[a-z_][a-z0-9_]*`: functions, parameters, variables, fields and namespaces |
| Type name | `[A-Z][A-Za-z0-9]*`: types and constructors. The capital distinguishes a constructor from a variable in a pattern |
| Type variable | A lowercase name in type position: `a`, `k` |
| Qualified name | `name ('.' name)*`, as in `shop.top`. In an expression the dot is field access or qualification; resolution decides (TRAMA-02 §2) |
| Integer | `[0-9][0-9_]*` |
| Float | `[0-9][0-9_]* '.' [0-9][0-9_]*` with an optional exponent (`1.0e-5`). Not recognised after a `.`: `pair.0.1` is two tuple indexes |
| Duration | An integer followed without a space by `ms`, `s`, `min`, `h` or `d` (`250ms`, `30min`, `30d`). One token |
| String | `"..."` with escapes `\" \\ \n \t \{ \} \u{XXXX}`. `{expr}` interpolates; in v0.1 the interpolated expression cannot contain quotes. No multi-line strings |
| Boolean | `true`, `false` |
| Typed hole | `?` or `?name` (§10) |
| Hash | `@` followed by four or more lowercase hexadecimal digits (`@7c1e`). It appears only in tool output, next to a signature, and as a way to name a definition in `trama_view`; it is never part of a program |
| Punctuation | `( ) [ ] { } , : ; . = => -> \|> \| ! # @` and the operators of §7 |

Reserved words: `fn type law plan tool var if else match for in while break continue return fail try catch with implies distinct true false`.

`@name(...)` before a definition is reserved for annotations and is not part of v0.1.

## 3. Statement ends and line continuation

There are two kinds of delimiters, and each separates in one way only:

- Inside `{ }` there are **lines**: statements, arms of `match` and `catch`, entries of a `plan`. They are separated by a line break or by `;`.
- Inside `( )` and `[ ]` there are **lists**: arguments, parameters, fields, elements. They are separated by `,`, and line breaks do not count.

A line break ends the statement, with two exceptions:

1. The line ends in a binary operator, `,`, `=`, `=>`, `->` or an opening delimiter: the operand is missing.
2. The next line starts with `|>`, `.`, `&&`, `||`, `==`, `!=`, `<`, `<=`, `>`, `>=`, `+`, `*`, `/`, `%`, `catch`, `implies`, `with` or `else`; or with `|` inside a `type` definition.

Four tokens **never** continue the previous line, because they can start a statement: `(`, `[`, `-` and `!`. A call or an index keeps its opening bracket on the line of what it applies to, and a subtraction split across lines leaves the `-` at the end of the line.

```trama
total = price -
  discount                  // one statement: a subtraction

pair = compute(price)
(low, high) = pair          // two statements: the second unpacks the tuple

ok = low > 0
  && high < 100             // one statement
```

```trama-invalid
n = xs |> len + 1
```

The last case is T1012: after a pipeline stage, arithmetic goes in parentheses, as in `(xs |> len) + 1`.

## 4. Definitions

```ebnf
program    = { item sep } ;
item       = definition | statement ;      (* trama_put: definitions only · trama_run: both *)
sep        = newline | ";" ;

definition = fn_def | law_def | tool_def | type_def | plan_def ;
fn_def     = "fn" qname "(" [ params ] ")" [ "->" type ] [ effects ] body ;
law_def    = "law" qname "(" [ params ] ")" body ;
tool_def   = "tool" qname "(" [ params ] ")" "->" type effects ;
body       = "=" expr | block ;
params     = param { "," param } [ "," ] ;
param      = name ":" type ;
effects    = "!" "{" [ effect { "," effect } [ "," ] ] "}" ;
effect     = "fail" type | qname ;

type_def   = "type" [ qname "." ] TypeName [ "[" name { "," name } "]" ] ( "(" fields ")" | "=" type_rhs ) ;
fields     = field { "," field } [ "," ] ;
field      = name ":" type ;
type_rhs   = "distinct" type | sum | type ;
sum        = [ "|" ] variant { "|" variant } ;          (* at least one "|" *)
variant    = TypeName [ "(" ( fields | type { "," type } ) ")" ] ;

plan_def   = "plan" qname "{" [ plan_entry { sep plan_entry } ] "}" ;
plan_entry = target { "," target } ":" directive { directive } ;
target     = name [ "#" integer ] ;
directive  = name [ "(" [ args ] ")" ] ;
```

- **Names.** The name in a header may be qualified: `fn shop.top`, `type shop.Order`. Everything before the last dot is the namespace; a header with no dot defines a name in the root namespace. Inside a definition, a short name reaches the definitions of its own namespace (TRAMA-02 §2).
- **`fn`**. Parameter types are required. The return type and the effect row are derived: an agent leaves them out and the canonical text has them. A written return type is an annotation that the body is checked against (T3010). A written row is derived text and is derived again; a bound that an author wants kept has a spelling of its own, which the grammar does not have yet (TRAMA-02 §4.1; open decision 13 below). The body is `= expression` or a block.
- **`law`**. A property: a function that returns `Bool`. Its parameters are generated; with no parameters it is a fixed example (TRAMA-02 §6).
- **`tool`**. The signature of an external tool. The catalogue generates it from the tool's MCP schema; an agent reads it and does not write it (TRAMA-02 §5).
- **`type`**. Four forms, each recognised by what follows the name:

```trama
type Point(x: Float, y: Float)                  // record: declared the way it is built
type Shape = Circle(center: Point, radius: Float) | Rect(Point, Point)
type UserId = distinct Nat                      // a new type with the representation of Nat
type Index = Map[Str, [Nat]]                    // alias
type Tree[a] = Leaf | Node(Tree[a], a, Tree[a])
```

  A sum with a single variant takes a leading `|` (`type Token = | Token(Str)`); without a `|`, `type A = B` is an alias.

- **`plan`**. Entries of the form `target: directives`. A target is a parameter or a variable, the name of a function called in the body (`filter`; its second occurrence is `filter#2`), `loop` (the first loop; `loop#2` is the second) or `self` (the whole function). The v0.1 directives are in TRAMA-02 §7.

## 5. Types

```ebnf
type = "(" [ type { "," type } ] ")" [ "->" type [ effects ] ]     (* unit, tuple or function *)
     | "[" type "]"                                                 (* list *)
     | [ qname "." ] TypeName [ "[" type { "," type } "]" ]         (* nominal, with arguments *)
     | name ;                                                       (* type variable *)
```

`()` is the unit; `(A, B)` is a tuple; `(A, B) -> C` is a function, with an optional effect row (`(Str) -> Nat ! {fail ParseError}`). A single type in parentheses with no `->` is an error. An effect row next to a function type belongs to the innermost function.

## 6. Blocks and statements

```ebnf
block     = "{" [ statement { sep statement } ] "}" ;
statement = "var" name "=" expr
          | target assign_op expr
          | "for" pattern "in" expr block
          | "while" expr block
          | "return" [ expr ]
          | "break" | "continue"
          | expr ;
target    = name | target "." name | target "[" expr "]" | "(" target "," target { "," target } ")" ;
assign_op = "=" | "+=" | "-=" | "*=" | "/=" ;
```

- The value of a block is its last expression.
- `name = expr` binds a new **immutable** name. Binding a name that is visible at that point, from the same block or an enclosing one, is T2004, with the fix that makes the first binding a `var`. A name whose block has ended may be used again, so two loops may each bind `x`. Parameters of a lambda and names in a pattern open a scope of their own. The rule matters because of a habit: `best = 0` followed, inside a loop, by `best = x` would otherwise bind a second name and leave the first unchanged, in silence.
- `var name = expr` declares a variable. On a variable, `=` and the compound operators assign, including to a field or an element (`out[key] = value`, `acc += x`).
- `(q, r) = divmod(a, b)` unpacks a tuple; each name is bound or assigned according to what it is.
- A name that is bound and never read is T2006, so a typing mistake in an assignment does not go unnoticed.

```trama
fn fib(n: Nat) -> Nat {
  if n < 2 { return n }
  var a = 0
  var b = 1
  var i = 2
  while i <= n {
    (a, b) = (b, a + b)
    i += 1
  }
  b
}
```

## 7. Expressions

```ebnf
expr         = lambda | [ "try" ] catch_expr ;
lambda       = ( name | "(" [ lparam { "," lparam } ] ")" ) "=>" expr ;
lparam       = name | "(" lparam "," lparam { "," lparam } ")" ;
catch_expr   = implies_expr { "catch" arms } ;
implies_expr = or_expr [ "implies" implies_expr ] ;
or_expr      = and_expr { "||" and_expr } ;
and_expr     = cmp_expr { "&&" cmp_expr } ;
cmp_expr     = pipe_expr [ ( "==" | "!=" | "<" | "<=" | ">" | ">=" ) pipe_expr ] ;
pipe_expr    = add_expr { "|>" stage } ;
stage        = hole | ( name | TypeName ) { "." ( name | TypeName ) } [ "(" [ args ] ")" ] ;
add_expr     = mul_expr { ( "+" | "-" ) mul_expr } ;
mul_expr     = unary { ( "*" | "/" | "%" ) unary } ;
unary        = ( "-" | "!" | "fail" ) unary | postfix ;
postfix      = primary { "(" [ args ] ")" | "[" expr "]" | "." ( name | TypeName | integer )
                       | "with" "(" named { "," named } ")" } ;
args         = arg { "," arg } [ "," ] ;
arg          = [ name ":" ] expr ;
named        = name ":" expr ;
primary      = literal | name | TypeName | hole
             | "(" [ expr { "," expr } ] ")"                              (* unit, grouping or tuple *)
             | "[" [ expr { "," expr } [ "," ] ] "]"                      (* list *)
             | "[" ":" "]" | "[" expr ":" expr { "," expr ":" expr } [ "," ] "]"   (* map *)
             | "if" expr block [ "else" ( block | if_expr ) ]
             | "match" expr arms
             | block
             | "." ( name | integer ) ;                                   (* only as in §8 *)
arms         = "{" arm { sep arm } "}" ;
arm          = pattern [ "if" expr ] "=>" expr ;
```

Precedence, lowest first:

| Level | Operators | Associativity |
|---|---|---|
| 1 | `=>` (lambda) | right; the body extends as far as it can |
| 2 | `try` | prefix; covers the whole expression to its right |
| 3 | `catch { … }` | postfix |
| 4 | `implies` | right |
| 5 | `\|\|` | left |
| 6 | `&&` | left |
| 7 | `== != < <= > >=` | non-associative: `a < b < c` is T1011 |
| 8 | `\|>` | left |
| 9 | `+ -` | left |
| 10 | `* / %` | left |
| 11 | unary `-` and `!`, `fail` | prefix |
| 12 | call, index, `.field`, `with (…)` | postfix |

Rules the table does not show:

- **Pipeline.** `x |> f(a, b)` is `f(x, a, b)` and `x |> f` is `f(x)`. The right side of `|>` is a function name with its arguments, or a hole. Everything arithmetic on its left is the first argument: `a + b |> f` is `f(a + b)`. After a stage only another stage, a comparison, `&&`, `||`, `implies` or `catch` may follow.
- **Construction.** A record or a variant is built the way it is declared, with named or positional arguments: `Point(x: 1.0, y: 2.0)`, `Rect(p, q)`, `Leaf`. Named arguments exist only for constructors.
- **Update.** `value with (field: expr, …)` returns a copy with those fields changed.
- **Collections.** `[1, 2, 3]` is a list, `["a": 1, "b": 2]` a map, `[:]` the empty map and `(a, b)` a tuple. `{` in expression position always opens a block.
- **`if`.** As an expression it needs `else`; as a statement it may omit it. There is no ternary operator.
- **`try`.** It may only start an expression: a statement, an argument, an arm, a lambda body or a parenthesised group. It is a mark, not an operation (§10).
- **No** user-defined operator overloading, increments (`++`), bit operators or implicit conversion between numeric types.

```trama
p = Point(x: 1.0, y: 2.0)
q = p with (y: 5.0)
area = match shape {
  Circle(radius: r) => 3.14159 * r * r
  Rect(a, b) => (b.x - a.x) * (b.y - a.y)
}
label = if area > 100.0 { "large" } else { "small" }
names = ["ana": 3, "luz": 5]
```

## 8. Lambdas and arguments that start with a dot

`x => expr`, `(a, b) => expr` and `() => expr`. The body is an expression, which may be a block. A lambda with `n` parameters applied to an `n`-tuple unpacks it: over a map, `map((key, values) => …)` receives each pair.

An **argument that starts with `.`** is a one-parameter lambda whose body is that whole argument. Inside it, every leading `.field` refers to the same parameter:

```trama
paid = filter(orders, .status == Paid)             // o => o.status == Paid
wide = filter(rects, .width > .height * 2)         // r => r.width > r.height * 2
keys = sort_by(pairs, .0)                          // p => p.0
```

The rule looks only at the **start** of the argument. In `filter(orders, len(.items) > 2)` the argument of `filter` starts with `len`, so the implicit lambda is the argument of `len`, and that does not type-check (T3009, with the explicit lambda as its fix: `o => len(o.items) > 2`). Outside an argument, a leading `.` is a syntax error:

```trama-invalid
first = .name
```

## 9. Patterns

```ebnf
pattern      = "_" | name | literal | "-" number
             | TypeName [ "." TypeName ] [ "(" pattern_args ")" ]
             | "(" pattern "," pattern { "," pattern } ")" ;
pattern_args = pattern { "," pattern } | name ":" pattern { "," name ":" pattern } ;
```

A lowercase name binds; a name with a capital is a constructor. Named fields that are not mentioned are ignored. `match` must be exhaustive (T3005 lists the missing cases). A guard is `pattern if condition`; a lambda inside a guard goes in parentheses.

```trama
fn describe(status: Status, total: Money) -> Str =
  match status {
    Pending => "pending"
    Paid if total > 100_000 => "paid, large"
    Paid => "paid"
    Refunded(reason: why) => "refunded: {why}"
  }
```

## 10. Failures, `try` and holes

`fail value` ends the function with that value; its type enters the effect row as `fail Type`. A failure propagates through the callers on its own. `expr catch { arms }` handles it: the arms are patterns over the failure value, and what they do not cover keeps propagating (TRAMA-02 §4).

`try` marks a place where a failure coming from a call can leave the function. An agent does not have to write it: the formatter puts it in the canonical text and removes it where it no longer applies. A `try` on something that cannot fail is the warning T4004.

```trama
type ConfigError = MissingEquals(line: Nat) | EmptyKey(line: Nat)

fn port(config: Map[Str, Str]) -> Nat =
  match get(config, "port") {
    Some(text) => parse_nat(text) catch { _ => 8080 }
    None => 8080
  }

fn port_of(text: Str) -> Nat ! {fail ConfigError} {
  config = try parse_config(text)
  port(config)
}
```

`?` is a **typed hole**: a place the author cannot fill yet. Nothing is saved, and the answer gives the type expected there and up to six definitions of the graph that fit, best first (TRAMA-03 §3.3).

```trama
fn dedupe(users: [User]) -> [User] = users |> ?
```

## 11. A single-pass parser

The grammar is meant for a recursive-descent parser with Pratt parsing for expressions and no backtracking:

- Every token carries a `newline_before` flag. The rule of §3 is one check in the operator loop: a token with the flag continues the expression only if it is in the continuation list and the parser is not inside `( )` or `[ ]`.
- Two cover grammars. `( … )` followed by `=>` reinterprets the list just read as parameters; an expression followed by `=` or by a compound operator is reinterpreted as an assignment target. In both cases the shape is validated after it is read.
- `type X =` is decided by the next token: `distinct`, `|`, or a type name. After a type name, `|` or `(` means a sum; anything else means an alias. A type never has `(` directly after a name.
- A guard of `match` does not accept a lambda without parentheses, because `=>` closes the guard.
- `{` never continues an expression, so `if cond {`, `match value {`, `for x in xs {` and `while cond {` need no parentheses and no extra lookahead.

`tools/check_examples.py` implements exactly this in one file and is the reference until the real parser exists.

## 12. Open decisions in v0.1

For the creator to decide before the grammar is accepted:

1. **Derived parts of a signature.** Today the agent omits them and the formatter writes them (ADR-0003). The alternative is to require them on input, as the fourth priority of TRAMA-00, a small core with one way to do each thing, would ask.
2. **`try`.** Today a derived mark. The alternatives are no mark at all, or a mark the author must write (as in Zig and Swift). A third is to keep it out of stored text and show it only on request: in a change worked through by hand in review, removing one `catch` altered seven lines in three files and six of them were derived marks and rows, and a mark placed per statement does not say which call in the statement can fail. The row in a signature earns its place, since it shows how far a change reaches; whether `try` does is to be measured with seeded defects.
3. **Shadowing.** Today forbidden inside a function. The alternative is to allow `x = f(x)` as Rust does; it is a frequent habit of models, and T2004 comes with an automatic fix.
4. **Leading `.field`.** The only abbreviation with a scope rule to remember. If the evaluation shows it causes errors, it goes and only the explicit lambda remains.
5. **User-defined interfaces.** v0.1 has a closed set of constraints (`Eq`, `Ord`, `Hash`, `Num`); TRAMA-02 §3.
6. **Type ascription in expressions**, multi-line strings, block comments and bit operators: outside v0.1.
7. **Visibility.** Every definition is public within the graph. Whether a definition can be private to a namespace is undecided.
8. **A conditional value without braces.** `if c { a } else { b }` takes 9 tokens and `if c then a else b` takes 6 (annex D §8). The braced form would stay for statements.
9. **One-word names in the prelude.** A name with an underscore (`group_by`, `sum_by`, `to_str`) takes two tokens, or three in one of the tokenizers measured; a single common word takes one (annex D §8). The prelude is not fixed yet, and every name in it should be measured.
10. **Parameters that share a type.** `fn add(a, b: Float)` takes 12 tokens against 14 for `fn add(a: Float, b: Float)`. It is a second way to write the same thing.
11. **`let` for an immutable binding.** Today `name = expr` binds and `var name = expr` declares a variable. A bare `name = expr` looks like an assignment in Python and means the opposite; `let` costs one token and has the meaning Rust and Swift give it. `let` is also the first thing the probes show models writing.
12. **The precedence of `fail`.** Today it binds like a unary operator, so `fail a + b` is `(fail a) + b`. It should bind like `return`.
13. **Forms the semantics needs and the grammar lacks** (TRAMA-02 §3): the type of a binding (`name: T = expr`) and of a lambda parameter, the `where` clause as input, a form that turns a failure into a value, strings that hold braces and quotes, named arguments on calls to tools ([ADR-0017](adr/0017-the-catalogue.md)), a bound on effects (`! only {…}`), the open rest of a row in a parameter's type (`..`), and a pattern with a written type in a `catch` (TRAMA-02 §4.1, §4.2).
14. **Forms that parse and mean something else.** `"${name}"` keeps the `$`; a line that starts with `-` after a split expression is a new statement; `x.f(a)` is a field access followed by a call. Each becomes an error with a fix, or an accepted spelling ([ADR-0015](adr/0015-a-reader-fitted-to-its-authors.md)); the second is caught by T2007 once a checker exists.
15. **The grammar and `tools/check_examples.py` disagree in places** (and the checker reads the documented escape `"\u{00A0}"` as an interpolation and fails): the checker restores its position in one rule, accepts a pipeline after `catch` and an index after a stage, and the EBNF defines `target` twice and never defines the conditional expression. They are reconciled before stage 1, with the checker's behaviour on the canonical examples as the starting point.
16. **Forms a first author reached for and did not find**: several patterns in one arm (`A | B =>`), `return`, `break` and `continue` as the body of an arm, a quoted string inside an interpolation, and a local named like a tool namespace (T2009). The scope of a binding is stated in §6 and TRAMA-02 §3.
17. **`//` is a comment and, in Python, a division.** `h = total // 2` parses and means `h = total` (probe `c-01`). This is the kind of form TRAMA-00 rules out: a known spelling that silently means something else. Either comments take another lexeme (`#` has no second meaning in the languages models write most), or `//` between two operands on one line is an error with a fix. It is decided with the census and closed before stage 1 whatever the census says.
18. **Marks on laws.** A committed counterexample and a law known to fail each need a spelling (TRAMA-02 §6).
19. **Function parameters that cannot be stored or returned.** It would make the effect rule for functions handed on to functions unnecessary (TRAMA-02 §4.1), at the price of forbidding a table of handlers.
20. **Updating in place** ([ADR-0019](adr/0019-in-place-update-and-static-ownership.md)): `var` on a parameter, assignment to a path, and a call as a statement on a `var`.
21. **`x.f(a)` as `f(x, a)`.** Models write method calls in every major language, and today the form parses as a field access followed by a call. Either it means the call, or it is an error that names `f(x, a)` and `|>`.
22. **Bindings that can fail to match**: `if Pattern = expr`, `while Pattern = expr`, and `expr else fallback` on an `Option`. In review, taking a value out of a map or failing cost 22 tokens with `match` and 10 with `else`.
23. **A written return type on every named definition.** A derived return type that becomes the author's claim only repeats the body, mistakes included; requiring `->` costs a few tokens and gives the checker an independent claim. Against it: the short form is shorter. Both ways are run in stage 1.
24. **Division and remainder on signed integers** as named functions (TRAMA-02 §3), and bit operations.

**The grammar is frozen until the census has run.** Items 12 to 24 are known gaps; fixing them one at a time before measuring what models write would tune the notation to its reviewers.

Every item is decided by the creator. For items 3, 4, 8 to 11, 17 and 20 to 24 the census of stage 0.5 is the evidence ([docs/eval](../docs/eval/README.md)); item 17 and the reconciliation of item 15 are closed before stage 1 whatever it shows.

Measured and dropped: a projection without indentation. Formatting is about a quarter of the input tokens in brace languages (annex A §3.2), but on TRAMA's own examples removing all indentation saves about 4% (annex D §7): the tokenizers measured charge at most one token for the indentation of a line, whatever its depth.
