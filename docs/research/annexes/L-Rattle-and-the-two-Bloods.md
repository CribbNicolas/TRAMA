# Research L — Rattle and the two Bloods

Date: 2026-12-22. Three projects read at the creator's request, to answer: where does TRAMA differ, where does it overlap, how can it live beside Rattle, and what should it learn. What follows from it as work is in [the proposed plan](../../tasks/PLAN-after-rattle.md).

Claims are tagged **VERIFIED** (source fetched, commit or URL in the list at the end), **MEASURED** (counted here, command given) or **INFERRED**. Nothing was built or run: these are readings of repositories and pages.

---

## 1. What each project is

| Project | The question it answers | State on 2026-12-22 |
|---|---|---|
| **Rattle** (Anthropic) | How can one know that code is correct, down to the executable? | Works on x86-64 Linux only. One commit, 17 December. Apache-2.0 |
| **Blood** (anomalyco) | How are fast native programs written with no `unsafe`? | Five command-line tools published; the compiler is announced and not released |
| **Blood** (jkindrix) | Can five language ideas live in one systems language? | A one-person research compiler that compiles itself, with its gaps documented |
| **TRAMA** | What does it cost an agent to reach a correct program? | Nothing executes it yet |

The two Bloods share a name and nothing else.

## 2. Rattle

VERIFIED at commit `3237c14` [1] unless tagged otherwise.

- **It is not maintained.** The README says "Not maintained and not accepting contributions". It can be learnt from and connected to; it cannot be depended on.
- **Its premise is close to TRAMA's**: verification matters because models will write most code, and people review contracts and specifications without reading proofs.
- **Contracts and proofs are in a second language**, AnTT, a proof assistant. A clause cannot call a Rattle function.
- **It accepts ordinary Rust.** A `.rs` file is read in a dialect where integer overflow and a bad index panic, and safety is often proved with no contract. Such a file cannot hold a contract; it has to become `.rt` with an attribute.
- **It is heavy to start.** Building it from source takes four to six hours on 12 cores with 32 GiB of memory. There is no package manager, and calling foreign code turns its contract into an axiom.
- **It names its own holes**: a threat model says what a verified build guarantees, what is trusted and what is known to be wrong.
- **Two of its open questions are subjects of TRAMA**: one effect system in place of several mechanisms, and contracts a person can read without knowing AnTT. A third, adoption from other languages, is what a translator could offer.
- **Proof against code**, lines of `.antt` against lines of `.rt` in its examples, tests and blank lines included (MEASURED, `find DIR -name '*.rt' -print0 | xargs -0 cat | wc -l`, and the same for `.antt`):

| Example | `.rt` | `.antt` | Ratio |
|---|---|---|---|
| `chunks` | 101 | 269 | 2.7 |
| `zlib` | 7,493 | 19,976 | 2.7 |
| `ray_tracer` | 6,443 | 28,358 | 4.4 |
| `exprc` | 858 | 7,485 | 8.7 |
| `rounding` | 256 | 4,811 | 18.8 |

Lines are not tokens, and these are showcase programs. The table says that a proof is a real cost, not how much an agent pays for one.

## 3. Blood, by anomalyco

VERIFIED from its README at commit `5a34411` [2] and its site [3]; the figures are the project's own.

- Typed effects (`needs`, `fails`), value semantics, no `unsafe`, native code and WebAssembly.
- **The program is held in a store by definition**, one per hash; checks and tests are cached per function, and a one-file edit is said to be rechecked in 32 ms. This is the closest overlap with TRAMA (ADR-0001, ADR-0006, ADR-0020).
- The source was promised for "next week" in a README last changed on 13 December. It was not in the repository on 22 December.
- No claim about models writing the language, tokens or an interface for agents to the store was found.

## 4. Blood, by jkindrix

VERIFIED at commit `3ceccbd` [4]. Its list of limitations is the useful part. Three of its gaps are traps on TRAMA's own path:

- **GAP-11**: a definition that calls another changes hash when an unrelated definition is added to the file. The author suspects references are hashed by position; the cause is unconfirmed.
- **GAP-16**: a type error in an imported module is a warning, and the build goes on.
- **GAP-17**: built-in input and output is not tracked as an effect, so a function marked pure can print.

## 5. Where TRAMA overlaps and where it differs (INFERRED)

**Overlap**

- With Rattle: the premise, and the row "Trust" of [DIRECTION.md](../../../DIRECTION.md). There a proof is stronger than a tested law, always.
- With anomalyco's Blood: effects in signatures, a program held by definition, checks and tests cached by definition.
- With jkindrix's Blood: effects in signatures, identity by content.

**Difference**

- What leads TRAMA is the cost to the model. No measurement of that was found in the other three.
- A law is written in the language of the program, so a reviewer learns one notation.
- TRAMA has no backend and no processor of its own; it is specified apart from any target.

**What this does not say.** These are differences of design. TRAMA runs nothing, and in its first run Python and Rust each solved 22 of 22 at the first attempt ([docs/eval](../../eval/README.md)). The larger risk is not one of these projects: it is that TRAMA saves nothing over Python or Rust.

## 6. How TRAMA could live beside Rattle (INFERRED, untested)

Three levels, with Rattle always optional:

1. **Normal**: TRAMA to Rust, laws tested with generated inputs.
2. **Memory safety**: the same Rust given to Rattle as `.rs`. Its checked arithmetic and indexing agree with TRAMA's `Int`. Unknown: how much of what a translator emits the dialect accepts.
3. **Critical code**: a law becomes a total function whose contract says that it returns `true`, and an agent writes the proof. Stating it looks mechanical. Proving it is not: a caller sees only the contract of what it calls, so the functions under the law need contracts too.

Level 3 is possible only while laws stay pure and total.

## 7. What to learn

- **Answers that carry the next step.** Rattle prints each open goal, the facts that may be used and the text to paste, and can check only some functions after an edit. For [T-006](../../tasks/T-006-study-prior-work-for-the-tool-surface.md).
- **Attack the contract.** Rattle's guidance asks what a lazy or hostile program could return and still meet the claim, and ends by planting bugs. TRAMA needs this: three readings of `shop.top` pass its four laws ([T-016](../../tasks/T-016-what-the-research-rounds-change.md)).
- **A page of guarantees**: what holds, what is trusted, what is known to be wrong.
- **Three tests before the store exists**, from §4: an unrelated definition changes no hash; a type error in an imported module blocks; every input or output is in the effect row.

## 8. Not verified

- Rattle was not built, and no Rust was passed through its dialect.
- No benchmark of any of the three was reproduced.
- How anomalyco's store computes a hash or selects tests: not published.
- Whether Anthropic has plans for Rattle beyond what its README says.

---

## Sources

1. https://github.com/anthropics/rattle, commit `3237c1496bb7566637d2bacf51c67d8c984d4e56`: `README.md`; `rattle/README.md`; `rattle/docs/GUIDE.md`; `rattle/docs/THREAT_MODEL.md`; `rattle/tests/dialect/README.md`; `skills/rattle/SKILL.md` and `references/large.md`; `rattle/examples`.
2. https://github.com/anomalyco/blood, commit `5a34411bb54248d821159028fedd37de91f726ec`: `README.md`.
3. https://blood-lang.org, with `/bgrep`, `/bfd`, `/changelog`, `/llms.txt` and `/llms-full.txt`.
4. https://github.com/jkindrix/blood, commit `3ceccbd2d0a57d43bf6d45a197fdc90d553eddf2`: `README.md`; `CLAUDE.md`; `docs/KNOWN_LIMITATIONS.md`.
