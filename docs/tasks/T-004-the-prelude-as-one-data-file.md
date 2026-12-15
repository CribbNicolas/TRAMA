# T-004: The prelude as one data file

| | |
|---|---|
| Stage | 0.5 |
| Depends on | T-001 |
| Needs the creator | nothing more: he answered (see "Needs the creator") |
| Size | small to medium: one session |

## Why

The creator decided that the prelude is large, eighty to a hundred and twenty names, and lives "in one data file from which the specification, the reference and the tables are generated" ([TRAMA-00, "Decisions"](../../spec/TRAMA-00-Principles-and-Scope.md)). Today it is a block of text typed twice, with most result types missing. Three things wait on it: the pass over names needs a table of what exists (T-005); the first measurement of TRAMA needs to tell a name a model invented from one the language has (T-010); and every name is provisional until models have been seen writing, so the list will change often, and a list that lives in three places changes in two of them.

## Read first

- [TRAMA-02](../../spec/TRAMA-02-Semantics.md) §2 and §3, from "Operators" to the prelude block and the paragraph on `Json`.
- [spec/cases/README.md](../../spec/cases/README.md): the proposed cases, and that they are not accepted.
- [TRAMA-00, "Decisions"](../../spec/TRAMA-00-Principles-and-Scope.md), the rows "Meanings" and "Prelude".

## What exists today

Checked on `main` at `27b19f3`.

- The prelude is a block of text in TRAMA-02 §3 with 73 names (MEASURED by counting `name(` in the block), and the same block, character for character, in the skill `.agents/skills/trama-syntax/SKILL.md` and its copy under `.claude`.
- The block gives arguments by name and a result type for a handful of entries. For the rest the signature has to be read from the prose of TRAMA-02, where it is there at all.
- TRAMA-02 still says "The prelude is small". The decision says large.
- TRAMA-02 §3 still says that integer `/` truncates towards zero. The decision is that integer `/` is an error and division has named functions. The block has `divmod` and no other. `spec/cases/cases.md` proposes `div` and `rem` (truncating) and `floor_div` and `mod` (rounding down); nobody has accepted them.
- The decision names `get_or` and `counts` for reading a map safely. `get_or` is in the block; `counts` is not.
- `len` is the one name with a signature per kind of collection (TRAMA-02 §3, "Rules a first attempt meets").
- Open meanings are listed in TRAMA-02 §3: the rounding of `round`, conversions, the text of a float, what `trim` and `lower` do outside ASCII, and others.
- The reference parser can parse a type, and a signature inside a definition header.

## What to deliver

1. **`spec/prelude/prelude.toml`**: one entry per name, with:
   - `name` and `group` (lists, numbers, text, maps, time, json);
   - `sig`: the signature in TRAMA's own notation for parameters and types, as it would appear in a header; a list of them for `len`;
   - `where`: constraints on type variables, from the closed set of TRAMA-02 §3;
   - `fails`: the type of the failure, if it can fail; `effects`, if any (`now`, `today`);
   - `doc`: one line, at most a hundred characters;
   - `origin`: `specification`, `decision` or `review`; and `open`: what the specification does not yet determine about it, in a line, when something is open.
2. **The content**: the 73 names of the block, transcribed; `counts`; the division functions under the names the creator accepts. No other name is added.
3. **`tools/prelude.py`** with two commands:
   - `check`: the file is well formed; names are unique, are valid names and not reserved words; every `sig` parses with the reference parser; every type named in a signature is a built-in type or a type variable. It is added to the job `checks`.
   - `render`: rewrites the regions marked as generated: the block in TRAMA-02 §3, the block in the skill and its copy, and a new `spec/prelude/README.md` with the full table (name, signature, failure, the line of documentation, what is open). `render --check` changes nothing and exits with 1 if any region is not what would be generated; it is added to the job `checks`.
4. **Markers** around each generated region: an HTML comment before and after, naming the generator, so that a reader knows not to edit it and the tool knows where to write.
5. **TRAMA-02 brought in line with the decisions it lags**: "small" becomes the decision's wording; the sentence on integer `/` becomes the decided rule and names the functions. Said in the commit as fixing a stale text. The same change reaches every sample that divides integers with `/`. Two are known, in the kit's meaning items (`docs/eval/census/kit/meaning/items.md`): in M10, `10 / x` becomes `div(10, x)` and its return type `[Int]` stays ([T-012-returns](T-012-returns.md)); M1 asks what `-7 / 2` is, so its expected answer becomes the error, not its body.
6. **The status** in [the list](README.md), and a line in AGENTS.md, "Rules": the prelude is edited in the data file and nowhere else.

## Needs the creator

**Provisional names for integer division.** The decision says division "has named functions" and does not name them. Proposal: `div(a, b)` and `rem(a, b)` truncate towards zero; `floor_div(a, b)` and `mod(a, b)` round down; `divmod` stays and says in its entry which pair it returns. These are the names proposed in review; like every name in the prelude they stand until the census shows what models write. A yes is enough.

**Answered by the creator:**
- Yes to `div`, `rem`, `floor_div` and `mod` as proposed.
- **`divmod` is not as this proposal says.** He decided it on `Nat` only, for now. The floor pair, `(floor_div(a, b), mod(a, b))`, is noted as the option if it is later opened to negative numbers. The decision and its data are in [round 10](../../research/claude/round-10.md), finding 3 and its decision. The entry says this, and not "which pair it returns".

## Choices made here, and why

- **TOML, read with Python's standard library.** The file is reviewed by a person line by line, it needs comments (why an entry is open), and the gate must install nothing to read it. JSON was set aside for having no comments; a table in Markdown for needing a parser of its own.
- **Signatures in TRAMA's notation, not as structured data.** A signature spelled as lists of parameters and nested type objects would be a second grammar of types, maintained by hand. Written as the language writes it, the reference parser validates it today, the Rust parser reads it tomorrow, and it is already the text a model is shown.
- **Constraints, failure and effects are separate fields.** The grammar has no input form for a `where` clause yet (TRAMA-01 §12, item 13), and the effect row is derived text. Keeping them out of `sig` means the file does not depend on spellings that are still open.
- **Generated regions with markers, and a check that fails when they are stale.** This is what makes "one data file" true and keeps it true. It is also the answer to what T-001 left open about tables that are partly written by hand: the generator owns a region, not a file.
- **Nothing is invented.** Where TRAMA-02 does not determine a result type or a behaviour, the entry says so under `open`. A plausible guess in this file would be generated into the specification and the reference and become a fact nobody decided. The list of open entries is a deliverable: it is the work order for the table of cases.
- **Only what is decided is added.** The prelude will grow towards the decision's eighty to a hundred and twenty by what models reach for (T-010), not by what seems useful today.
- **No table for the Rust code yet.** T-005 adds a third rendering to the same tool when there is code to consume it.

## Out of scope

- Renaming, removing or reordering arguments of any existing name: the census decides.
- Closing the open meanings, or accepting `spec/cases`: the creator's, case by case.
- What a name costs in tokens (TRAMA-01 §12, item 9): T-011.
- Implementing any function.

## Steps

1. Get the creator's answer on the four names.
2. Write `tools/prelude.py check` and an empty data file; make the check fail on a duplicate, a reserved word and a signature that does not parse.
3. Transcribe the block, group by group. For each name, find its signature in TRAMA-02; write it, or write what is open.
4. Add the markers and `render`. The first run must leave the block in TRAMA-02 and in the skill with the same names in the same groups as before, plus the additions; compare the lists of names before and after mechanically.
5. Correct the two stale sentences of TRAMA-02.
6. Run every check, `check_repo.py` in particular: the skill's two copies must still be identical and within budget.

## Done when

- `python3 tools/prelude.py check` passes, and fails on each of the three faults of step 2 when one is introduced.
- `python3 tools/prelude.py render --check` passes; after a name is added to the data file by hand it fails, and after `render` it passes again with the name present in TRAMA-02, in both copies of the skill and in `spec/prelude/README.md`.
- The set of names generated is the 73 of today plus `counts` and the accepted division functions, and nothing else; the pull request shows the two lists compared.
- Every entry has a `sig` or an `open` line saying why not.
- TRAMA-02 no longer says the prelude is small or that integer `/` truncates.
- The earlier checks print what they printed before, except the count of links.

## Risks

- **A signature the reference parser cannot read**, because it needs a form the grammar lacks (a function parameter with an effect row, a constraint). Put what parses in `sig` and the rest in the separate fields; if a signature cannot be written at all, that is a finding for TRAMA-01 §12 and the entry says so.
- **The generated block is longer than the one it replaces** and the skill passes its budget. Keep the block's compact layout (several names to a line); the full table is in the README, not in the skill.
- **Transcribing changes a name or an order of arguments by accident.** Step 4's mechanical comparison is for names; for arguments, read the diff of the block.

## Report

The pull request says: the names before and after; how many entries are open and the list of what is open; the two sentences of TRAMA-02 that were corrected; the output of both commands.
