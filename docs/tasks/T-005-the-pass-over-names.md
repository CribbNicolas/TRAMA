# T-005: The pass over names

| | |
|---|---|
| Stage | 1 |
| Depends on | T-003 (the tree), T-004 (the prelude); T-012 if it is merged first, for the rule on `let` |
| Needs the creator | nothing |
| Size | medium: one or two sessions |

## Why

After the parser, this is the first pass that knows what a program refers to. It is where the most common mistakes of a model writing a new language are caught: a function that does not exist, a name bound twice, a variable assigned inside a lambda. Its answers are the first real test of the leading pillar: each has to say what was found, what was expected, and the fix, in a size that is bounded. It is also the first user of the tree, and it gives T-010 an exact answer to "which names did the model reach for that the language does not have".

## Read first

- [TRAMA-02](../../spec/TRAMA-02-Semantics.md) §2 (names and resolution) and, in §3, the paragraphs "Scope" and "Rules a first attempt meets".
- [TRAMA-03](../../spec/TRAMA-03-MCP-Surface.md) §4: the shape of a diagnostic, the codes that begin with `T2`, and fixes with their three levels of confidence.
- T-003 and T-004, for the tree, the ids of nodes and the prelude's data file.

## What exists today

- The rules, in prose (TRAMA-02 §2 and §3). In short: qualified names are unique and there is no import; a short name is a local, a definition of the same namespace, a prelude name, or, on input, a definition of another namespace when exactly one has that name; in `a.b` a local `a` makes the dot a field access, anything else makes it a qualification; a constructor resolves by unique name or by the expected type; a name bound in a block ends with the block; binding a visible name again is an error; a lambda cannot assign to a variable of the function around it.
- The codes (TRAMA-03 §4.2): T2001 ambiguous, T2002 unknown, T2004 bound again, T2006 never read, T2008 a lambda assigns outside itself, T2009 a local named like something the same function calls. T2007 needs to know that an expression is pure and T2010 needs a catalogue of tools: neither can be decided by names alone.
- **No reference to compare with.** The parser had `tools/check_examples.py`. For names there is only a prototype written in review (`docs/eval/census/kit/census_names.py`, with no tests), which may be read and must not be trusted.
- No store of definitions exists. "The program" can only be the set of texts given in one call.
- Most samples in the Markdown of the repository are fragments that use definitions not shown. The five canonical programs under `spec/examples` are meant to be complete.

## What to deliver

1. **`trama_core::names`**: the trees of a set of texts and the prelude table in; a resolution table and diagnostics out. The tree is not changed.
   - The table says, for the id of every node that uses a name, what it refers to: a parameter, a local binding (by the id of the node that binds it), a definition (by qualified name), a prelude name, a constructor.
   - **What names alone cannot decide is recorded as undecided, with its candidates**, for the checker: a field of a local (`a.b`, where `b` depends on the type of `a`); `x.f(a)` on a local, which is a field called or a function applied; a constructor with several candidates.
2. **Diagnostics** T2001, T2002, T2004, T2006, T2008 and T2009 (the part about prelude names), each with found and expected, and:
   - T2001 lists the candidates, qualified;
   - T2002 lists the closest names that are visible there, with their signatures, at most five;
   - two definitions with one qualified name, and a definition named like a prelude name, are errors. If TRAMA-03 §4.2 has no code for them, the row is added in the same pull request;
   - T2011, which T-012 added: `=` on a name never declared, with the fix that adds `let`.
   - a variant named like a visible type, as in `type T = Int | Str`, which an author from TypeScript or Python reads as a union and TRAMA reads as a sum of two new variants: an error that says TRAMA has no unions and shows the sum, `| AnInt(Int) | AStr(Str)`. Found in the review of T-013. If TRAMA-03 §4.2 has no code for it, the row is added in the same pull request.
3. **Fixes as data**, the first in the project: T2004 (the first binding becomes a variable), T2002 (replace with the closest name) and T2011 (add `let`), each with the span, the replacement text and its level of confidence. Nothing applies a fix in this task.
4. **A third rendering in `tools/prelude.py`**: `crates/core/src/prelude_table.rs`, generated from the data file and covered by `render --check`.
5. **`trama names <files>`**: the diagnostics. `--table` prints the resolution, one use per line. `--unknown` prints only the names called that resolve to nothing, one per line with a count, which is what T-010 reads. `--batch` as before.
6. **A table of cases**: `crates/core/tests/names/`, one small file per sentence of the rules, each starting with a comment that quotes the section it tests and lists the diagnostics expected, by code and position. At least one case that must be accepted and one that must be refused per rule.
7. **`tools/check_names.py`**, a check for CI, with three parts:
   - the five canonical programs and `spec/cases/cases.trama` resolve with no diagnostic, or each diagnostic is listed in the pull request as a mistake found in an example;
   - **every use is seen**: for each use of a name in the canonical programs, the use is replaced by a name that exists nowhere and the pass must report exactly one T2002, at that span;
   - **every definition matters**: each definition is removed in turn and the pass must report T2002 at each of its uses and nowhere else;
   - **every sample**: the pass runs over every sample that `tools/check_examples.py` reads, the blocks of the Markdown files included, and prints any T2011. A T2011 there is a binding that T-012 left without `let`, which no earlier check could see (T-012, "Risks"); it is corrected in this pull request.
8. **Texts**: "Checks" in AGENTS.md and README.md; the status in [the list](README.md).

## Choices made here, and why

- **A table beside the tree, keyed by node id.** The tree stays what the author wrote. The checker will add its own tables the same way, and a tool that answers "who uses this definition" reads this one backwards.
- **Undecided is a value, not a guess.** The rules give locals priority and leave fields to types. A pass over names that guessed "field" or "function" for `x.f(a)` would be right most of the time and would hide the cases where it was not. The checker receives the candidates and decides with the type in hand.
- **The program is the set of texts given.** That is all that exists before the store of stage 2, and it is enough for a file, for the answers of T-010 and for the tasks of the coarse tests.
- **Tests built from the rules and from mutation, since there is no reference.** The cases tie each sentence of the specification to an input, so a rule that changes shows which cases change. The two mutation checks need no expected output written by hand: they prove that no use and no definition escapes the pass, which is the mistake a pass over a new tree is most likely to make (a kind of node it forgot to walk into).
- **At most five suggestions, with signatures.** TRAMA-03 bounds notes at ten; an unknown name is the commonest error there will be and its answer is read on every correction. Five names with their signatures let a model choose without a second call; more is context spent on unlikely candidates.
- **Closeness by edit distance, with ties broken by the order of the prelude.** It is deterministic and needs nothing. Whether suggesting by type or by habit from other languages does better is measured later, on real answers.
- **Fixes are data and nothing applies them.** Which fixes are applied without asking is a decision about the tool surface (ADR-0020, open). The data has to exist first, and its level of confidence is what that decision will be made on.

## Out of scope

- Types, fields, effects, exhaustiveness: the checker.
- T2007 and T2010.
- Writing short names qualified, or any rewriting: the formatter.
- Definitions that live anywhere but in the texts given: the store.
- The namespaces of external tools.

## Steps

1. Branch with T-003 and T-004 merged. Add the Rust rendering of the prelude and its check.
2. Collect definitions from all texts: qualified names, duplicates, clashes with the prelude.
3. Scopes: parameters, bindings, blocks, patterns, lambdas. Write the cases for the paragraph "Scope" first and make them pass.
4. Resolution of uses, in the order of TRAMA-02 §2. Cases first again.
5. The remaining diagnostics and the three fixes.
6. `check_names.py`. Run the canonical programs; treat every diagnostic as a finding to explain.
7. The mutation checks. Expect the second to find uses the pass does not reach.
8. CI, the texts, the status.

## Done when

- `python3 tools/check_names.py .` prints, for the canonical programs: 0 diagnostics (or the list explained in the pull request); the number of uses mutated and 0 missed; the number of definitions removed and 0 wrong; and for every sample, 0 T2011.
- `cargo test` runs the table of cases; every sentence of TRAMA-02 §2 and of the paragraph "Scope" has a file that quotes it.
- A text with a name bound twice prints T2004 in the shape of TRAMA-03 §4.1 with its fix line, and the fix's replacement, applied by hand, makes the diagnostic go away.
- `trama names --unknown` on a text that calls `lenght(xs)` prints `lenght 1`, and the diagnostic suggests `len`.
- No dependency was added to `trama_core`; the WebAssembly build succeeds.
- The earlier checks print what they printed before.

## Risks

- **A sample defines a name the prelude now has.** `docs/research/data/tokens/samples/math4` defines `div`, which T-004 made a prelude name. The pass reports it; the sample's function is renamed and the sample measured again, and the pass makes no exception for it.
- **The canonical programs do not resolve cleanly.** Likely, and useful: nothing has ever checked their names. A wrong example is corrected in this pull request with the correction listed; a rule that the examples break on purpose is a contradiction for the creator, written down and not settled here.
- **A sentence of the rules can be read two ways.** Write both readings as cases, implement the one the examples follow, and add the question to [docs/review/IDEAS.md](../review/IDEAS.md).
- **T2006 fires on names that are read only by something this pass cannot see**, such as a law or a plan. Report it at the level TRAMA-03 gives it and note the cases; do not silence it by guessing.

## Report

The pull request says: the outputs of the checks; what the canonical programs revealed; the sentences that could be read two ways; how many kinds of node the mutation check found unvisited on its first run; the codes added to TRAMA-03.
