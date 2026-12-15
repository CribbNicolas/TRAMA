# Round 3: declarations of Rust crates, generated and checked by rustc

**Generated from rustdoc JSON, TRAMA declarations ("cards") cover 196 of the 269 public functions of `regex` and `serde_json`, and rustc accepts every one of them through a small Rust shim per card.** The interesting part is where rustc's acceptance is not enough: seven cards compile and lose their meaning, every candidate type compiles for deserialization, and real APIs ask three questions that ADR-0019 and TRAMA-02 do not answer yet. This round tests idea 4 of [round 1](round-1.md) for [ADR-0021](../../spec/adr/0021-using-a-targets-ecosystem.md), whose questions 1 to 4 (form, what may cross, who writes the declarations, trust) it gives data for. It decides none of them.

## Method and limits

- **Input.** rustdoc's JSON output (format 57) for `regex` 1.13.2 and `serde_json` 1.0.157, built locally with rustc 1.97.0 (`RUSTC_BOOTSTRAP=1` enables the unstable JSON backend on stable). Every public free function and inherent method, reached through the crate's public paths, the shortest path kept: 161 in `regex`, 108 in `serde_json`.
- **Mapping** ([cards.py](tools/cards.py)). Primitives and std types map to TRAMA's (`usize` to `Nat`, `&str` and `String` to `Str`, `&[T]` and `Vec<T>` to `[T]`, `Option`, tuples, `Cow<str>` to `Str`). `&mut self` becomes `inout self`. A crate type keeps its public path, joined into one name (`regex::bytes::Regex` is `BytesRegex`). A crate type that implements `Iterator` becomes a list of its item. A `Result` becomes the result type with `fail E` in the effect row; the effect row claims `ext.CRATE` for every card, since rustdoc says nothing about effects.
- **Check.** Each card gets a Rust shim that takes and returns exactly the owned types the card claims and calls the real item, converting the result through one trait (`Conv`, in [conv.rs](data/round-3/shimcheck/src/conv.rs)). Compiling the shims makes rustc check every card against the crate. A generic function gets one candidate shim per choice of concrete types (`Str`, `[Str]`, `[U8]`, `Int`, `Bool`, and `serde_json::Value` for that crate); [pick.py](tools/pick.py) keeps the first candidate rustc accepts.
- **Limits.** Two crates, chosen because they are common and small; a crate with async functions, traits as the main interface (`tokio`, `serde` itself) or macros would map far worse. Accepted by rustc means the types line up, not that the card means what the function does; the next sections are about exactly that gap. Card names, the record rule and the candidates are mine (INFERRED as design); every count below is MEASURED by [round3.sh](tools/round3.sh), which runs the whole round from the repository root.

## Coverage (MEASURED)

| | `regex` | `serde_json` |
|---|---|---|
| Public functions | 161 | 108 |
| Mapped mechanically, not generic | 119 | 52 |
| ... refused by rustc | 0 | 0 |
| Generic functions | 12 | 24 |
| ... with an accepted candidate | 7 | 18 |
| Getters folded into an owned record (below) | 10 | 0 |
| **Final cards** | **126**, and 2 record types | **70** |
| Not covered | 25 | 38 |

What stays out: in `regex`, `Captures` and everything that returns it (`captures`, `captures_iter`, 18 functions with its own methods), the byte versions of `replace`, both versions of `Captures::extract`, and `Match::range`; in `serde_json`, the borrowing entry and reader types (17), functions over a type parameter of the impl (9), `i128` and `u128` (4), and `from_reader` and `Map::retain`, which take a reader and a closure. The cards are in [regex.cards](data/round-3/regex.cards) and [serde_json.cards](data/round-3/serde_json.cards); with `inout` removed, all 198 lines parse with `tools/check_examples.py` (as written, 131 do, because `inout` is not in the grammar yet).

## Findings

**1. A shim per card is a cheap, complete check of the types; it cannot check the meaning.** rustc refused none of the 171 plain shims, and the smoke test ([smoke.rs](data/round-3/shimcheck/tests/smoke.rs)) shows cards that behave as written: `regex.regex_find_iter` returns owned matches with the right offsets, `serde_json.from_str` and `to_string` round-trip. The same test shows the gap. Seven `serde_json` functions return a mutable borrow into the receiver (`get_mut`, `iter_mut`, `values_mut`, `as_array_mut`, `as_object_mut`, `pointer_mut`, `Value::get_mut`). Their shims compile, because the borrow is converted into a copy, and a write to that copy never reaches the map. A generator therefore needs a rule rustc cannot supply: **a result that is a mutable borrow is refused**, unless it is the receiver itself (`&mut Self`, the builder pattern), whose copy equals the updated receiver. (Own idea; MEASURED by the test.)

**2. Real APIs ask ADR-0019 three questions it does not answer yet.** 63 cards update their receiver. 48 are builder methods that return the receiver, and 4 return nothing; both fit decision 3 ("`f(value, a)` returns the new value"). The rest do not:

- **An update that also returns something else.** `Map::insert` and `Map::remove` return the old value, `remove_entry` the old pair. Called as `insert(m, k, v)`, the ordinary call of decision 3 returns the new map, so the old value has nowhere to go. A pair, or no ordinary form for such functions, are the two answers I see.
- **A result of the receiver's own type that is not the new state.** `Value::take` updates the receiver to `Null` and returns the old content, a `Value`. A translator that reads "returns the receiver's type" as "returns the new state" gets this one backwards, so the rule has to come from the declaration and not from the types.
- **A second mutable argument.** `Regex::captures_read` (4 versions) updates a `CaptureLocations` that is not its receiver, and `Map::append` empties its argument into the receiver. "`inout`, on the receiver only" cannot declare either. Wrapping them by hand (return the locations; `append` as a pure merge) works for these five.

(MEASURED counts; the reading against ADR-0019 is INFERRED.)

*Correction, round 4.* The review record ADR-0019 points to already answers two of these questions. [J3 §8.4](../../docs/review/_records/round-5/work/J3/adr-0019-rules.md) makes the value call of a function that updates and returns give the pair `(T, R)`, which covers `insert`, `remove`, `remove_entry` and `take` with one rule, and J3 §8.1 says that a second updated argument is not expressible in stage 1. What this finding adds is that real APIs need these cases, not that the questions are open. See [round 4](round-4.md).

**3. Generic functions: rustc can rule candidates out, but it cannot choose among them where it matters most.** TRAMA's constraints are a closed set (`Eq`, `Ord`, `Hash`, `Num`; TRAMA-02 §3), so bounds like `DeserializeOwned`, `Serialize`, `Replacer` or `AsRef<str>` cannot be written in a card. Instantiating instead works for 25 of the 27 generic functions that got candidates: `Regex::replace_all` takes `Str`, `RegexSet::new` takes `[Str]`, `Map::get` takes a `Str` key. But for `from_str`, `from_slice`, `from_value`, `to_string`, `to_value` and their variants, all six candidates compile, `Int` and `Bool` included, because they are valid JSON. The choice there is a decision, not a check. The natural one is the prelude's `Json` (TRAMA-02 §5): map `serde_json::Value` to `Json`, publish the `Json` instantiation, and leave the conversion of TRAMA records to and from JSON to the translator, which can generate it, rather than to cards. (Own idea.)

**4. A rule for borrowing types: an owned record, only when the type is nothing more than a value.** A Rust type with a lifetime borrows its input (`Match<'h>` borrows the searched text) and cannot cross into TRAMA as it is. The rule tried here: if every public method of the type reads through `&self` with no other argument, the card gets a record with one field per getter, filled by calling each once (`type regex.Match(start: Nat, end: Nat, is_empty: Bool, len: Nat, as_str: Str)`). That recovers `find`, `find_iter`, `find_at` and `captures_read` in both versions. The condition matters: a first version without it made `Captures` a record of `get_match` and `len`, which compiles and silently drops every group. With it, `Captures` is refused and stays the main gap in `regex`, one for a declaration written by hand (groups as `[Option[Match]]` and names). (Own idea; MEASURED.)

**5. Names: joining the Rust path is forced, and it doubles the length of the name.** A tool name has two segments and a name has one signature (TRAMA-02), while `regex` reuses method names across `Regex`, `bytes::Regex`, `RegexSet` and their builders: 41 method names are shared by 122 of its 126 cards (in `serde_json`, 8 by 16). Joining the path (`regex.bytes_regex_is_match`) removes every clash and costs 4.7 tokens per name against 2.1 for the Rust method name (`serde_json`: 3.0 against 2.1; o200k_base, [cardtok.mjs](tools/cardtok.mjs)), at every call. The alternatives are a third segment in a name, resolving a method by the type of its first argument (overloading on that argument only), or a module per Rust type. This belongs to ADR-0021 question 1 and to question 7 (modules). (MEASURED; the options are INFERRED.)

**6. A crate's whole surface costs little to read.** All 126 `regex` cards and their two records take 3,294 tokens; the rustdoc text of the same functions takes 34,568, its first paragraphs 2,378 (`serde_json`: 1,651, 6,194 and 1,155; o200k_base). A card with the first paragraph of its documentation is about 45 tokens, so a model can be given the entire API of a crate of this size for less than a tenth of its documentation. (MEASURED.)

**7. Effects are the part a generator cannot produce.** Every card claims `ext.regex` or `ext.serde_json`, since nothing in rustdoc says whether a function reads files or the clock. `regex` is in fact pure, and `serde_json` only touches the outside through `from_reader` and `to_writer`. A conservative row per crate, narrowed by a reviewed list of pure functions, is the form ADR-0021 question 4 suggests; to_writer shows why review is needed, since its candidate with `[U8]` compiles and writes into a copy the caller never sees, the same failure as finding 1. (INFERRED.)

## Proposals

| Proposal | For | Status |
|---|---|---|
| Generate outside declarations from rustdoc JSON and check each with a compiled shim; refuse results that are mutable borrows, except the receiver itself | ADR-0021 q. 1, 3 | candidate |
| Declare generic outside functions by instantiation, kept when rustc accepts them; where every candidate compiles, choose by decision (`serde_json::Value` is `Json`) | ADR-0021 q. 1, TRAMA-02 §5 | candidate |
| An owned record for a borrowing type whose public methods are all getters through `&self`; everything else by hand | ADR-0021 q. 2 | candidate |
| Carry J3 §8.4 (pair from the value call) and §8.1 (no second updated argument in stage 1) into ADR-0019 itself; the cases here are its evidence | ADR-0019 | candidate (corrected in round 4) |
| Decide how outside methods are named before declarations are generated at scale (joined path, third segment, or receiver-typed resolution) | ADR-0021 q. 1, 7 | open question |
