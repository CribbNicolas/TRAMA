# J2 scratch: typing and effect rules that TRAMA-02 v0.1 implies for a core

Marks: [S] stated by the spec; [C] my choice, the spec is silent or says two things (each [C] is a finding or part of one).

## 0. Syntax of types and rows

    T ::= Bool | Str | () | Int | Nat | Float | ... | [T] | Map[T,T] | Set[T] | (T,..,T) | Option[T]
        | N[T..]                      nominal (record, sum, distinct), alias expanded
        | a                           rigid type variable of the enclosing signature
        | (T,..,T) -> T ! R           function
        | Never
    R ::= finite set of labels L
    L ::= clock | random | s.scope | fail T | p        p = a parameter of the enclosing fn whose type is a
                                                       function type written with no row

[C-0a] A parameter `p: (A) -> B` with no row introduces one rigid effect variable, written `p`. So `{p}` IS a
row variable: rank 1, one per function-typed parameter, never unified, only substituted at calls. The spec
says "no row variables"; operationally there is no other reading of "at a call the label is replaced by the
row of the argument".
[C-0b] A function type with no row anywhere else (inside a list, record field, Option, tuple, a return type,
the parameter of a function-typed parameter) means `! {}`. Same token string, two meanings by position.
Proposed: canonical text always writes the row except at the top of a parameter type.
[C-0c] `p` may occur in rows inside the *return type* (compose) and in the types of local bindings.
The spec only speaks of the function's own row.
[C-0d] Parameters named `clock` / `random` of function type collide with the built-in labels: reject.
[C-0e] `fn f() -> (Nat) -> Nat ! {clock}`: TRAMA-01 §5 gives the row to the innermost function, so a function
with a non-empty row of its own that returns a pure function cannot be printed by "write the row when it is
not empty" (checker accepts `-> (Nat) -> Nat ! {} ! {random}`; `tool` cannot be written at all in that case).

## 1. Judgement

    Γ ⊢ e ⇒ T ! R      synthesis          Γ ⊢ e ⇐ T ! R      checking against an expected type
    Γ holds locals (immutable or var), rigid type vars, rigid effect vars, the group's provisional signatures.

[C-1] The spec says "local inference", "takes its type from the place that expects them". The canonical
examples need more than a syntactic expected type:
  - settings.parse: `var out = [:]` gets Map[Str,Str] from a statement four lines later;
  - kernel.histogram: `repeat(0, 256)` is [Nat] only because the *written return type* says so;
  - kernel law: `norm2(xs) >= 0.0` compares F32 with a literal that §3 says is Float.
So the algorithm is: bidirectional, plus unification variables scoped to ONE function body, solved at the end
of the body; integer literal = variable restricted to {Int, Nat, I*, U*} or a rigid `a: Num`, default Int;
float literal = variable restricted to {Float, F32, F64}, default Float; a variable still free at the end is
T3011. No let-generalisation: a local lambda is monomorphic [C-1b].

## 2. Rules

Var        Γ(x) = T                                   ⊢ x ⇒ T ! {}
Global     g : ∀ā. (P̄) -> T ! R where C̄               ⊢ g ⇒ inst(...) ! {}
           [C-2a] when g has parameter labels and is used as a VALUE (not called), its type cannot be
           written: function types carry no parameter names (`(xs: [a], f: ...) -> ..` does not parse).
           Rule chosen: a parameter-labelled function may only be called; as a value it must be eta-expanded,
           and a lambda is never effect-polymorphic (its parameters get concrete rows from the expected type).
Bind       ⊢ e ⇒ T ! R,  x ∉ dom(Γ in scope)          ⊢ x = e ; Γ,x:T ! R
           [C-2b] T2004 fires when the name is IN SCOPE (parameter, enclosing block, enclosing function's
           local). Sibling scopes may reuse a name (two arms binding `v`, two lambdas using `x`). Read
           literally ("again in the same function") the spec forbids `map(x => ..) |> filter(x => ..)`.
           [C-2c] A local may not take the name of a prelude function or of a definition of its namespace
           it then calls; or: locals shadow definitions silently. Skill example `var count = 0` collides
           with the prelude `count`. Chosen: allowed, local wins, and calling it is T3xxx with a note.
Call       ⊢ g ⇒ (P1..Pn) -> T ! Rg   (labels p_i for unrowed function parameters)
           ⊢ e_i ⇐ P_i ! R_i   left to right; for p_i let ρ_i = latent row of e_i
           ⊢ g(ē) ⇒ T[p_i := ρ_i] ! ∪R_i ∪ Rg[p_i := ρ_i]
           Arguments are checked left to right so that `.field` and n-ary-lambda-on-tuple see a solved
           element type [C-2d: order is not stated; `sort_by(.0, pairs)`-style signatures would not check].
Lambda     Γ, x̄:Ā ⊢ body ⇐ B ! R                      ⊢ (x̄ => body) ⇐ (Ā) -> B ! R'   needs R ⊆ R'
           creating it has row {}; R is latent. Captures are copies [S]; assigning a captured var T2008 [S].
           [C-2e] `return` inside a lambda body: returns from the lambda (chosen) – unstated.
           [C-2f] with no expected type and a parameter used non-trivially: T3xxx (no ascription syntax yet).
Subeffect  (Ā) -> B ! R  fits  (Ā) -> B ! R'  when R ⊆ R'.
           [C-2g] Needed for a list of handlers with different rows, for if/match arms that return lambdas
           (join = union), for `! {}` bounds ("fit" in §4.1). §3 says "no subtyping". Chosen: row inclusion
           is the single subtyping rule; covariant under immutable containers (sound: no aliasing),
           contravariant in parameter position.
Record/variant construction, field access, `with`: nominal lookup; field access needs a solved type.
Ctor       [S] unique name, else expected type, else `Type.Variant`.
           [C-2h] "unique" over what? If over the graph, adding a type elsewhere breaks or re-resolves
           existing input; canonical text must be immune. Chosen: canonical text writes a constructor short
           only when its type is in the same namespace or prelude, otherwise `ns.Type.Variant` – which the
           PATTERN grammar cannot express (`a.Color.Red =>` fails to parse; probe p09).
Match      exhaustive [S]; type = join of arms ignoring Never arms.
Never      [C-2i] an expression of type Never checks against any type; it never instantiates a variable
           (`[fail e]` alone is T3011). `fn spin(n: Nat) = spin(n)`: return type variable unconstrained →
           chosen: Never.
Fail       ⊢ e ⇒ T ! R                                 ⊢ fail e ⇒ Never ! R ∪ {fail T}
Catch      ⊢ e ⇒ T ! R,  F = {U | fail U ∈ R}
           each arm pattern is typed against exactly one U ∈ F chosen by its head constructor;
           `_` covers every U ∈ F; a bare variable pattern needs |F| = 1 (else T3xxx ambiguous);
           H = {U ∈ F | arms on U exhaustive, guards ignored};  arms: ⊢ a_j ⇐ T ! R_j
           ⊢ e catch {..} ⇒ T ! (R \ {fail U | U ∈ H}) ∪ ∪R_j
           [C-2j] all of this; the spec speaks of "the value of T" as if a row had one failure type.
           [C-2k] F = ∅: error (chosen), by symmetry with T4004 being only a warning for `try`.
           [C-2l] `p` ∈ R (opaque parameter): catch CANNOT discharge failures hidden in `p`.
             fn safe(f: () -> a, d: a) = f() catch { _ => d }      row stays {f}
             safe(() => parse_nat(s), 0)  : Nat ! {fail ParseError}  — imprecise, forces a dead catch.
           Writing `f: () -> a ! {fail ToolError}` closes the row: then `retry(3, () => github.issues(..))`
           is rejected (github.read ⊄ {fail ToolError}). No type for retry / with_default / attempt over
           effectful callbacks exists in v0.1. Fix: `f: () -> a ! {fail E, ..}`: listed labels + rest;
           the label `f` denotes only the rest. Call: ρ_f := row(arg) \ listed.
Try        no typing content [S]. Placement is a function place(call) that must be total and injective:
           see §4.

## 3. Definitions, generics, groups

Fn         parameters annotated [S]; rigid ā = lowercase names in the parameter types.
           return type and row synthesised; constraints C̄ collected from uses of ==, <, +, map keys, for-in.
           [C-3a] If a return type is written, is the body CHECKED against it (it then steers literals, `[]`,
           constructors, polymorphic recursion) or synthesised and compared? Canonical examples need the
           former (kernel.histogram). Then ADR-0003 §4 ("a return type the previous version already had is
           not a claim; derived parts follow the body") is ill-defined: re-derivation without the
           annotation gives [Int], and the law in the same file stops type-checking. And the rule needs
           the previous version, which a fresh clone / the merge driver does not have.
Constraints [C-3b] instance table missing: is Float Hash? Are records/sums/tuples Eq/Ord/Hash structurally?
           function types: none. `distinct Int` is not Num (so Money as `distinct Int` cannot be summed).
           "iterable" has an element type: needs `c: Iter[a]` with c → a; `where` does not parse on input.
           `fn double(x: a) = x * 2`: literal must take the rigid `a: Num` – §3's literal rule says Int.
Group      SCC of the call graph. Parameter types are known, so only return types Tf, rows Rf, constraints
           are unknown. Tf: one unification variable per member, monomorphic recursion [S]: a recursive call
           must instantiate ā identically → `depth(n: Nested[[a]])` and `grow((x, x), n-1)` are rejected
           [C-3c: with which code? and is it lifted when the return type is written? chosen: never lifted;
           non-regular types rejected at the type definition, because the native back end monomorphises].
           Rf: least fixpoint of   Rf = body_row(Rg..)   over the finite lattice of labels occurring in the
           group ∪ parameter labels; `\ fail U` is monotone; substitution p := ρ is monotone. Terminates
           because monomorphic recursion keeps the set of `fail U` labels finite. [C-3d: unstated.]
           Example (probe p04): even/odd with `fail Odd` and a catch in odd:
             R_even = R_odd ; R_odd = {fail Odd} ∪ (R_even \ {fail Odd})  ⇒ both {fail Odd}.
Law        Bool, row ⊆ {fail T..} [S]. Type variables in law parameters (`law l(x: a)`): [C-3e] reject
           (no generator), or instantiate at a fixed type – unstated. Function parameters: T5005 [S].

## 4. `try` placement (what the grammar allows vs what §4.2 says)

§4.2: "at the start of the nearest enclosing statement, arm or lambda body". TRAMA-01 §7: try may start "a
statement, an argument, an arm, a lambda body or a parenthesised group". Checker (probes p10, probes2/3):

    try for c in f(x) {..}        rejected          for c in try f(x) {..}      accepted
    try while f(x) > 3 {..}       rejected          while try f(x) > 3 {..}     accepted
    try return f(x)               rejected          return try f(x)             accepted
    try var y = f(x)              rejected          var y = try f(x)            (spec example form)
    try out[f(x)] = 1             rejected          out[try f(x)] = 1           accepted
    map(try .name |> parse)       rejected  → a dot-lambda whose body can fail has no mark position
    P if x > try g(1) => ..       rejected  → a guard that can fail has no mark position (parenthesise?)
    try if f(x) > 3 {..}          accepted and    if try f(x) > 3 {..}   accepted → two candidates
    x = try match f(t) {..}       the mark sits on the whole match though only the scrutinee fails
    f(x) where f is a parameter   "can fail"? unknown: [C-4a] no mark inside the higher-order function;
                                  the mark appears at the caller when the substituted row has a fail.

[C-4b] Proposed total rule. Try-slots: the right side of a binding/assignment, each index expression of an
assignment target, the operand of `return`, the iterable of `for`, the condition of `while`/`if`, the
scrutinee of `match`, a guard, an arm body, a lambda body (a dot-lambda that needs a mark is printed as an
explicit lambda), an expression statement. The mark goes at the start of the innermost slot that contains a
call whose row (after substitution) contains a `fail U` not discharged inside that slot.

## 5. Hashes

self(d)  = H(kind, qualified name, elaborated body with each reference as (qualified name, sig(ref)))
sig(d)   [C-5a] undefined in the spec. Chosen: fn: H(name, parameter types, return type, row, constraints);
         type: H(whole definition); tool: H(signature, pin); law: none.
         Row labels are parameter NAMES, so renaming a parameter `f` changes sig and every caller's self hash.
deep(G)  for an SCC G sorted by qualified name [C-5b]: H(for each member: name, body with intra-group
         references as names; deep hashes of external references); deep(d) = H(deep(G), name of d).
         (Unison must sort members by their hash with the cycle removed because it has no names; TRAMA can
         sort by name precisely because names are in the hash.)
[C-5c] Hash input encoding is unspecified: token stream? AST? Are local variable names in it (alpha-renaming
a local re-runs laws)? Are `try` marks in it (they are derived)? Two implementations cannot agree.
[C-5d] Rename: TRAMA-02 §1 "a rename changes hashes and re-runs the laws"; ADR-0001 consequences
"A rename ... rewrites the text of every definition that mentions the name. Hashes do not change."
Under §1: rename f ⇒ self hash of every caller changes ⇒ every `base` held for a caller is stale (T8001),
deep hash of every transitive user changes ⇒ all their laws re-run, with new seeds if the seed covers the
law's canonical text.

## 6. Name resolution after a merge (probe)

Branch A adds `type a.Color = Red | Green`; branch B adds `type b.Light = Red | Amber`; file c.trama (on main)
has `fn c.g() = Red`-style input that was unique on each branch alone. Canonical text of c must not contain a
bare cross-namespace `Red`; expressions can be written `a.Color.Red`, patterns cannot. Same-namespace short
names are safe: other branches' new definitions in other namespaces never capture them, and the prelude rule
forbids capture by a namespace – but a later prelude addition captures or collides (versioning of the
prelude is unstated).

## 7. Laws: what "the same inputs on two implementations" needs and does not have

Nothing below exists in the snapshot (grep: no generator, schedule or shrink order anywhere):
PRNG and how the SHA-256 seed feeds it; what "the law's own text" is (as sent? canonical, which contains
derived `try` marks and qualified names, so an edit to the function under test CAN change it); the choice
alphabet (bits? bounded integers? typed choices); decoder per type (Int/Nat bias, finite Float construction,
Str alphabet, list length as continue-flags or prefix, Map key collisions, recursion depth for Tree[a],
variant order); number of cases; size schedule; the threshold and order of "exhaustive"; the T5003
threshold; shrink passes, their order and budget ("the smallest one" is not what shortlex passes deliver:
only a local minimum).

## 8. Steps

Unstated: constructor application, field access, index, `with`, tuple/list/map construction with computed
elements, string interpolation, lambda creation (captures copy), `|>` (a call?), short-circuited operands,
the failing test of `while`, pattern depth, assignment into a map (hashing). `==` on two lists of 10^6
elements is "one operator". `s = "{s}{s}"` in a loop of 60 iterations is 60 steps and 2^60 bytes. A prelude
entry "as a function of sizes" cannot be exact for a comparison sort with a callback: the number of callback
calls depends on the algorithm and the data, and each call is itself counted – and, with `{f}` rows, each
call may be an external tool call (`any(xs, x => slack.post(..))`: does it stop at the first true?).
