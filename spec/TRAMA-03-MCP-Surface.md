# TRAMA-03 — MCP surface v0.1

Revised: 2026-12-14 · Status: **v0.1 proposed**, pending acceptance by the creator. Based on annexes [A](../docs/research/annexes/A-Languages-for-agents.md), [B](../docs/research/annexes/B-Code-Mode-MCP-and-sandboxed-execution.md) and [D](../docs/research/annexes/D-NERD-and-token-measurements.md).

This is the interface through which an agent reads, writes and runs a TRAMA program. The command line offers the same operations over the same core, and a file changed outside both is brought back by `trama check --fix` (TRAMA-02 §1).

## 1. Principles

1. **Four tools, always the same.** `trama_find`, `trama_view`, `trama_put`, `trama_run`; a fifth, `trama_bench`, joins them at stage 4 (§3.5). Written before [ADR-0020](adr/0020-a-code-first-tool-surface.md), which asks for one tool; what remains of the four is open. Stage 1 serves one tool that checks and runs a text, and its description carries the syntax reference and the prelude: a first attempt needs them, and fetching them is a turn, which sends the whole conversation again and costs more than keeping about 2,500 tokens loaded. The surface does not grow with the program or with the catalogue of external tools: what grows is discovered through `trama_find`.
2. **Stateless.** On MCP `2026-07-28` there are no sessions. Every call is a function of the graph and its arguments. What survives between calls is the graph and explicit handles with a stated lifetime (§4.3).
3. **The result is compact text.** The tools declare no `outputSchema` and return no `structuredContent`: the reader is a model, and every token of an answer is paid again on every turn. On three answers of `trama_put` the text takes 30% to 41% fewer tokens than the same content as compact JSON, and 54% to 62% fewer than indented JSON (annex D §6). The JSON shape of each result exists, lives in `results.schema.json`, and is what the command line emits with `--json` for programs and continuous integration ([ADR-0007](adr/0007-fixed-stateless-mcp-surface.md)).
4. **Every answer is enough for the next step.** The answer to `trama_put` carries the saved signatures, the diagnostics with their fixes and the result of the laws, so no lookup is needed between two edits. Each lookup is one more round trip. The one measurement found, Zero's, has lookup tools slowing edits in 11 of 12 model and effort pairs, but it is one day of exploratory runs on edits to machine code with an unpublished harness (annex A §1.5); the rule here is an inference to be tested by counting lookups per edit (docs/eval).
5. **A diagnostic is data, not an error.** A program that does not type-check returns a normal result with its diagnostics. `isError: true` is kept for misuse of a tool: invalid arguments or an expired handle.
6. **The model does not grant itself effects.** What a script may touch is decided by the host's policy and, when needed, by the person; never by an argument the model fills in (§5).
7. **Deterministic order and bounded output.** Every list comes out in the same order every time and paginated; every output has a cap.
8. **One core.** The command line and the MCP server are adapters over the same core: nothing is implemented twice.

## 2. What the model loads

| Piece | When it loads | Measured size |
|---|---|---|
| Definitions of the four tools | At start, or on demand if the client defers tools | 1,258 tokens |
| Server instructions | At start | 894 tokens, 3,523 characters |
| Syntax reference (`trama_view` with ref `reference`, the `trama-syntax` skill) | On demand | 3,123 tokens on 2026-12-22 (`node tools/count_tokens.mjs`), with the provisional prelude |

Measured on 2026-12-15 with `tools/count_tokens.mjs`, which uses the `o200k_base` encoding. It is an **estimate**: Claude's tokenizer gives other numbers, and the measurement has to be repeated with each provider's counter before it is quoted. The fixed cost is the sum of the first two rows and does not depend on how many definitions or external tools exist.

Client limits the surface respects (annex B §3.6, Claude Code): instructions and descriptions loaded at start are cut at 4,096 characters; the full name `mcp__trama__<tool>` stays under 128; no `anyOf`, `oneOf` or `allOf` at the root of an input schema; a result warns at 10,000 tokens and is cut at 25,000; a call moves to the background after two minutes.

The reference is to be generated from the compiler's own tables, so that it always matches the version that serves it, and the same text is the one used in the evaluation ([docs/eval](../docs/eval/README.md)).

## 3. Tools

### 3.1 `trama_find`: search

| Argument | Type | Description |
|---|---|---|
| `query` | text, required | A name or prefix (`shop.`), a type shape (contains `->`) or words |
| `kind` | `any` `fn` `type` `law` `tool` | Filter. Default `any` |
| `limit`, `cursor` | integer, text | Pagination. Default 20 results |

It returns one signature line per result, best first, with the first line of its documentation:

```text
shop.top : ([Order], Nat) -> [(CustomerId, Money)]  pure  laws 4/4  @a3f9
  The `n` customers who paid the most, highest first.
group_by : ([a], (a) -> k) -> Map[k, [a]] where k: Hash  pure  @0c41
2 of 2
```

A search by type shape answers "I have this, I need that" without knowing any name: `([Order]) -> Map[CustomerId, [Order]]` finds what groups orders by customer, and because type variables unify, `group_by` appears too.

For an external tool, `trama_find` and `trama_view` show the curated signature, never the description published by the server it comes from (TRAMA-02 §5).

### 3.2 `trama_view`: read

| Argument | Type | Description |
|---|---|---|
| `ref` | text, required | Qualified or unique short names separated by spaces, or `@hash`; `reference` for the syntax reference with the prelude; a diagnostic code for its explanation |
| `detail` | `sig` `body` `full` `deps` `uses` `laws` | Which projection to return (TRAMA-02 §9). Default `sig` |

`sig` costs one line. `body` is asked for only to change the definition. The reference and the explanations of diagnostics are served here because not every client exposes resources to the model (§6).

### 3.3 `trama_put`: write

| Argument | Type | Description |
|---|---|---|
| `code` | text | One or more `fn`, `type` or `law` definitions |
| `fix` | text | A fix handle from an earlier diagnostic (§4.3) |
| `draft` | text | The draft handle of a `not saved` answer. With `code`, the definitions sent replace those of the draft and the whole is checked again |
| `ops` | list | `{op: "rename", name, to}` or `{op: "delete", name}` |
| `base` | map of name to hash | The hash each definition had when it was read |
| `check_only` | boolean | Checks and reports without saving |
| `strict` | boolean | Also refuses to save when a law fails |

One of `code`, `fix` or `ops` is given, and `draft` may go with `code`. The unit of change is the whole definition; there are no edits to parts of one.

A call is a **transaction**:

1. The text is parsed and its names are resolved against the graph.
2. What was sent is type-checked **together with everything that depends on it**. If anything fails to check, nothing is saved.
3. If `base` carries a hash that is no longer current, nothing is saved (T8001): someone changed that definition after it was read.
4. The definitions are saved in canonical form and the text in Git is rewritten.
5. The laws whose dependencies changed are run; the rest come from the cache.

A change of signature that breaks its users does not go in alone: the answer lists each broken definition with its diagnostic and the source line it points at, and the agent sends the corrected callers with the draft handle, so that nothing already sent is sent again.

Saved:

```text
saved shop.top : ([Order], Nat) -> [(CustomerId, Money)]  pure  @b770  (was @a3f9)
laws 2 ran, 2 cached
all laws pass
```

Not saved because of a type error, with a fix that can be applied:

```text
error T3001 shop.top 5:23 expected a number, found Order
  `sum(os)` needs [a] where a: Num; `os` is [Order]
  numeric fields of Order: id, total
  fix fx3a9c (maybe_incorrect): sum_by(os, .total)
not saved
```

Saved, with a broken law and its smallest counterexample:

```text
saved shop.top : ([Order], Nat) -> [(CustomerId, Money)]  pure  @c05e  (was @b770)
laws 4 ran, 0 cached
law shop.top_is_bounded failed
  orders = [Order(id: 0, customer: CustomerId(""), total: 0, status: Paid)], n = 0
  got false
```

Not saved because it breaks dependents:

```text
error T8002 shop.top changing its signature breaks 2 definitions
  reports.monthly 3:14 T3001 expected Nat, found Int
    | best = shop.top(orders, limit)
  billing.remind 8:9 T3001 expected Nat, found Int
    | for (c, total) in shop.top(due, count) {
  send them with draft d7f2, or keep the signature
not saved  draft d7f2
```

Sent again with the content it already had:

```text
unchanged shop.top  @c05e
laws 0 ran, 4 cached
law shop.top_is_bounded failed (same counterexample)
```

Two behaviours of the answer are there because of how models spend tokens in an unfamiliar language (annex A §3.3):

- **A terminal line.** `all laws pass` with no diagnostics means the change is finished. Without an explicit end, models keep revising solutions that already pass.
- **Detection of identical resubmission.** Sending the same content again is answered with `unchanged`, not with the full report, because re-emitting identical code is a documented loop.

With a hole (TRAMA-01 §10) nothing is saved, and the answer gives the type expected there and up to six definitions that fit, ranked, from the same index that answers `trama_find` by type.

### 3.4 `trama_run`: run a script

| Argument | Type | Description |
|---|---|---|
| `code` | text, required | Statements that end in the value to return |
| `dry` | boolean | Only type-checks and reports type and effects |
| `max_steps` | integer | Step budget; the host sets the ceiling |
| `max_output_chars` | integer | Cap on the returned value. Default 4,000 |

The order is always the same: **type-check, compare the effect row with the policy, and only then run.** The first line of the answer is the type of the script with its effects.

```text
Nat ! {github.read, slack.write, clock, fail ToolError}
ok 37
used 1840 steps, 912 ms, github.issues x1, slack.post x20
```

| Status | Meaning |
|---|---|
| `complete` | It finished; the value follows |
| `checked` | `dry`: it type-checked and did not run |
| `invalid` | It does not type-check; the diagnostics follow |
| `denied` | The policy or the person refused an effect; nothing ran |
| `needs_approval` | Some effects need approval and the client cannot ask (§5) |
| `failed` | It ended with an unhandled failure; the failure value follows, as its type and size only when it derives from a tool (TRAMA-02 §5) |
| `panicked` | A panic (T7002), with the place and the values in view |
| `budget_exceeded` | The budget of steps, time or output ran out (T7001) |

**How the value is written.** A list of records comes back as a table: the type and the field names once, then one row per element. Any other value is written as a TRAMA literal. On a sample of eight records the table takes 224 tokens, against 328 with one constructor per row, 272 as compact JSON and 448 as indented JSON (annex D §6). When the cap cuts a table, the answer says how many rows are missing.

```text
[Issue] 8 rows (number, title, state, author, updated, comments)
101, "Crash on empty config file", Open, "ana", "2026-11-02", 4
104, "Port is ignored when set by environment", Open, "luz", "2026-11-05", 1
6 more rows
```

**Every status says what happened outside.** `failed`, `panicked` and `budget_exceeded` carry the same `used` line as `complete`, with each tool call that completed and the position of the one that did not, so the model knows which writes exist before it sends a corrected script.

Intermediate data stays in the executor. The model receives only the final value, cut at the cap, and a summary of what was called. Results of external tools are untrusted data: they are never interpreted as instructions and never copied into the answer unless the script returns them.

### 3.5 `trama_bench`: measure and tune (stage 4)

Not part of the surface of stages 1 and 2: its definition is kept in `spec/mcp/stage3-tools.json`, and it is served when a back end that optimises exists.

| Argument | Type | Description |
|---|---|---|
| `target` | text, required | The function to measure |
| `input` | text, required | An expression that builds the arguments, as a tuple |
| `plans` | list of text | Candidate plans to compare |
| `tune` | boolean | The tool searches plan variants by measuring, within a budget |

Every variant is first compared with the unplanned version and then measured. The answer follows what the evidence says helps a model optimise (annex C §6):

- **A summary of where the cost goes, without being asked.** In the one ablation found, a condensed profile beat a bare timing, and telling the agent to go and profile did not help.
- **Deterministic counters first.** Steps, allocations and copies on the reference executor do not change between runs or machines and can be cached by hash. Wall-clock time from a native build is secondary.
- **Reasons, in the back end's words.** Which directives were applied and why the others were not. `simd` counts as applied only when the back end confirms it.
- **How preservation is known**: `by construction` or `tested` (TRAMA-02 §7.1).

The numbers in this example are invented; the shape is what matters:

```text
shop.top  input: 1,000,000 orders  backend: native
base   steps 412.0M  copies 3   41.0 ms
plan   steps  61.3M  copies 0    6.2 ms   same result (by construction)
simd   applied to filter; not applied to sum_by: groups are short (median 3 elements)
hot    group_by 58% (hash probes)
hint   `CustomerId` is a Str: intern it to U32                    fix fx81d0
hint   `sort_desc |> take(n)` sorts everything: use `top_k(n)`     fix fx81d1
```

A hint that changes the code, like the last one, is a substitution of an algorithm: it is applied as an ordinary change and checked by comparing behaviour, since laws alone may not tell two algorithms apart, and never through a plan.

A long measurement is returned as a task (annex B §3.4), not as a blocked call.

## 4. Diagnostics

### 4.1 Shape

```text
<level> <code> <definition> <line>:<column> <message>
  <note>
  fix <handle> (<applicability>): <title>
```

- **Level**: `error`, `warning` or `hole`.
- **Code**: stable, `T` and four digits, never reused. The first digit is the stage.
- **Position** in the text sent in that call, which is the text the agent has just written.
- **Message** in lowercase with no final period, identifiers in backticks. It always names what was found and what was expected.
- **Notes**: what is valid at that place, bounded to ten items. In the one study that separated it, the expected type and the names valid at a hole were what a model's completion depended on most (annex F §5.2).
- **Fixes** with applicability `safe`, `maybe_incorrect` or `has_placeholders`.

Diagnostics come out ordered by definition and position, and are cut at 20 with a count of the rest.

### 4.2 Initial codes

| Code | What it is |
|---|---|
| T1001 | Unexpected token |
| T1002 | Nesting deeper than the limit of 256 levels. An expression, type or pattern inside another is one level, and so is each link of a chain: a field, a call, an index, an operator, a pipeline stage, a `catch`, a `with`, an `else if`. It bounds the depth of the tree, so that no text overflows the stack of the parser or of a pass over the tree; the message says to lift the inner part into a binding or a function, or, when the limit is reached by the links of a chain, that it is a chain and to bind part of it with `let` |
| T1011 | Chained comparisons |
| T1012 | Arithmetic after a pipeline stage without parentheses |
| T1013 | `--`: two adjacent `-`, which the grammar would read as a double negation or a subtraction joined to the next line; the message names the decrement and SQL's comment, and the fixes `x -= 1` and `-(-x)` |
| T1014 | A number with a leading `0` followed by a digit or `_`: the message gives its decimal value and, where it differs, the octal one; the fix is the decimal |
| T1015 | An escape in a string that is not on the list of TRAMA-01 §2, or a `\u{…}` that names no Unicode scalar value; the fix for `\x41` is `\u{41}` |
| T1016 | A `fn` without a return type; the fix writes the type of the body when the checker can find it |
| T1017 | A number that does not end where it should: a letter, a digit or `_` directly after it (`5minx`, `0x10`, `1.5s`), a `_` not between two digits (`1_`), an exponent without a fraction or without digits (`1.e5`, `1.5e`), or more than a plain integer after a `.` (`x.5s`). The message lists the units of a duration (TRAMA-01 §2) |
| T1018 | A hash followed by a letter, a digit or `_` (`@abcx`) |
| T1019 | A character a reviewer cannot see, or one that reorders text, raw where TRAMA-01 §2 refuses it: in a string, any character of Cc, Cf, Zl or Zp, with its escape as the fix; in a comment, a control character other than the tab, U+2028, U+2029 or one that reorders text, with the fix that removes it. The message names the character by its code |
| T1020 | A leading `.` outside an argument |
| T1021 | A call, an index, a field or `with` right after a pipeline stage, which a reader takes as part of the stage; the fix puts the pipeline in parentheses: `(a \|> f(b)).len()` |
| T1022 | `(a,)`: a tuple of one, which TRAMA does not have and Python and Rust read; the fix is `a` |
| T1023 | An interpolation in a string in a pattern, which cannot compute; the fix compares in a guard: `s if s == "{x}" =>` |
| T2001 | Ambiguous name; lists the qualified candidates |
| T2002 | Unknown name; lists the closest names visible there, at most five, with their signatures, a signature of the prelude deduced from its name only marked as such; the fix writes the closest |
| T2004 | An immutable name is bound again: `let` on a visible name, or `=` on a name bound with `let` or on a parameter; the fix makes the first binding a `var` and the second an assignment |
| T2006 | A binding that is never read. Level `warning` |
| T2007 | The value of a pure expression statement is dropped; the fix binds it |
| T2008 | A lambda assigns to a variable of the function around it |
| T2009 | A local binding named like a tool namespace that the same function calls |
| T2010 | The pin of an external tool no longer matches its interface |
| T2011 | `=` on a name that was never declared; the fix adds `let` |
| T2012 | Two definitions with one qualified name |
| T2013 | A definition named like a name of the prelude, a type of the language or a word the tools answer to (`reference`), or a function inside the namespace of a catalogued tool |
| T2014 | A variant named like a visible type, `type T = Int \| Str`, which reads as a union: TRAMA has none, and the message shows the sum `\| AnInt(Int) \| AStr(Str)`, which the fix writes |
| T3001 | Incompatible types |
| T3005 | Non-exhaustive `match`; lists the missing cases |
| T3009 | A leading-dot lambda where a value was expected |
| T3010 | The body does not fit the written return type |
| T3011 | An empty list or map whose element type nothing determines |
| T3012 | A `let` pattern that can fail to match; the fix rewrites it as a `match` |
| T3020 | Typed hole: expected type and candidates. Level `hole` |
| T4001 | An effect outside the written row |
| T4002 | An effect denied by the policy |
| T4004 | No longer produced: `try` on input is dropped by the formatter (TRAMA-01 §10). Kept so that the code is never reused |
| T5001 | A law with effects |
| T5002 | A law that fails, with the smallest counterexample |
| T5003 | A vacuous law: `implies` discards nearly every input |
| T5005 | A law parameter of a type that is not generated in v0.1 |
| T6000 | A `plan` definition before stage 4 |
| T6001 | The plan names a target that does not exist |
| T6002 | A directive that cannot be applied to that target |
| T6003 | The directive would change the result without `approx` |
| T6004 | The plan changes the result; carries the counterexample |
| T7001 | Budget exhausted |
| T7002 | Panic |
| T8001 | Stale `base` |
| T8002 | The change breaks dependent definitions; lists them |

Every code has its long explanation, served by `trama_view` with the code as `ref`, and at least one case in the corpus that triggers it.

**Forms from other languages get their own codes.** A construct that is valid elsewhere and not here (a ternary, `and`, `${name}`) is reported under a T1xxx code of its own that names the TRAMA form and carries a fix. The first list comes from the probes in `docs/research/data/census` and the rest from the census ([ADR-0015](adr/0015-a-reader-fitted-to-its-authors.md)).

### 4.3 Fix handles

A fix is applied with `trama_put {"fix": "fx3a9c"}`, without resending code. The handle is opaque, minted by the server, and names the text that was sent plus the proposed edit. It expires after 15 minutes or when the definition it points at changes; an expired handle is a usage error (`isError: true`) whose message says to resend the definition. Applying a handle is a transaction like any other.

## 5. Approval of effects

The host's policy gives each effect scope one of three values: **allowed**, **ask** or **denied**. It is configured out of band, on the server side.

Because the effect row is known before running, the question is asked once and **before the first instruction**. A script does not have to be paused and resumed to ask for permission, which is what makes the existing Code Modes abort and replay (annex B §1.4 and §7.4).

When an effect is set to "ask" and the client declared `elicitation`, `trama_run` answers with an interim result of MCP `2026-07-28`:

```json
{
  "resultType": "input_required",
  "inputRequests": {
    "approve_effects": {
      "method": "elicitation/create",
      "params": {
        "mode": "form",
        "message": "This script needs slack.write (it calls slack.post, pinned at @e09a). github.read and clock are already allowed.",
        "requestedSchema": {
          "type": "object",
          "properties": {
            "allow_slack_write": { "type": "boolean", "title": "Allow slack.write for this run", "default": false }
          },
          "required": ["allow_slack_write"]
        }
      }
    }
  },
  "requestState": "<sealed by the server>"
}
```

The client shows the form to the person and repeats the same call with `inputResponses` and the same `requestState`. With `accept` the script runs; with `decline` or `cancel` the result is `denied` and nothing ran.

- **`requestState` is sealed** with authenticated encryption and carries the principal, an expiry of minutes, the digest of every argument of the call, the deep hash of every definition the script reaches, the text of the request as the server produced it, the approved effect row, the pins of the tools the script calls, the versions of the policy and of the catalogue, and a nonce that the host consumes. If anything does not match it is rejected: the approval is valid once, for that exact call, that exact code and that exact manifest.
- **An answer through the client is not proof of a person.** The protocol leaves the interaction to the client, and what a client says about itself cannot be verified. A form is accepted only for scopes the policy lists as low risk; everything else is approved on a page of the host ([TRAMA-04](TRAMA-04-Threat-model.md) §5).
- **The dialog has a fixed grammar.** Its text is built by the checker from the manifest. Nothing the model wrote appears in it except literals that reach a tool, which are shown as literals, escaped and cut at a fixed length ([TRAMA-04](TRAMA-04-Threat-model.md) I4).
- **If the client did not declare `elicitation`**, or nobody is there to answer, the server does not ask: it answers `needs_approval` with the list of effects. Only the policy configured on the server side can allow them.
- **There is no `grant` argument.** If the model could pass the list of allowed effects, it would be approving itself.

Approving one particular call with its actual arguments, or a script that outlives a request, needs a pause in the middle of the run. That is outside v0.1; the two ways of doing it are in [ADR-0008](adr/0008-implementation-and-back-end.md).

## 6. Resources

| URI | Content |
|---|---|
| `trama://reference` | The syntax reference by examples, with the signatures of the prelude: the same text as the `trama-syntax` skill and as `trama_view` with ref `reference` |
| `trama://diagnostics/{code}` | Cause, fix and example of a code: the same text as `trama_view` with the code as ref |

Resources are a second way in, for clients that expose them. Nothing a model needs is reachable only as a resource.

## 7. Open

1. **Text only.** What each client passes to the model has to be checked. If one needs structured output, the alternative is a `format` argument per tool (ADR-0007).
2. **Discovery from inside a script.** Exposing `find` as a function inside `trama_run`, to search and call in one round trip, as Cloudflare's durable runtime does (annex B §7.12).
3. **A label for each external tool.** Besides type and effects, keeping the cost observed in real use (calls, latency, tokens returned) and showing it in `trama_find`, to choose between alternatives.
4. **Where approvals are remembered.** Single use comes from a nonce that the host consumes (§5), which needs the same store that run identifiers need (ADR-0013). A host with no store can allow or deny and cannot ask.
5. **Fix safety.** The three applicability levels come from rustc. Zero used a ladder by impact (format only, behaviour preserving, local edit, API changing, needs human review; annex A §1.3), which may suit unattended agents better.
6. **The table of records.** TOON (annex D §6) writes the same table with a header `name[N]{fields}:` and leaves strings unquoted unless a quote is needed; on the measured sample it takes 202 tokens against 224 for the form of §3.4. Adopting its header and quoting rule would reuse a published format that models may already have seen; the cells would still be TRAMA literals, since TOON encodes the JSON data model and has no variants.
