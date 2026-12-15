# Before an implementation plan

What the creator and the working session have to settle so that an implementation plan can be written. It is an agenda, in the order in which each item unblocks the next. The decisions themselves, with what review proposes, are in the table of [TRAMA-00](../spec/TRAMA-00-Principles-and-Scope.md); the numbers in brackets point to it.

Nothing here is decided. An item leaves this page when its answer has been written where it belongs: a pillar or a stage in TRAMA-00, a decision in an ADR, a number in the census protocol.

## A. What the project is aiming at

1. **How the second pillar is counted** [1]. Raw tokens in and out, as it is written today, or cost under a frozen price list with raw tokens reported next to it. And where the saving is looked for: small tasks, where no language can show a fifth fewer raw tokens, or programs and repositories large enough for turns and reading to dominate.
2. **Which pillar leads, and how the three are traded** [3]. A reported copy invites one more turn (third pillar) while the first two say stop. Review proposes leading with the third: fast code and fewer programs that run and are wrong, at a cost no higher than the fast language's.
3. **How far translated code may be from code written directly** [10]. Measured today by hand: 0.8 to 1.2 for loops and kernels with ownership analysis, 1.8 for pipelines over records.
4. **When the project stops** [4], and what it is allowed to spend first: money, tokens and weeks for the census, for stage 1.

## B. The first experiment

5. **Whether the census may stop the project, and at what threshold** [2]. Three reviewers propose that it stop only when TRAMA is clearly dearer than the fast language, and that the stricter threshold wait for stage 1.
6. **What the census runs on.** Which three vendors and which exact models; whether there is API access to each; the reasoning-effort settings; the budget (about 20 million tokens in the corrected protocol). Whether the previous generation of each model is included.
7. **Who writes the prompts.** The protocol asks for someone who has not read the grammar. An isolated session without access to the repository is the only candidate so far.
8. **The rivals.** The fast baseline among Rust, Swift, C++ and Go. Whether a checked subset of Swift runs as an arm: it is the alternative spelling review found, and the question behind it is whether the creator is willing to adopt or layer over an existing language if it does as well.
9. **What happens if the census says stop.** Review left one fallback on the table: TRAMA as a layer of contracts over Rust (derived effects and failures, laws, behaviour reports) with the model writing Rust.

## C. The language, as far as an evaluator and a translator need it

10. **[ADR-0018](../spec/adr/0018-one-notation-translated.md) and [ADR-0008](../spec/adr/0008-implementation-and-back-end.md)** [5, 6]: one notation, translated; Rust as the target; and the language the tools are written in, for which the record asks a two-day comparison.
11. **[ADR-0019](../spec/adr/0019-in-place-update-and-static-ownership.md)** [7]: updating in place, what a failure leaves behind, and the spelling (`var` or `inout`).
12. **The meanings still open** [8]: integer `/` (truncate, or an error with named functions); reading an absent key; whether a failure needs a declared type; inference of an empty collection typed by a later use; what a panic inside a law means and whether generated integers reach their limits; whether indexes into text count bytes or code points; whether `Int` is a 64-bit or a mathematical integer. `spec/cases` proposes an answer for most.
13. **Syntax** [9]: which of `let`, shadowing, `try` marks in stored text, a required return type, `x.f(a)` and the comment lexeme are decided now and which wait for the census. The grammar is frozen until then; `//` as a comment is closed either way.
14. **The prelude**: small or about eighty names; whether it becomes one data file from which the specification, the skill and the checker tables are generated.

## D. Scope and the way of working

15. **Scope** [12]: the host stays parked, and how this project relates to a separate hub of tools; whether the design for the cost of reading (a contract card per definition, an interface hash, "unchanged" answers) enters the plan now, since it is where the second pillar could be met in large programs and stage 1 as drawn leaves it out.
16. **How records are accepted** [11]: one by one, or ADR-0001 to ADR-0007 taken as working assumptions until stage 2. What "accepted" looks like in the repository.
17. **How the work runs**: the layout for code and tests; whether the four checks run in continuous integration; what a session may commit and push without asking; the terms of the conformance corpus [13].
18. **The first two weeks.** A reviewer wrote a plan of fourteen tasks, with what each produces and how it is checked, in `docs/review/_records/round-5/work/J4/PLAN.md`. Items 5 to 7 and 12 decide how much of it can start.

## Where the discussion stands

The creator has answered the agenda once. These answers are his; they are written into the specification, the records and the census protocol in one pass when the items still open are closed.

| Item | Answer |
|---|---|
| 1 | Settled. The second pillar is read as two numbers: tokens generated (reasoning and output) per solved task, and cost under a price list with raw tokens next to it. Parity is expected on small tasks; the saving is looked for on programs of several hundred lines |
| 2 | Settled: what leads is the cost of the correction loop. Fewer input tokens between iterations, focused context, failures that are fast and cheap. Well-built error output and a syntax that is cheap to read come first; performance comes later. Measured as what is added to the context per iteration and the number of iterations |
| 3 | Settled. 1.25 is an aspiration. Measurements are loose at first: iterating on the language will answer more than further analysis |
| 4 | Settled as proposed: three months without a favourable measurement on some pillar, or two reviews of the foundations each followed by a failed gate; stopping the notation starts the fallback |
| 5 | Settled. The census does not stop the project for failing to be a fifth cheaper. Loose on small tasks, predict for large ones; a gain everywhere is an aspiration |
| 6 | Settled. One frontier model first: Opus 5.5 at high effort, or Fable 5.2 at normal. More models and effort levels once results are favourable. Today's frontier is next year's floor |
| 7 | Settled. Problems from outside the project. Coarse tests first, for a clear indication; an extensive phase once there is a considerable implementation |
| 8 | Settled: several yardsticks, namely a language that is easy to write, a hard one, the two most popular that are neither, and C as the reference for speed. Start with two: Python, and Rust as the language a developer would otherwise ask the agent to write |
| 9 | Being refined. The creator rejects a fallback in which the model writes Rust and TRAMA is a layer over it: the language must not be tied to one target (see below) |
| 10 | Settled. Whatever fits frontier models best, not what the creator already knows; he will learn it if needed |
| 11 | Settled: `inout`, on the receiver only |
| 12 | Settled as proposed: integer `/` an error with named functions; an absent key panics, with `get_or` and `counts`; failures as inferred tags; a panic in a law is a third outcome; text indexed by Unicode scalar values with a fast path for ASCII; `Int` is a checked 64-bit integer |
| 13 | Settled: `let` and `var`; a return type required on named definitions; `try` out of stored text; `x.f(a)` accepted as a call; the comment lexeme decided by counting in the first runs. Single-letter keywords (`L`, `V`, `C`) were raised and measured: they save nothing, since the same function is 50 tokens with either spelling in two tokenizers and 45 in a third |
| 14 | Settled: a large prelude in one data file |
| 15 | Settled: a short study of the cost of reading now, in parallel with the first two weeks; the building later |
| 16 | Settled: three statuses (accepted, working assumption, proposed) |
| 17 | Settled: a Rust workspace, the checks in continuous integration, sessions push to branches, Apache-2.0 |
| 18 | Settled |

**What TRAMA is, in the creator's words.** A language that lives in a repository as its source of truth, optimised for an AI to read and write, with no engine of its own: a command turns it into packaged, compiled, working code in another language, which the developer chooses. Rust is one such output and not part of what the language is. The aim is to bring the input an agent needs down to the least that is precise and readable, because that is where quality, speed and a clean context come from. Three things follow that the texts do not yet say: the language is specified without reference to any target and a first target is only the first; a program needs a way to use what exists in a target's ecosystem; and the test that matters is at the scale of a repository, not of a function.

**Raised by the creator and agreed: a code-first tool surface.** The language should come with a minimal package for moving around and editing programs, in the manner of a Code Mode: the model writes a short piece of code that finds, reads and changes definitions, in place of reading files to learn where to write. The four tools of TRAMA-03 (`trama_find`, `trama_view`, `trama_put`, `trama_run`) and the contract card raised in review are the nearest things already written; both were placed after the first stage, and this direction would bring them forward.

## What does not wait for any of this

A parser that builds a tree, the pass over names with tests, the prelude as data, and the detectors of forms that parse and mean something else ([docs/eval/census](eval/census/README.md)).
