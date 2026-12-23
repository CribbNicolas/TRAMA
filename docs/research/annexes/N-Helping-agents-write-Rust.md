# Research N — What would help an agent that writes Rust

The question of the creator after [T-029](../../tasks/T-029-changes-to-programs.md): was TRAMA aimed at the wrong thing, and does a framework or a helper over Rust make sense instead? Claims are **VERIFIED** (source read, URL given), **MEASURED** (by a script here) or **INFERRED**. Papers are preprints unless said.

## 1. What our own measurements say together

- Reading and writing another syntax does not pay: Hebra costs 1.31 times Python on changes, and no error is avoided ([result](../../eval/runs/change-opus/RESULT.md)).
- MEASURED: Rust from nothing cost Opus 5.5 1.31 times the output of Python on small tasks (1.05 to 1.63), all right in both ([run](../../eval/runs/combined/RESULT.md)).

## 2. Rust as the language an agent writes

- VERIFIED ([2607.22807](https://arxiv.org/pdf/2607.22807), tables 2 and 5): 100 problems, five models with tools. Output over Python in Rust: 1.36 for GPT-5.5, 1.16 for Sonnet 4.6, 1.57 for GLM-5.2, with little change in accuracy. The unfamiliar language of the four, OCaml, costs 1.28 to 1.69.
- VERIFIED ([Tech Scoop](https://techscoop.substack.com/p/github-used-ai-agents-to-rewrite), a secondary source): the port of Copilot's runtime, over 800,000 lines of Rust. Ownership, borrow and lifetime errors were a small part of 8,678 compile errors; names, methods, types and traits led. Every defect that reached the main branch had compiled; thin end-to-end tests were blamed.
- VERIFIED ([2602.22764](https://arxiv.org/pdf/2602.22764v1), older models, ICSE 2026): in 500 Rust issues, 43.7% of compile errors come from the structure of the repository and 32.6% from types and traits.
- So Rust is not the cheapest to write; it is what is bought with a sixth to a third more output: speed, no runtime, and a strict compiler (INFERRED).

## 3. Where agents fail in Rust today

MEASURED, `node tools/studies/rust/loop.mjs DIR`, over the subset `multilingual_2026_07` of [nebius/SWE-rebench-leaderboard-trajectories](https://huggingface.co/datasets/nebius/SWE-rebench-leaderboard-trajectories) (CC BY 4.0): 111 real issues, 25 in Rust, 16 agents, five runs each. **An exploration: no expectation was written before it.** Five configurations of the frontier (Opus 5, Fable 5, Claude Code with Fable 5, GPT-5.6 Sol, Codex), 625 runs in Rust:

- 232 are not resolved. **None ends on a check that does not compile**; 175 (75%) end on a clean one, 16 on a failing test, 41 on something the script does not tell.
- 0.27 checks per run do not compile, of 9.9.
- Checks are 17% to 28% of the calls in Rust, and 7% to 29% of the characters the tools return.
- Rust is resolved about as often as the other languages (61% to 68%, against 48% to 78%). In Claude Code the median cost is $3.11 in Rust and $2.31 in Python, on different tasks.
- Read by hand, the last messages of 18 failed runs of Opus 5 and Claude Code: nearly all report the bug reproduced, the fix confirmed and the tests passing. Two stopped while a full test run was still going.

**What this cannot say yet.** Whether the hidden tests failed because something that worked was broken, because part of the request was missed, or because they ask for what the issue does not say. Three tasks are resolved by none of the five, which smells of the last. That split decides whether section 6 is worth building.

## 4. What lowers an agent's cost, measured by others

| Lever | Effect | Source, VERIFIED |
|---|---|---|
| Lookup through a language server | +6% tokens with Opus 4.8, +118% with Sonnet 4.6, -26% with Haiku 4.5; same success | [2608.13568](https://arxiv.org/html/2608.13568v1), small |
| Retrieval that knows the structure | Cost up or down with the setting, up to +28% | [2609.30725](https://arxiv.org/pdf/2609.30725), ICLR 2027 |
| Structural index | Cost even; resolved 50.4% against 41.9% with Opus 4.7 | [2606.22417](https://arxiv.org/html/2606.22417), part read through a summary |
| Seven principles in the prompt: reuse what was read, one script, no test run twice | Up to -41%, sure in five of eight settings; -14% in Claude Code | 2609.30725 |
| Harness rules: stable cache, digest of test output, an edit sent with its check | -51% with Opus 5.5 on twelve turns | [2612.11850](https://arxiv.org/pdf/2612.11850), the product's authors |
| Compiler feedback while writing | Rust that does not compile from 20.7% to 13.1% | [2607.13921](https://arxiv.org/pdf/2607.13921v1) |

**Reading less by itself is not cheaper.** [Annex K](K-The-ceiling-of-reading-less.md) gave a ceiling of about 90%; those who built such tools got far from it, because what is saved per call comes back as more calls. Fewer turns is what pays.

## 5. Who is already there

- **Helpers for Rust over MCP**: [cargo-mcp](https://github.com/antonillos/cargo-mcp) (short Cargo output, about 40 tools), [rust-mcp](https://github.com/manchuwook/rust-mcp) (rust-analyzer, 22 tools), and several more. None publishes a measurement; the two read have no stars.
- **[Symposium](https://github.com/symposium-dev/symposium)**, begun by Niko Matsakis and in the Rust Foundation's Innovation Lab: installs skills, hooks and MCP servers according to the crates a project uses. A way to distribute, more than a rival.
- **[Topcoat](https://tokio.rs/blog/2026-09-24-topcoat-server-applications)**, of the Tokio team: a full web framework whose case is that conventions let a model work faster and with fewer errors. No measurement.
- **[ferry](https://github.com/patwrall/ferry)**: warm builds for many agents at once.
- **[BehaviorDiff](https://github.com/NewBot62/BehaviorDiff)**: runs the old and the new version of each function on the same inputs and shows what changed. TypeScript, JavaScript and Python by function; Rust only as a whole program. Two days of commits, no stars.
- Not found: a Rust tool that shows, function by function, what a change altered in behaviour. One search each; absence is INFERRED.

## 6. What it suggests: from how it is written to what it does

The foundation that looks wrong is the place of the gain. TRAMA put it in the text and in errors a checker can see. Today's models write known languages well, their code compiles, their own tests pass, and what is wrong is **what the program does**. Nobody shows them that.

**The idea**: ordinary Rust, no new syntax. TRAMA becomes the record of what a program must do and a report of what a change did to it.

1. **Report.** After a change, each reachable function is run in its old and new version on the same inputs: "these 3 changed, with an example of each; 41 did not". Compiling, affected tests and report come in one answer, so that three or four turns become one.
2. **Agreement.** The request becomes a few examples and laws, written in Rust before the code, each marked as asked for or assumed. What changed and nobody asked for, and what was asked for and did not change, are named.
3. **Shape.** A few conventions, checked: logic in pure functions, the outside world through parameters. It is what makes 1 possible, and it is what is left of a framework.

From TRAMA stay the laws, the visible effects, the same result from the same inputs, answers built for a model, and review by a person of behaviour and not of lines. The syntax, the parser and the translation go.

**What could sink it**: the failures may be requests not understood, which the report shows only if somebody looks at it well; real Rust has state, traits and types whose inputs cannot be generated; building two versions takes time; the models may do this by themselves soon.

## 7. The first test, with no model called to write code

Take the unresolved runs of section 3, find which hidden tests fail and why, and class each failure: (a) something that worked broke; (b) part of the request missing or wrong, visible in an example of behaviour; (c) the tests ask for what the issue does not say; (d) other. Proposed rule, to be agreed before: go on if (a) and (b) that a report would have shown are at least a third of the failures that are not (c).

Done: [T-030](../../tasks/T-030-what-a-report-would-show.md), and after it [T-031](../../tasks/T-031-the-case-nobody-thought-of.md).

## Not verified

GitHub's own account of its port; the token claims of [2603.27277](https://arxiv.org/pdf/2603.27277), not read; whether the repositories of section 5 work.
