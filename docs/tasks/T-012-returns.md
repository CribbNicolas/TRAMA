# T-012: the return types written by hand

Every `fn` that had no return type before [T-012](T-012-the-decided-syntax.md), with the type it was given and why. Nothing checks types yet, so this table is what a reviewer checks. Each type was read from the body and from the signatures of the prelude it calls. A type taken from a twin file that already had it says so.

**39 in the samples** that `tools/check_examples.py` reads, as T-012 counted. One more is in the server instructions, which `tools/check_repo.py` parses. The 50 probes brought to the syntax are listed in the pull request; their types do not matter, since a probe tests a form and not a type.

| Where | Function | Return type | Why |
|---|---|---|---|
| `spec/TRAMA-01-Grammar.md` §1 | `shop.top` | `[(CustomerId, Money)]` | The canonical block below it, and `spec/examples/shop.trama` |
| `README.md` | `shop.top` | `[(CustomerId, Money)]` | The same function; the answer shown below it says this type |
| skill, "Functions" | `area` | `Float` | Arithmetic on `Float` fields; the skill's own `saved area : (Shape) -> Float` |
| skill, "Functions" | `mean` | `Float` | `total / to_float(len(xs))`; the skill's own `saved mean : ([Float]) -> Float` |
| skill, "Pipelines" | `top` | `[(CustomerId, Money)]` | As `shop.top` |
| skill, "Failures" | `port` | `Nat` | `parse_nat` gives `Nat`, and the fallback 8080 takes it |
| skill, "Failures" | `port_of` | `Nat` | It returns `port(config)` |
| skill, "Holes" | `dedupe` | `[User]` | The name says it removes duplicates. With the type written, the hole's expected type becomes `([User]) -> [User]` and its answer was changed to match |
| the skill's copy in `.claude/skills` | the six above | the same | A copy |
| kit, `meaning/items.md` M1, M2 | `m1`, `m2` | `Int` | Arithmetic on negative literals |
| kit M3 | `m3`, `m3_main` | `Int` | `x + 1` on `Int` |
| kit M4 | `m4` | `Nat` | **Kept as the item needs it**: the item depends on the literal 3 taking `Nat` from `len`, and `Int` would change what it asks |
| kit M5 | `m5` | `[Str]` | It returns the keys, which are `Str` |
| kit M6, M7 | `m6`, `m7` | `Int` | `b[0]` of a list of `Int`; `f(1)` with `f = x => x + n` on `Int` |
| kit M8 | `m8` | `Option[Nat]` | The prelude block of TRAMA-02 §3 writes `find(s, sub) -> Option[Nat]`, and `spec/cases` agrees (`find("añb", "b") == Some(2)`) |
| kit M9 | `m9a`, `m9b` | `Int` | A sum of `Int` literals; the loop adds `Int` |
| kit M10 | `small` | `Int` | It returns `x`, an `Int` |
| kit M10 | `m10` | `[Int]` | A list of `Int` through two `map`s; the `catch` gives `[]`. When T-004 makes integer `/` an error, the body changes (to `div`) and the type does not; T-004 has a line for it |
| kit M11 | `m11` | `[Int]` | `range(1, 3)` |
| kit M12 | `m12`, `m12_main` | `Int` | `h` is `total`, an `Int`; the item is about `//`, unchanged |
| `docs/research/data/tokens/samples/calc/trama.trama` | `calc` | `Float` | From its canonical twin, without the row |
| `…/factorial/trama.trama` | `factorial` | `Nat` | From its canonical twin |
| `…/fizzbuzz/trama.trama` | `fizzbuzz` | `()` | From its canonical twin: it prints and returns nothing |
| `…/math4/trama.trama` | `add`, `sub`, `mul`, `div` | `Float` | From the canonical twin |
| `…/parse-config/trama.trama` | `parse` | `Map[Str, Str]` | From the canonical twin, without the row |
| `…/top-customers/trama.trama` | `top` | `[(CustomerId, Money)]` | From the canonical twin |
| `spec/mcp/server-instructions.txt` | `top` | `[(Str, Int)]` | Its own `Order` has `customer: Str` and `total: Int`, so the pairs are `(Str, Int)`. Not a sample: `check_repo.py` parses it |

Counted: TRAMA-01 1, README 1, the skill 6 and its copy 6, the kit 16, the token samples 9: 39.

The author marked `m8`, `m10` and `dedupe` as the least sure. The creator confirmed all three: `m8` is the prelude's own signature; `m10` keeps its type when its body changes; `dedupe` is an example whose author sets the type, and `[User]` is the only reasonable one for that name.
