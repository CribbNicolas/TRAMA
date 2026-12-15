# Round 9: the order of evaluation against the donors' habits, run

**Question.** TRAMA-02 §4.4 fixes the order of evaluation: operands and arguments left to right, `&&` and `||` short-circuit, the indexes of a place before the right side and the bounds check last, the header of a `for` evaluated once, every stage of a pipeline consuming all of its input (`take` included), and a function given to a combinator applied once to each element, in index order. TRAMA-00 fixes that reading an absent key panics. The review that proposed most of these rules wrote one adversarial program per open case (`docs/review/_records/round-5/work/J3/adversarial/programs.md`, groups A to K) and lists among what it did not check: "Whether the proposed rules translate to Rust with only the reported copies: argued, not built" (`J3.md` §7). For every case of that file that has a run-time answer, what does the nearest spelling in Python, JavaScript, Rust, Go and Java give, and where it differs from TRAMA, does it differ loudly (refused, or an exception) or in silence?

**Not a new idea.** The rules are decided, or proposed by J3; this round runs them against the languages models write and the language TRAMA is translated to. It is data for the translator (what it must not emit), for a second target, and for `spec/cases`. Nothing in `spec/` is edited.

**Short answer.** In Rust, every case where the in-place spelling would give another answer is refused by the compiler (five of five), so a translator that follows the habit gets a build error, not a wrong result. The silent differences in Rust are in the library: an iterator chain's `take` stops the stages before it, and `sort_by_key` calls the key inside the comparison, never on a list of one element and 12 times for five. The repository's own Rust spike (round 4) has the second one. Among the other donors, five habits give another answer in silence: Go calls a function before it evaluates an index in the same expression; JavaScript and Go read an absent key as a value; a C-style `for` re-reads its bound; GCC evaluates arguments right to left; and the lazy spellings in Python, JavaScript and Java stop at `take`. Six rules give TRAMA's answer in every donor run, so they cost nothing.

## Method and limits

- **One program per language** (`data/round-9/donors/`): the nearest spelling of each J3 case with a run-time answer, A1 to A5, B1 to B3, G5, G6, I1 to I3, I5, J2 and K1. A TRAMA failure is an exception class of its own (`Result` with `?` in Rust); a panic is any other exception (a Rust panic, caught with `catch_unwind`); only the failure is caught, as in the TRAMA program. Where a language has two common spellings, both are run (rebinding and appending in place; an eager list and a lazy iterator). C runs only A3.
- **Added cases.** B3b counts the iterations of B3's loop, since B3's total is 3 under both readings. G6b counts the calls to the key when sorting `[5, 3, 1, 4, 2]`.
- **Loops that do not end** are cut at 100 iterations. **Results that change from run to run** (Go maps, Rust `HashMap`) are reported as "more than one result among N fresh maps".
- **Refused spellings.** Rust spellings that the compiler refuses are kept in `donors/refused/` and compiled separately; the first error is recorded (`out/rust-refused.tsv`). Go's refusal of I3 is recorded the same way (`out/go-refused.tsv`).
- **The spike.** `donors/spike_sort.rs` runs G6 and G6b against `docs/review/_records/round-4/work/J1/rust/trama_rt.rs`, included unchanged.
- **Versions:** Python 3.13.18, Node 22.23.5, rustc 1.97.0, Go 1.27.5, OpenJDK 21.0.13, GCC 13.3.0, on x86-64 Linux (`out/versions.txt`). Every result is MEASURED with those; no tokenizer is involved.
- **Limits.** "Nearest spelling" is my choice; a model may write another one. The table shows what a habit gives, not how often a model has it; the census is the place to measure that. Key-call counts depend on each library's sorting algorithm and on the input; only one input was run. One machine.
- `tools/r9_order.sh` rebuilds `data/round-9/out/`; two runs gave byte-identical output.

## Results

TRAMA's answer is from TRAMA-02 §4.4, TRAMA-00 (absent key) or J3's proposal (marked J3). A cell in bold differs from it.

| Case | TRAMA | Python | JavaScript | Rust | Go | Java |
|---|---|---|---|---|---|---|
| A1 `xs[0] + head(xs)` on `[]`, failure caught | panic | panic | **0** (`[][0]` is `undefined`) | panic | **0** (calls `head` first) | panic |
| A2 `len(xs) > 0 && xs[0] == 1` on `[]` | false | false | false | false | false | false |
| A3 `add(fa(), fb())`, two failures | `BadA` | `BadA` | `BadA` | `BadA` | `BadA` | `BadA` |
| A4 `out[len(out)] = boom()` | `Stop`, caught | `Stop` | `Stop` | `Stop`; `out[out.len()] = boom()?` refused (E0502) | `Stop` | `Stop` |
| A5 `(out[i], out[j]) = (out[j], 7)`, `i = j = 0` | `[7, 2]` | `[7, 2]` | `[7, 2]` | `[7, 2]` | `[7, 2]` | |
| B1 `for x in out { out = push(out, x) }` | `[1, 2, 1, 2]` | rebinding: same; **`append`: does not end** | spread: same; **`push`: does not end** | over a clone: same; over `&out`: refused (E0502) | same | **`ConcurrentModificationException`** |
| B2 a map that gains keys while iterated | 2 (J3) | **`RuntimeError`**; over a list copy: 2 | **does not end** | refused (E0502) | **varies between runs** | 2 with one entry; **`ConcurrentModificationException`** with two |
| B3 `for i in range(0, len(rest))`, body shortens `rest` | 3 | 3 | 3 | 3 | 3 | 3 |
| B3b iterations of that loop | 4 | 4 (`range`) | **2** (C-style `for`) | 4 (`0..rest.len()`) | `range`: 4; **C-style: 2** | **2** (C-style) |
| G5 `[5, 0] \|> map(inv) \|> take(1)`, failure caught | `[]` | list: `[]`; **`islice`: `[20]`** | `map`: `[]`; **iterator helpers: `[20]`** | collect first: failure; **`iter().map().take(1)`: `Ok([20])`** | `[]` | **stream `limit`: `[20]`** |
| G6 `sort_by([0], key)`, key fails on 0 | `[]` (failure) | `[]` | **`[0]`** | **`[0]`** (`sort_by_key`, also `sort_by_cached_key`) | **`[0]`** | **`[0]`** |
| G6b key calls, 5 elements | 5 | 5 | **16** | `sort_by_key`: **12**; `sort_by_cached_key`: 5 | **12** | **16** |
| I1 `counts[w] += 1`, absent key | panic | `KeyError` | **`NaN`** (object and `Map`) | refused (E0594) | **1** | `NullPointerException` |
| I2 update keeps the key's place | `["a", "b"]` | same | same (`Map`) | `HashMap`: **varies between runs** | **varies between runs** | `HashMap`: `[a, b]` here, by hash |
| I3 `len(["a": 1, "a": 2])` | T3014 (J3) | **1** | **1** | **1** | refused: `duplicate key "a" in map literal` | `Map.of`: `IllegalArgumentException` |
| I5 `len(range(5, 2))` | 0 (J3) | 0 | | 0 | | |
| J2 updates before a caught failure | 3 (J3) | 3 | 3 | 3 | 3 | 3 |
| K1 `out.push(len(out)); out.concat(out)` | `[5, 1, 5, 1]` (J3) | same | same | over a clone: same; `extend(&out)`: refused (E0502) | same | same |

C (A3 only): GCC 13.3 calls `fb` first at `-O0` and at `-O2`.

## Findings

**1. In Rust, the compiler catches the in-place hazards, and the library holds the silent ones.** The five in-place spellings that would give another answer are refused by rustc: four by the borrow checker, because they change a value while it is read (A4, B1, B2, K1), and I1 because a `HashMap` has no indexed assignment (E0594). So a translator that writes them by habit fails at build time, which is where an error in translated code belongs (ADR-0018: translated code is an output of the build). The fixes the compiler forces are the ones J3 argued: evaluate the index into a local first (A4), loop over a copy of the header (B1, B2), copy the argument before the update (K1); I1 needs a read with a default, which TRAMA-00 makes explicit (`get_or`). So for these cases "argued, not built" can read "built, for the spellings run here". Two of TRAMA's rules have no such guard in Rust:

- `xs.iter().map(f).take(n).collect::<Result<_, _>>()`, the idiomatic Rust for G5, never applies `f` past the `n`th element: `Ok([20])` where TRAMA fails with `Zero`.
- `sort_by_key(key)` calls the key inside each comparison. It never calls it on a list of one element (G6 returns `[0]`, not the failure) and calls it 12 times for five elements. `sort_by_cached_key` calls it five times on five elements, but also not at all on one.

TRAMA-02 already says the translator emits the combinators as loops (§3, the provisional prelude), which avoids both. These two cases are the concrete trap that sentence guards against, and neither appears as a case or a law anywhere in the repository (searched: `spec/`, `docs/eval`, `docs/research/data/census`, TRAMA-01 §12).

**2. The repository's Rust spike has the sorting one.** `trama_rt.rs` (round 4, J1) implements `sort_by` and `sort_desc` as `v.sort_by(|a, b| key(a).cmp(&key(b)))`. Run unchanged: a key that panics on 0 gives `[0]` for `sort_by([0], key)`, where §4.4 requires the panic, and the key is called 18 times for five elements (14 in `sort_desc`). The spike predates the rule, which came from J3's round-5 proposal, so this is not a mistake in the spike; it is the one place a translator built from it would break §4.4. The rest of the spike reads correctly against these cases (VERIFIED by reading it): `map`, `filter` and `take` work on whole lists, `try_map` stops at the lowest failing index, and its map keeps a key's first position on update (I2) and takes the later value of a repeated key (I3 when the keys are not literals). The spike's key cannot fail, so the failure case of G6 cannot be written against it.

**3. Go calls before it indexes.** In `xs[0] + head(xs)` on an empty list, Go calls `head` first, so the failure is caught and the result is 0, where Python, Rust and Java panic. The Go specification allows it (VERIFIED, Go 1.27.5 `doc/go_spec.html`, "Order of evaluation": calls are evaluated in lexical left-to-right order, but "the order of those events compared to the evaluation and indexing of x and the evaluation of y and z is not specified"). TRAMA-00 says a second target "is what will prove the claim"; if that target is Go, its translator must put every index into a temporary, in order, whenever an expression also holds a call. The same specification says an entry added to a map during `range` "may be produced during the iteration or may be skipped", which is B2's run-to-run variation.

**4. Two donors read an absent key as a value.** `counts[w] += 1` on an empty map is `NaN` in JavaScript (object and `Map`) and 1 in Go, with no error; Python and Java raise, and Rust refuses the spelling. TRAMA-00's decision (a panic, with `get_or` and `counts`) is the loud side. A model with a Go habit expects 1 and gets a panic report, so the diagnostic J3 proposes for this loop (T3013, offering `counts[w] = get_or(counts, w, 0) + 1`) is worth its place: two of the five donors would otherwise teach the wrong expectation in silence.

**5. A C-style loop means TRAMA's `while`, not `for ... in range`.** JavaScript, Java and Go's three-clause `for` re-read `len(rest)` on each iteration (2 iterations in B3b); Python's and Rust's ranges and Go's `range len(...)` evaluate it once (4), as TRAMA's `for` does. TRAMA's `while i < len(rest)` re-reads it, as C does. So a model that rewrites a C-style loop as `for i in range(0, len(rest))` changes the meaning when the body shortens `rest`, and B3 hides it (both readings total 3).

**6. Laziness and key calls are the habits that differ most.** Every lazy spelling of G5 (Python `islice`, JavaScript iterator helpers, Rust iterators, Java streams) stops at `take` and gives `[20]`; every eager one gives TRAMA's answer. In G6 only Python's `sorted(key=...)` calls the key on a single element; every comparator-based sort in the other four skips it. Key calls for five elements range from 5 (Python, `sort_by_cached_key`) to 16 (JavaScript, Java).

**7. Six rules cost nothing.** A2 (`&&`), A5, B3, I5, J2 (a `catch` restores nothing) and K1 give TRAMA's answer in every donor that runs them, and A3 in every donor but C. I3 has a precedent for J3's proposal: Go refuses a map literal that repeats a constant key at compile time, which is what T3014 proposes; Java's `Map.of` throws at run time, and Python, JavaScript and Rust keep the later value without a word.

## Proposals

| Proposal | Where | Status |
|---|---|---|
| Add G5 and G6 as cases (G5's `inv` written with `div(100, x)`), each with a failing function and a panicking one, so that a translator that emits an iterator chain or `sort_by_key` fails them: `[5, 0] \|> map(inv) \|> take(1)` fails with `Zero`; `sort_by([0], key)` fails; a key is called once per element | a new section of `spec/cases`, order of evaluation (or the translator's own tests) | candidate |
| When the round-4 spike becomes the translator, `sort_by` and `sort_desc` compute each key once, in index order, before sorting | folded into the first proposal (see the correction) | ~~candidate~~ |
| Record what a Go target must do for §4.4: a temporary for each index that shares an expression with a call; a copy of a map before `range` | with the choice of a second target | parked |
| Cite the measured donors for T3013 (JavaScript `NaN`, Go 1) and T3014 (Go's compile-time refusal) | goes with J3's proposals, when they enter `spec/cases` | record, not an item of its own |
| Add B3b's count as a case, since B3's total cannot tell the readings apart | the same section of `spec/cases` | candidate |

## Correction (after review)

The [first judgement of this round](validation/round-9.md) reproduced every output byte for byte and checked the Go quotes and the spike at their source. It adds one correction and folds three proposals:

- **G5 must be written with `div`.** J3's `inv` is `100 / x` on `Nat`, and `spec/cases` §1 proposes that `/` on integers be an error, with `div(a, b)` in its place. As a case, G5 is `div(100, x)`, or it would test integer `/` as well as the order. The first proposal now says so.
- **The spike's `sort_by` is not a proposal of its own.** The spike is a raw review record and stays as it is; the G6 case is what catches its `sort_by` the day a translator is built from it. It is the reason G6 is needed, folded into the first proposal.
- **The Go target is parked** until a second target is chosen (TRAMA-00 names one only as what "will prove the claim"), and **the donor citations for T3013 and T3014** travel with those proposals rather than standing alone.

"A key is called once per element" needs a counter, so the judgement suggests it may fit the translator's own tests better than a law.

## Reproducing

From the repository root: `research/claude/tools/r9_order.sh`. It needs `python3`, `node`, `rustc`, `go`, `javac` and `gcc` on the path, writes `data/round-9/out/`, and prints the line count of each output.
