# Research by Claude

This folder holds research done by Claude (Anthropic's model) at the creator's request: looking for ideas that improve TRAMA against its three pillars and that are not yet written in the repository or in the conversation it grew from. It proposes; it decides nothing. A finding enters the specification only through the usual route (TRAMA-00, an ADR, rule 4). The ideas of rounds 1 to 3 are also listed in [docs/review/IDEAS.md](../../docs/review/IDEAS.md), section 16; from round 4 on, everything stays in this folder, as the creator asked.

Evidence is tagged as in the rest of the repository: VERIFIED (source read, link given), MEASURED (by a script in [tools](tools/), with its tokenizer named) or INFERRED. Each idea says whether it is Claude's own or comes from a source.

**Where the ideas went next.** After each round was judged ([validation](validation/README.md)), another session carried what fits the project into [T-016](../../docs/tasks/T-016-what-the-research-rounds-change.md), each idea to the task where it takes effect (parts A to D). Its part F lists the ideas parked for later, each with when it comes back; "Not carried, and why" lists the rest. The status column below is updated when T-016 is done (its step 6).

## Reading order

1. This page: what each round asked and where each idea stands.
2. The rounds in order, [1](round-1.md) to [13](round-13.md). The [validation](validation/README.md) folder holds a separate first judgement of each round. Each opens with its question and what came of it, then its method, results and proposals. Later rounds correct earlier ones where needed, and the correction is noted in both places (round 3 finding 2, corrected in round 4).
3. Only if you want to check a number: [data](data/) holds what the models wrote and what the scripts read, and [tools](tools/) the scripts; "Reproducing" below has one line per round.

## Rounds

| Round | Question | Main result |
|---|---|---|
| [1](round-1.md) | Where does a new language lose tokens, and what is not yet in the repository? | The cost of an unfamiliar language is in error recovery, not length; about 14% of model-written Rust is decidable by a translator; five ideas |
| [2](round-2.md) | What do models write for TRAMA's meaning when shown no syntax? | Three samples converge, mostly on TRAMA's forms; four forms explain 36 of 46 parser stops; six proposals |
| [3](round-3.md) | Can declarations of Rust crates be generated, and can rustc check them? | 196 of 269 functions of `regex` and `serde_json`, all accepted by rustc; seven compile and lose their meaning; three cases ADR-0019 must cover (two already answered in its record, see round 4) |
| [4](round-4.md) | Can the census see the update form that ADR-0019 and its record defer to it? | Not with the pilot kit: 0 of 144 programs define a function that updates a parameter. On T-008's state exercises all 30 do, and a quarter of those functions also return a value |
| [5](round-5.md) | Does passing the hidden vectors mean solving the task? | Mostly: of the single-point mutants that change behaviour, the vectors fail nearly all; the few survivors name the missing vectors (three in the kit, five in the state exercises, one corrected after review). Six programs from one model agreed on all 4,071 inputs, so they cannot find unstated edges |
| [6](round-6.md) | What does it cost to send a whole definition for a small change? (data for ADR-0012 decision 4, not a new idea) | Under 8 lines a few tokens more than search and replace; above 16 lines two to seven times more, and most changes land there. Scoping the search text to one definition makes an ambiguous match about five times rarer |
| [7](round-7.md) | Which habits of other languages does TRAMA's parser read today with another meaning? (data for T-011 and ADR-0015 decision 3, not a new idea) | The known list is nearly complete: 609 forms from five languages' own tables give three new silent ones, `x = --a`, `017` and escapes off TRAMA-01's list (`spec/cases` already uses `\r`) |
| [8](round-8.md) | Do the Python, Rust and JavaScript columns of `spec/cases`, written from memory, hold when run? (data for `spec/cases`, not a new idea) | 31 of 37 cells hold; `trim`'s set differs in every donor but Rust and Go; Rust's total order puts the NaN of `0.0 / 0.0` first; rule (3) would accept `"+5"` |
| [9](round-9.md) | Does each donor's nearest spelling give the order of evaluation TRAMA-02 §4.4 fixes? (data for the translator and J3 §7, not a new idea) | In Rust the compiler refuses every in-place spelling that would differ; the silent ones are a lazy `take` and `sort_by_key`, which the round-4 spike has. Go calls before it indexes; JavaScript and Go read an absent key as a value; six rules cost nothing |
| [10](round-10.md) | Which list entries of the prelude does a habit read another way, and do the laws notice? (data for T-004's `open` lines and `spec/cases`, not a new idea) | `sort_desc` on ties, `uniq`, `uniq_by`, `group_by` and `divmod` each split between common spellings. On `shop.top`, three readings change 999, 864 and 337 of 2000 results and pass all four laws, so §7.1's top-k rewrite needs a tie case, not the laws. The string-order rows pass under UTF-16 order too |
| [11](round-11.md) | Does ADR-0012's behaviour comparison see the changes on equal values that the laws miss? | Only if generated values start small: uniform values (proptest's default for `i64`) see none of the `shop.top` or `uniq` changes in 200 seeds, size-scaled values (QuickCheck's rule) see all within 68 inputs. One sentence in TRAMA-02 §6 decides it |
| [12](round-12.md) | Is the card proposed in review shorter than the definition it stands for? | Not with its laws written out: longer than the whole definition for 2 of the 5 example functions with laws (11 of 17 in the repository), 12% more tokens than the definitions. With the laws listed by name, every example card is shorter and they save 48%. Short definitions are not the problem: doc and header save 76% in TRAMA |
| [13](round-13.md) | Can the first run of T-009 resolve a quarter, and does its control between samples say so? | No. In round 4's programs two samples differ little but the Rust to Python ratio moves a lot from task to task, which the control cannot see; simulated with T-009's figures, its verdict says nothing about the run, a third sample barely helps and 11 tasks are about a third of what is needed |

## Ideas and where they stand

| Idea | Round | Status |
|---|---|---|
| Streaming check: stop generation at the first unrecoverable syntax error and repair from the valid prefix | 1 | candidate |
| Time model for pillar 1: decode dominates; input size serves pillar 2 only | 1 | candidate |
| Schelling-point spellings: what independent models write with no reference | 1, 2 | first single-vendor pilot done |
| Outside crates from rustdoc JSON, each signature checked by a rustc shim | 1, 3 | prototype: 196 of 269 functions |
| Refuse a generated declaration whose result is a mutable borrow (rustc accepts it; writes are lost) | 3 | candidate |
| Generic outside functions declared by instantiation; deserialization at `Json` by decision | 3 | candidate |
| Owned record for a borrowing type that has only getters | 3 | candidate |
| ADR-0019: carry its record's answers (pair from the value call, no second updated argument) into the ADR | 3, 4 | candidate |
| Phase A includes state tasks with operations, or it cannot measure `inout` or J3 §6 | 4 | decided by the creator: a third set of five, in the TRAMA arm only (T-010) |
| Count updating functions in three classes: returns nothing, can fail, returns a value | 4 | carried: T-010, the third set |
| Mutate one reference solution per task and read the survivors before sealing the vectors | 5 | done: `check_tasks.py --mutants`; docs/eval/tasks, "Added vectors" (T-016) |
| Three added kit vectors (`caesar`, `format_cents`, `apply_swaps`) | 5 | candidate |
| May a T-008 task carry added vectors, in a separate file? Four state gaps are the first case | 5 | decided by the creator: yes, where the statement decides; docs/eval/tasks, "Added vectors" |
| Read unstated edges with programs from two vendors or by a person, not one model's samples | 5 | carried: docs/eval, "How measuring starts" |
| Threshold for `replace` in the reference: whole definition under about 8 lines, `replace` above about 16 | 6 | candidate |
| `replace` in stage 1 if stage 1 is measured on repositories | 6 | candidate |
| Measure, weighted by change, the length of the definitions that change in repository-shaped tasks | 6 | candidate |
| Two adjacent `-` are an error with two fixes (a decrement, a double negation) | 7 | decided by the creator; in the grammar as T1013 (T-012) |
| An integer literal with a leading zero (also before `_`) is an error | 7 | decided by the creator; in the grammar as T1014 (T-012) |
| An escape off TRAMA-01's list is an error; decide `\r` (evidence for item 15) | 7 | decided by the creator, `\r` joins the list; in the grammar as T1015 (T-012) |
| Correct six donor cells of `spec/cases` and mark the columns as run | 8 | candidate |
| List the 25 `White_Space` code points; add `trim` rows for U+0085 and U+001C | 8 | candidate |
| The total order is not IEEE `totalOrder`: add a row with the NaN of `0.0 / 0.0`; a translation makes every NaN one value before comparing (corrected after review) | 8 | candidate |
| Rule (3) against the parsers: an exception in words, or accept `"+5"`, `".5"`, `"5."` | 8 | open question |
| Rows for `split("a,", ",")` and the ends of `to_str`'s positional range | 8 | candidate |
| Cases for a lazy `take` and a key on one element (G5, G6), and B3b's iteration count | 9 | candidate |
| The translator's `sort_by` computes each key once, in index order (the round-4 spike does not) | 9 | folded into the case proposal (review) |
| What a Go target must do for §4.4: a temporary for each index beside a call | 9 | parked until a second target is chosen (review) |
| Measured donors as precedents for J3's T3013 and T3014 | 9 | record |
| `sort_desc`: equal keys keep their input order (row with tied names against alphabetical order, after review) | 10 | candidate |
| A top-k rewrite (§7.1 class C) is checked by a case with a tie at the cut, not by the laws | 10 | refined in round 11 (the row below) |
| `uniq` and `uniq_by` keep the first; `group_by` groups every element of a key, not runs (already settled by its type) | 10 | candidate |
| `divmod`: `Nat` only for now; the floor pair noted for negative numbers later | 10 | decided by the creator |
| A string-order row above U+FFFF (UTF-16 order passes the current rows) | 10 | candidate |
| TRAMA-02 §6: equal generated values are common enough to be found within the budget (a property, after review), limits at a stated rate as well | 11 | candidate |
| A generator self-test in the conformance corpus: a `uniq` pair and a `shop.top` tie pair must be told apart | 11 | candidate |
| §7.1 class C is checked by the behaviour comparison (ADR-0012), and a `trama_bench` proposal that differs is withdrawn; the tie case is a corpus input | 10, 11 | candidate |
| The card lists laws by name with their state; statements stay under detail `laws` (waits on the ablation, after review) | 12 | candidate |
| When a card would be no shorter than the definition, the view shows the definition with the card's law lines (reworded after review; compared in bytes) | 12 | candidate |
| The card ablation runs its laws arm twice, names and verbatim, each against both baselines (the definition, and the definition plus its laws) | 12 | candidate |
| T-009 reads its result through an interval from the per-task ratios; the control between samples describes noise and stops deciding a third sample | 13 | decided by the creator: T-009, "Reading the result" |
| `expectation.md` states the range a true ratio would give at the run's size, from simulated cells, before any call | 13 | decided by the creator: T-009, "The controls" |
| When the spread asks for more, add tasks before samples, in T-009 and T-010 | 13 | decided by the creator, noting that tasks are scarce: the first run may measure the instrument, and says so (T-009, T-010) |
| Naming outside methods: a joined path costs twice the tokens of the method name | 3 | open question |
| A soft size limit per definition | 1 | candidate |
| Single variant with a payload needs no leading `\|` | 2 | candidate |
| Tolerant reader learns brace records, `mut`, `a..b`, lowercase type names | 2 | candidate |
| Optional type on a local binding | 2 | candidate |
| Measure the repair cost of the integer `/` decision | 2 | candidate |
| `opt ?? default` | 2 | candidate |

## Reproducing

From the repository root, after `npm install --prefix research/claude/tools` (it installs the `js-tiktoken` version that `tools/package.json` pins, beside the scripts):

```sh
node research/claude/tools/plumbing.mjs docs/review/_records/round-4/work/J2/rs     # round 1, Rust plumbing
node research/claude/tools/defsize.mjs docs/review/_records/round-4/work/J2/trama   # round 1, definition sizes
node research/claude/tools/zero_tokens.mjs                                         # round 2, token counts
python3 research/claude/tools/zero_first_error.py                                  # round 2, parser stops
sh research/claude/tools/round3.sh                                                 # round 3, needs Rust and crates.io
node research/claude/tools/cardtok.mjs /tmp/tmp.XXXX/out regex serde_json          # round 3, token counts (folder printed by round3.sh)
python3 research/claude/tools/r4_userdef_py.py -v research/claude/data/round-4/state/s1/py/*.py   # round 4, more lines in round-4.md
sh research/claude/tools/r5_kit_diff.sh                                            # round 5, needs Rust; more lines in round-5.md
# round 6: four commands per project, listed in data/round-6/README.md
# round 7: four commands, listed in round-7.md; needs Python, Node with TypeScript, Go, a JDK, Rust and gcc
research/claude/tools/r8_donors.sh                                               # round 8; needs Python, Node, Rust, Go, a JDK and gcc
research/claude/tools/r9_order.sh                                                # round 9; needs Python, Node, Rust, Go, a JDK and gcc
research/claude/tools/r10_names.sh                                               # round 10; needs Python, Node, Rust, Go and a JDK
research/claude/tools/r11_collide.sh                                             # round 11; needs Python
research/claude/tools/r12_cards.sh                                               # round 12; needs Python and Node
research/claude/tools/r13_power.sh                                               # round 13; needs Python and Node
```

The round-2 samples are in [data/round-2](data/round-2/): the brief the models received, the tasks, and the 48 programs with each sample's own summary of its syntax. They are written in invented syntaxes, so they use the extension `.lang` and are not checked as TRAMA.

The round-3 cards are in [data/round-3](data/round-3/) with the extension `.cards`: they use `inout`, which the grammar does not have yet, so they are not checked as TRAMA either. [shimcheck](data/round-3/shimcheck/) is the Rust crate that holds the shims rustc accepted and the smoke test.

The round-4 programs are in [data/round-4](data/round-4/), with the source and licence of the state tasks.
