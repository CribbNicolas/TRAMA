# Round 2: what models write for TRAMA's meaning with no syntax

**Three independent samples of one frontier model, given TRAMA's meaning and no syntax, invented nearly the same language, and it agrees with TRAMA on most constructs.** Four disagreements explain 36 of the 46 points where the repository's parser stops on their programs.

## Method and limits

Three fresh subagents on the decided model (Opus 5.5) received [a one-page description of the meaning](data/round-2/semantics.md) and the 16 tasks of R4-J2 ([tasks.md](data/round-2/tasks.md)), with no syntax and no access to the repository. Each wrote all 16 tasks at the first attempt in "the syntax such a language should have" and summarised its choices ([a](data/round-2/zero/a/SYNTAX.md), [b](data/round-2/zero/b/SYNTAX.md), [c](data/round-2/zero/c/SYNTAX.md)).

Limits: one model, so agreement is a hint, not convergence across vendors; the description of the meaning shapes the answer (it says return types are written, for example); nothing was checked for correctness, and the samples assumed a generous library; R4-J2's TRAMA was written by another writer with the reference.

## Construct by construct

TRAMA's column is v0.1 as the skill states it, with the creator's decisions where they differ.

| Construct | Sample A | Sample B | Sample C | TRAMA | Result |
|---|---|---|---|---|---|
| Function head | `fn f(p: T) -> R` | same | same | same (return type decided) | same |
| Bindings | `let` / `var` | same | same | `let` / `var` (decided) | same |
| Sum type | `A(T) \| B` | same | same | same | same |
| Match arm | `Pat => e` | same | same | same | same |
| Fail and catch | `fail E`, `e catch { P => x }` | same | same | same | same |
| Laws | `law n(x: T) = e` | same | same | same | same |
| Lambda | `\|x\| e` | `x => e` | `x => e` | `x => e` | 2 of 3 |
| Chaining | `x.f(a)` | `x.f(a)` | `x \|> f(a)` | both | covered |
| Single variant | `type E = V(T)` | same | same | `type E = \| V(T)` | differs |
| Record | `type S = {a: T}` | same | same | `type S(a: T)` | differs |
| Local type | `var x: [int] = []` | same | same | not allowed | differs |
| Range | `0..n` | same | same | `range(0, n)` | differs |
| Map literal | `{"a": 1}`, `{:}` | same | `{}` empty | `["a": 1]`, `[:]` | differs |
| In-place parameter | `mut c: T` | same | same, also at the call | `inout` (ADR-0019) | differs |
| Default for an Option | `opt ?? d` | same | same | `get_or` | differs |
| Integer division | `a / b` | same | same | `/` on `Int` is an error (decided) | differs |
| Type names | `int`, `?T` | `int`, `T?` | `int`, `T?` | `Int`, `Option[T]` | differs |

Three differences are deliberate choices of meaning: integer `/` (truncation and floor must not be confused), `inout`, and capitalised types. The others have not been tested by the census. Lines in the 48 programs: `..` ranges 37, local type annotations 18 (in 16 programs, mostly on empty collections), `??` 12; integer `/` appears in RPN, LIS and running median in every sample.

## Token counts (MEASURED)

[tools/zero_tokens.mjs](tools/zero_tokens.mjs), o200k_base; laws and comment lines removed from the samples, since R4-J2's files have neither.

| Version | Tokens, 16 tasks | Against TRAMA | Reference text needed |
|---|---|---|---|
| Python (R4-J2) | 2,075 | 0.79× | none |
| Sample B | 2,265 | 0.87× | none |
| Sample A | 2,425 | 0.93× | none |
| Sample C | 2,526 | 0.97× | none |
| TRAMA v0.1 (R4-J2) | 2,613 | 1.00× | the skill, 2,586 tokens |
| Rust (R4-J2) | 3,249 | 1.24× | none |

Most of the gap is in two tasks: running median (about 113 tokens in the samples, 250 in TRAMA) and grid components (about 245 against 311), where the samples assumed library calls TRAMA v0.1 lacks, as R4-J2 had flagged. The table says more about the prelude than about spellings. What it does show: a spelling the model already expects costs nothing in the prompt, and each "differs" row is a line the skill must carry.

## Where the parser stops (MEASURED)

[tools/zero_first_error.py](tools/zero_first_error.py) runs `tools/check_examples.py` on the 48 programs. Two parse; 46 stop early:

| Cause of the first error | Programs | Handled? |
|---|---|---|
| Braces for a record or map type (`type S = {a: T}`, `{str: str}`) | 11 | no |
| Type on a local binding (`var st: [int] = []`) | 10 | no |
| Single variant without a leading `\|` | 8 | no |
| `let` | 7 | decided, waits on T-012 |
| Other (`[0; n]`, `\|x\|` lambdas, `--` comments, and so on) | 10 | mixed |

On the failing programs 85% of the characters follow the first error: the share a streaming check (round 1, idea 1) would save here, against EAGER's 65% for Python run-time errors. An upper bound: with the reference far fewer errors occur.

## Proposals

Origin of all six: Claude, from this pilot. All are candidates in IDEAS.md §16; none changes the grammar.

1. **No leading `|` for a single variant with a payload.** Every single-variant type the samples wrote has one (`type LexError = BadChar(str, int)`). `type E = V(T)` cannot be an alias, since type arguments use `[ ]`; only a bare `type E = V` is ambiguous and keeps the rule. It removes the first error in 8 of 48 programs and cannot silently mean something else.
2. **The tolerant reader (ADR-0015) learns the convergent forms**: brace records to `type S(a: T)`, `mut` to `inout`, `a..b` to `range(a, b)`, lowercase type names to capitalised ones. Each is unambiguous where it stands. Map literals `{k: v}` are not, because a block also opens with `{`; they stay an error with a fix.
3. **An optional type on a local binding.** It gives the checker an earlier error on empty collections and can be dropped from the canonical text when it adds nothing.
4. **Measure the integer `/` decision.** The census should record how often the diagnostic and its fix repair it in one turn.
5. **Consider `opt ?? default`**, including `?? fail E`, which would replace `get_or` and many matches on `Option`. A new operator needs the rule 4 check and a row in SPELLINGS.md.
6. **Repeat across vendors** once T-009 provides access.
