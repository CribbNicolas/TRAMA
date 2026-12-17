# TRAMA-01 — Grammar v0.1

Revised: 2026-12-15 · Status: **v0.1 proposed**, pending acceptance by the creator, with the syntax the creator decided for a first implementation ([TRAMA-00, "Decisions"](TRAMA-00-Principles-and-Scope.md), row "Syntax"). Based on annexes [A](../docs/research/annexes/A-Languages-for-agents.md), [C](../docs/research/annexes/C-Performance-without-low-level-authoring.md) and [D](../docs/research/annexes/D-NERD-and-token-measurements.md).

Every block tagged `trama` in this repository is parsed by `tools/check_examples.py`; blocks tagged `trama-invalid` must fail. The checker parses and does not type-check.

## 1. General shape

A program is a set of named definitions: `fn`, `type`, `law` and `tool`, and `plan` from stage 4 (TRAMA-02 §7; until then the word is reserved and a plan is refused). There is no file header, no `import` and no order among definitions. The text an agent sends to `trama_put` holds one or more definitions; a script for `trama_run` holds statements and, when needed, local definitions ([TRAMA-03](TRAMA-03-MCP-Surface.md)).

Every construct starts with a keyword or with `name =`, and the parser decides in one pass with two tokens of lookahead (§11).

An agent writes the program, return types included. The formatter saves it as the **canonical text**, which adds the one thing the compiler derives: the effect row ([ADR-0003](adr/0003-short-input-elaborated-canonical-text.md)). A `try` written on input is dropped (§10). Text with or without the row is valid input.

```trama
// What an agent sends. It is saved as it is, since the function has no effects.
fn shop.top(orders: [Order], n: Nat) -> [(CustomerId, Money)] =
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
| Encoding | UTF-8 without a byte order mark: a text that starts with U+FEFF is T1001, with a message that says to remove it. A line break is `\n` or `\r\n`, and the formatter writes `\n`; a `\r` not followed by `\n` is T1001, since tools disagree on whether it starts a line |
| Whitespace | A space or a tab, and nothing else: U+00A0, a form feed or any other space is T1001. Insignificant, except the line break, which ends statements (§3). Indentation never means anything |
| Comments | `// line` and `/// documentation`, exactly three slashes: `////` and more are a plain comment, as in Rust, where they are separators. A comment alone on its line belongs to what follows it; a comment after code belongs to that line. No block comments. A comment holds any character except a control character other than the tab (Unicode category Cc), U+2028, U+2029 and the characters that reorder text (below), which are T1019: an editor shows U+2028 as a line break, and what follows it looks like code and is not compiled. The rest of category Cf is allowed, so that a comment can be written in Persian or carry an emoji |
| Name | `[a-z_][a-z0-9_]*`: functions, parameters, variables, fields and namespaces |
| Type name | `[A-Z][A-Za-z0-9]*`: types and constructors. The capital distinguishes a constructor from a variable in a pattern |
| Type variable | A lowercase name in type position: `a`, `k` |
| Qualified name | `name ('.' name)*`, as in `shop.top`. In an expression the dot is field access or qualification; resolution decides (TRAMA-02 §2) |
| Integer | `[0-9]+ ( '_' [0-9]+ )*`: a `_` stands only between two digits, so `1_`, `1__0` and `1_s` are T1017. Not starting with `0` followed by a digit or `_`: `017` is 17 here and 15 in the languages that read it as octal, so it is T1014, with the fix `17`. A tuple index after a `.` is exempt (`pair.0`) |
| Float | An integer, then a fraction (`.` and digits, `_` as in an integer), an exponent (`e` or `E`, an optional sign, `[0-9]+`), or both: `1.5`, `1.0e-5`, and `1e5`, which every language reads so and the formatter writes `1.0e5`. The same rule for a leading `0`. `1.e5` and `1.5e` are T1017 |
| Duration | An integer followed without a space by `ms`, `s`, `min`, `h` or `d` (`250ms`, `30min`, `30d`). One token. A float takes no unit: `1.5s` is T1017, written `1500ms` |
| End of a number | A number or a duration ends before a letter, a digit or `_`: one directly after it is T1017, whose message lists the units (`5minx`, `3hd`, `0x10`). After a `.`, only a name or a plain integer `[0-9]+` is read, so `pair.0.1` is two tuple indexes and `x.5s` and `x.1e5` are T1017 |
| String | `"..."` with escapes `\" \\ \n \t \r \{ \} \u{XXXX}`, with one to six hexadecimal digits in `\u{}` naming a Unicode scalar value (U+0000 to U+D7FF, U+E000 to U+10FFFF). Any other escape is T1015, with the fix `\u{41}` for `\x41`. A character a reviewer cannot see is written as an escape: raw in a string, every character of the categories Cc, Cf, Zl and Zp of Unicode 16.0 is T1019, a tab and a NUL included, with its escape as the fix (`\t`, `\u{200D}`). `{expr}` interpolates; in v0.1 the interpolated expression cannot contain quotes. An error inside a string is reported at its character, and one inside an interpolation at the character where it is, with the start of the string as a note. No multi-line strings. `"A"` and `"\u{41}"` are the same text; the formatter writes the character itself unless this row says to escape it |
| Boolean | `true`, `false` |
| Typed hole | `?` or `?name` (§10) |
| Hash | `@` followed by four or more lowercase hexadecimal digits (`@7c1e`), and then nothing that could continue it: a letter, a digit or `_` directly after one is T1018 (`@abcx`). It appears only in tool output, next to a signature, and as a way to name a definition in `trama_view`; it is never part of a program |
| Text that reorders | U+202A to U+202E and U+2066 to U+2069 change the order in which text is shown, so that what a reviewer reads is not what is compiled ([Trojan Source](https://trojansource.codes/), by Boucher and Anderson, CVE-2021-42574). These are the nine code points of that attack, the same nine that Rust refuses in comments and literals by default since 1.56.1 ([its advisory](https://blog.rust-lang.org/2021/11/01/cve-2021-42574/); both VERIFIED). They are refused anywhere in a program: outside a string or a comment as any other character (T1001), and raw in a string or in a comment as T1019. In a string they are written as escapes |
| Punctuation | `( ) [ ] { } , : ; . = => -> \|> \| ! # @` and the operators of §7 |
| `--` | Not a token. Two adjacent `-` outside strings and comments are T1013: a decrement, prefix or postfix, or SQL's comment is meant, and the grammar would read a double negation, or a subtraction joined to the next line. `a - -b`, with a space, is a subtraction of a negation |

Reserved words: `fn type law plan tool let var if else match for in while break continue return fail try catch with implies distinct true false`.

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
let total = price -
  discount                  // one statement: a subtraction

let pair = compute(price)
let (low, high) = pair      // two statements: the second unpacks the tuple

let ok = low > 0
  && high < 100             // one statement
```

```trama-invalid
let n = xs |> len + 1
```

The last case is T1012: after a pipeline stage, arithmetic goes in parentheses, as in `(xs |> len) + 1`.

## 4. Definitions

```ebnf
program    = { item sep } ;
item       = definition | statement ;      (* trama_put: definitions only · trama_run: both *)
sep        = newline | ";" ;

definition = fn_def | law_def | tool_def | type_def | plan_def ;
fn_def     = "fn" qname "(" [ params ] ")" "->" type [ effects ] body ;
law_def    = "law" qname "(" [ params ] ")" body ;
tool_def   = "tool" qname "(" [ params ] ")" "->" type effects ;
body       = "=" expr | block ;
params     = param { "," param } [ "," ] ;
param      = name ":" type ;
effects    = "!" "{" [ effect { "," effect } [ "," ] ] "}" ;
effect     = "fail" type | qname ;
qname      = name { "." name } ;

type_def   = "type" [ qname "." ] TypeName [ "[" name { "," name } "]" ] ( "(" fields ")" | "=" type_rhs ) ;
fields     = field { "," field } [ "," ] ;
field      = name ":" type ;
type_rhs   = "distinct" type | sum | type ;
sum        = [ "|" ] variant { "|" variant } ;          (* at least one "|" *)
variant    = TypeName [ "(" ( fields | type { "," type } ) ")" ] ;

plan_def   = "plan" qname "{" [ plan_entry { sep plan_entry } ] "}" ;
plan_entry = plan_target { "," plan_target } ":" directive { directive } ;
plan_target = name [ "#" integer ] ;
directive  = name [ "(" [ args ] ")" ] ;
```

- **Names.** The name in a header may be qualified: `fn shop.top`, `type shop.Order`. Everything before the last dot is the namespace; a header with no dot defines a name in the root namespace. Inside a definition, a short name reaches the definitions of its own namespace (TRAMA-02 §2).
- **`fn`**. Parameter types and the return type are required; a function that returns nothing writes `-> ()`. The return type is the author's claim, and the body is checked against it (T3010). Without one the header is T1016, whose fix writes the type of the body when the checker can find it. The effect row is derived: an agent leaves it out and the canonical text has it. A written row is derived text and is derived again; a bound that an author wants kept has a spelling of its own, which the grammar does not have yet (TRAMA-02 §4.1; open decision 13 below). The body is `= expression` or a block.
- **`law`**. A property: a function that returns `Bool`, so it has no return type. Its parameters are generated; with no parameters it is a fixed example (TRAMA-02 §6).
- **`tool`**. The signature of an external tool. The catalogue generates it from the tool's MCP schema; an agent reads it and does not write it (TRAMA-02 §5).
- **`type`**. Four forms, each recognised by what follows the name:

```trama
type Point(x: Float, y: Float)                  // record: declared the way it is built
type Shape = Circle(center: Point, radius: Float) | Rect(Point, Point)
type UserId = distinct Nat                      // a new type with the representation of Nat
type Index = Map[Str, [Nat]]                    // alias
type Tree[a] = Leaf | Node(Tree[a], a, Tree[a])
```

  A sum with a single variant takes a leading `|` (`type Token = | Token(Str)`); without a `|`, `type A = B` is an alias. A sum of two variants or more may start with `|` or not, and the formatter writes it. A variant is a type name: `type T = Map[Str, Int] | B` is an alias followed by `|`, which is T1001.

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
statement = "let" pattern "=" expr
          | "var" name "=" expr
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
- `let name = expr` binds a new **immutable** name, and `let` with a pattern unpacks: `let (q, r) = divmod(a, b)`. A `let` pattern must always match: `_`, a name, a tuple of such patterns, or a record or the constructor of a type with one variant, with such patterns for its fields. `let Some(a) = g()` is T3012, with the fix that rewrites it as a `match`. Whether a pattern always matches depends on types, so the checker reports it and the parser accepts the text. Every new name a statement introduces takes `let`. The names of a `for`, of a `match` arm and the parameters of a lambda are introduced by those constructs and take none.
- An immutable name bound again is T2004: `let` on a name that is visible at that point, from the same block or an enclosing one, or `=` on a name bound with `let` or on a parameter. The fix makes the first binding a `var` and the second an assignment; for a parameter, it binds a `var` copy under another name. A name whose block has ended may be used again, so two loops may each bind `x`. Whether to allow binding a visible name again is item 3 of §12.
- `var name = expr` declares a variable.
- `=` and the compound operators assign, and only to a variable or to a field or element of one (`out[key] = value`, `acc += x`, `(a, b) = (b, a + b)`). `=` on a name that was never declared is T2011, with the fix that adds `let`.
- A name that is bound and never read is T2006, so a typing mistake in a binding does not go unnoticed.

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
             | "(" [ expr { "," expr } [ "," ] ] ")"                      (* unit, grouping or tuple; `(a,)` is T1022 *)
             | "[" [ expr { "," expr } [ "," ] ] "]"                      (* list *)
             | "[" ":" "]" | "[" expr ":" expr { "," expr ":" expr } [ "," ] "]"   (* map *)
             | if_expr
             | "match" expr arms
             | block
             | "." ( name | integer ) ;                                   (* only as in §8 *)
if_expr      = "if" expr block [ "else" ( block | if_expr ) ] ;
arms         = "{" arm { sep arm } "}" ;
arm          = pattern [ "if" expr ] "=>" expr ;
literal      = integer | float | duration | string | "true" | "false" ;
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

- **Pipeline.** `x |> f(a, b)` is `f(x, a, b)` and `x |> f` is `f(x)`. The right side of `|>` is a function name with its arguments, or a hole. Everything arithmetic on its left is the first argument: `a + b |> f` is `f(a + b)`. After a stage only another stage, a comparison, `&&`, `||`, `implies` or `catch` may follow. Arithmetic there is T1012. A call, an index, a field or `with` there is T1021, because a reader takes it as part of the stage: `a |> f(b).len()` is written `(a |> f(b)).len()`, and `a |> f[0]` is written `(a |> f)[0]`. A qualified name is part of the stage: `a |> f.g` and `orders |> shop.top(3)` call `f.g` and `shop.top`.
- **After `catch`.** The arms close with a brace, so the expression can go on only one way: what follows applies to all of it. `a catch { e => b } |> f` is `(a catch { e => b }) |> f`.
- **Construction.** A record or a variant is built the way it is declared, with named or positional arguments: `Point(x: 1.0, y: 2.0)`, `Rect(p, q)`, `Leaf`. Named arguments exist only for constructors.
- **Update.** `value with (field: expr, …)` returns a copy with those fields changed.
- **Collections.** `[1, 2, 3]` is a list, `["a": 1, "b": 2]` a map, `[:]` the empty map and `(a, b)` a tuple. There is no tuple of one: `(a,)` is T1022, since Python and Rust read it as one, and its fix is `a`; `(a, b,)` is a tuple of two. `{` in expression position always opens a block.
- **`if`.** As an expression it needs `else`; as a statement it may omit it. There is no ternary operator.
- **`try`.** Accepted on input where an expression starts (a statement, an argument, an arm, a lambda body or a parenthesised group), means nothing, and is dropped by the formatter (§10).
- **No** user-defined operator overloading, increments (`++`), bit operators or implicit conversion between numeric types.

```trama
let p = Point(x: 1.0, y: 2.0)
let q = p with (y: 5.0)
let area = match shape {
  Circle(radius: r) => 3.14159 * r * r
  Rect(a, b) => (b.x - a.x) * (b.y - a.y)
}
let label = if area > 100.0 { "large" } else { "small" }
let names = ["ana": 3, "luz": 5]
```

## 8. Lambdas and arguments that start with a dot

`x => expr`, `(a, b) => expr` and `() => expr`. The body is an expression, which may be a block. A lambda with `n` parameters applied to an `n`-tuple unpacks it: over a map, `map((key, values) => …)` receives each pair.

An **argument that starts with `.`** is a one-parameter lambda whose body is that whole argument. Inside it, every leading `.field` refers to the same parameter:

```trama
let paid = filter(orders, .status == Paid)         // o => o.status == Paid
let wide = filter(rects, .width > .height * 2)     // r => r.width > r.height * 2
let keys = sort_by(pairs, .0)                      // p => p.0
```

The rule looks only at the **start** of the argument. In `filter(orders, len(.items) > 2)` the argument of `filter` starts with `len`, so the implicit lambda is the argument of `len`, and that does not type-check (T3009, with the explicit lambda as its fix: `o => len(o.items) > 2`). Outside an argument, a leading `.` is a syntax error:

```trama-invalid
let first = .name
```

## 9. Patterns

```ebnf
pattern      = "_" | name | literal | "-" number
             | TypeName [ "." TypeName ] [ "(" pattern_args ")" ]
             | "(" pattern "," pattern { "," pattern } ")" ;
pattern_args = pattern { "," pattern } | name ":" pattern { "," name ":" pattern } ;
number       = integer | float | duration ;
```

A lowercase name binds; a name with a capital is a constructor. A string in a pattern is read as any string is: a brace in it is escaped (`"\{"`), and an interpolation is T1023, since a pattern cannot compute; the fix binds the value and compares it in a guard, `s if s == "{x}" =>`. Named fields that are not mentioned are ignored. `match` must be exhaustive (T3005 lists the missing cases). A guard is `pattern if condition`; a lambda inside a guard goes in parentheses.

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

There is no `try` in stored text: the `fail` types in a function's row say that a failure can leave it. Writing `try` before a call that can fail is a habit from two languages models know well, so on input it is accepted where an expression starts, means nothing, and the formatter drops it. No example in this repository shows it. Whether it is refused instead, with a message that failures propagate without a mark, waits for the census to count how often it is written.

```trama
type ConfigError = MissingEquals(line: Nat) | EmptyKey(line: Nat)

fn port(config: Map[Str, Str]) -> Nat =
  match get(config, "port") {
    Some(text) => parse_nat(text) catch { _ => 8080 }
    None => 8080
  }

fn port_of(text: Str) -> Nat ! {fail ConfigError} {
  let config = parse_config(text)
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
- Two cover grammars. `( … )` followed by `=>` reinterprets the list just read as parameters; an expression followed by `=` or by a compound operator is reinterpreted as an assignment target. In both cases the shape is validated after it is read. A binding starts with `let`, so it is never confused with an assignment; whether an assigned name was declared is for the pass over names (T2011).
- `type X =` is decided by at most two tokens, and no position is ever saved and restored: `distinct` starts a distinct type; `|` starts a sum; a type name followed by `|`, or by `(` on its line, starts a sum; anything else is an alias. A type never has `(` directly after a name.
- A guard of `match` does not accept a lambda without parentheses, because `=>` closes the guard.
- `{` never continues an expression, so `if cond {`, `match value {`, `for x in xs {` and `while cond {` need no parentheses and no extra lookahead.
- **Nesting is limited to 256 levels** (T1002), so that every pass over the tree, all of which recurse, has a bound on its stack. A level is an expression, a type or a pattern inside another, and each link of a chain: a field, a call, an index, an operator, a pipeline stage, a `catch`, a `with` and an `else if` each wrap what was read before them. So `a + a + …` with 256 terms is refused, and its message says it is a chain, with the fix to bind part of it with `let`. A second, larger limit for flat chains would need every later pass to walk them without recursion, which is work no program asks for yet.

Two implementations define what the grammar accepts, and are held to each other: `tools/check_examples.py`, one file in Python, and the Rust lexer and parser in `crates/core`, by `tools/check_lexer.py` and `tools/check_parser.py`. Together they caught every disagreement recorded in [crates/core/REFERENCE.md](../crates/core/REFERENCE.md). When the grammar chosen by measurement lands (T-015), the Rust parser becomes the definition and `check_examples.py` calls it.

## 12. Open decisions in v0.1

For the creator to decide before the grammar is accepted:

1. **Derived parts of a signature.** **Decided by the creator:** the return type is required on input (item 23); only the effect row is derived. What follows is the question as it stood. Today the agent omits them and the formatter writes them (ADR-0003). The alternative is to require them on input, as the fourth priority of TRAMA-00, a small core with one way to do each thing, would ask.
2. **`try`.** **Decided by the creator:** no `try` in stored text; on input it is accepted and dropped (§10), and the census says whether to refuse it. What follows is the question as it stood. Today a derived mark. The alternatives are no mark at all, or a mark the author must write (as in Zig and Swift). A third is to keep it out of stored text and show it only on request: in a change worked through by hand in review, removing one `catch` altered seven lines in three files and six of them were derived marks and rows, and a mark placed per statement does not say which call in the statement can fail. The row in a signature earns its place, since it shows how far a change reaches; whether `try` does is to be measured with seeded defects.
3. **Shadowing.** Today forbidden inside a function. The alternative is to allow `let x = f(x)` as Rust does; it is a frequent habit of models, and T2004 comes with an automatic fix.
4. **Leading `.field`.** The only abbreviation with a scope rule to remember. If the evaluation shows it causes errors, it goes and only the explicit lambda remains.
5. **User-defined interfaces.** v0.1 has a closed set of constraints (`Eq`, `Ord`, `Hash`, `Num`); TRAMA-02 §3.
6. **Type ascription in expressions**, multi-line strings, block comments and bit operators: outside v0.1.
7. **Visibility.** Every definition is public within the graph. Whether a definition can be private to a namespace is undecided.
8. **A conditional value without braces.** `if c { a } else { b }` takes 9 tokens and `if c then a else b` takes 6 (annex D §8). The braced form would stay for statements.
9. **One-word names in the prelude.** A name with an underscore (`group_by`, `sum_by`, `to_str`) takes two tokens, or three in one of the tokenizers measured; a single common word takes one (annex D §8). The prelude is not fixed yet, and every name in it should be measured.
10. **Parameters that share a type.** `fn add(a, b: Float) -> Float` takes 14 tokens against 16 for `fn add(a: Float, b: Float) -> Float`. It is a second way to write the same thing.
11. **`let` for an immutable binding.** **Decided by the creator:** `let`, before every new name a statement introduces (§6). What follows is the question as it stood. Today `name = expr` binds and `var name = expr` declares a variable. A bare `name = expr` looks like an assignment in Python and means the opposite; `let` costs one token and has the meaning Rust and Swift give it. `let` is also the first thing the probes show models writing.
12. **The precedence of `fail`.** Today it binds like a unary operator, so `fail a + b` is `(fail a) + b`. It should bind like `return`.
13. **Forms the semantics needs and the grammar lacks** (TRAMA-02 §3): the type of a binding (`name: T = expr`) and of a lambda parameter, the `where` clause as input, a form that turns a failure into a value, strings that hold braces and quotes, named arguments on calls to tools ([ADR-0017](adr/0017-the-catalogue.md)), a bound on effects (`! only {…}`), the open rest of a row in a parameter's type (`..`), and a pattern with a written type in a `catch` (TRAMA-02 §4.1, §4.2).
14. **Forms that parse and mean something else.** **Decided by the creator** for three: `--` is T1013 and a number with a leading zero is T1014 (§2), both found by research ([round 7](../research/claude/round-7.md)), and `x.f(a)` is item 21. Still open: `"${name}"` keeps the `$`, and a line that starts with `-` after a split expression is a new statement. Each becomes an error with a fix, or an accepted spelling ([ADR-0015](adr/0015-a-reader-fitted-to-its-authors.md)); the second is caught by T2007 once a checker exists.
15. **The grammar and `tools/check_examples.py` disagreed in places.** **Closed by the creator** ([T-013](../docs/tasks/T-013-reconcile-the-grammar-and-the-reference.md)): each place is decided and written in §2, §4, §7, §9 and §11, and both parsers do what the text says. One cost is known and accepted: a string cannot hold a raw character of category Cf, and that category holds U+200C and U+200D, which join emoji and are ordinary spelling in Persian and several Indic scripts, so such text is written with escapes in a string. It is revisited when a real program needs it, and only for Cf: never for Cc, Zl, Zp or the characters that reorder text.
16. **Forms a first author reached for and did not find**: several patterns in one arm (`A | B =>`), `return`, `break` and `continue` as the body of an arm, a quoted string inside an interpolation, and a local named like a tool namespace (T2009). The scope of a binding is stated in §6 and TRAMA-02 §3.
17. **`//` is a comment and, in Python, a division.** `let h = total // 2` parses and means `let h = total` (probe `c-01`). This is the kind of form TRAMA-00 rules out: a known spelling that silently means something else. Either comments take another lexeme (`#` has no second meaning in the languages models write most), or `//` between two operands on one line is an error with a fix. It is decided with the census and closed before stage 1 whatever the census says.
18. **Marks on laws.** A committed counterexample and a law known to fail each need a spelling (TRAMA-02 §6).
19. **Function parameters that cannot be stored or returned.** It would make the effect rule for functions handed on to functions unnecessary (TRAMA-02 §4.1), at the price of forbidding a table of handlers.
20. **Updating in place** ([ADR-0019](adr/0019-in-place-update-and-static-ownership.md)): `var` on a parameter, assignment to a path, and a call as a statement on a `var`.
21. **`x.f(a)` as `f(x, a)`.** **Decided by the creator:** `x.f(a)` is the field `f`, called, if the type of `x` has one, and otherwise `f(x, a)` (TRAMA-02 §2). It does not update `x`; the form that does waits for item 20. What follows is the question as it stood. Models write method calls in every major language, and today the form parses as a field access followed by a call. Either it means the call, or it is an error that names `f(x, a)` and `|>`.
22. **Bindings that can fail to match.** **Decided by the creator:** `let` takes only a pattern that always matches (§6, T3012), so that no accepted program is left without a meaning. What stays open is the comfortable form, to be chosen by measurement in T-011: `if Pattern = expr`, `while Pattern = expr`, and `expr else fallback` on an `Option`. In review, taking a value out of a map or failing cost 22 tokens with `match` and 10 with `else`.
23. **A written return type on every named definition.** **Decided by the creator:** required on `fn`, `-> ()` for a function that returns nothing; a `law` has none (§4). What follows is the question as it stood. A derived return type that becomes the author's claim only repeats the body, mistakes included; requiring `->` costs a few tokens and gives the checker an independent claim. Against it: the short form is shorter. Both ways are run in stage 1. *Measured after the decision* ([annex D](../docs/research/annexes/D-NERD-and-token-measurements.md) §5): over six small samples TRAMA went from 4.9% to 11.7% above untyped Python. The creator keeps the decision: small functions are the worst case for the weight of a signature; a written return type is what lets a reader use a signature without opening the body, which the tool surface of stage 1 depends on; and the difference is in tokens of text, below the threshold of a quarter. Required against optional is compared in stage 1, once the checker exists, by attempts until a correct program and tokens read per change ([IDEAS](../docs/review/IDEAS.md)); T-010 reports only the share of generated tokens that are return types.
24. **Division and remainder on signed integers** as named functions (TRAMA-02 §3), and bit operations. **Decided by the creator** for division and remainder: integer `/` is an error, with `div`, `rem`, `floor_div` and `mod` in the prelude; `%` is an error on `Int` and stays on `Nat`. Bit operations are still open.

**The grammar is frozen until the census has run.** Items 12 to 24 are known gaps; fixing them one at a time before measuring what models write would tune the notation to its reviewers.

Every item is decided by the creator. For items 3, 4, 8 to 10, 17, 20, 22 and 24 the census of stage 0.5 is the evidence ([docs/eval](../docs/eval/README.md)); item 17 is closed before stage 1 whatever it shows.

Measured and dropped: a projection without indentation. Formatting is about a quarter of the input tokens in brace languages (annex A §3.2), but on TRAMA's own examples removing all indentation saves about 4% (annex D §7): the tokenizers measured charge at most one token for the indentation of a line, whatever its depth.
