## 1. Verdict

ADR-0018 is a hedge: it adds a second front end, a printer per surface and a normative core encoding, withdraws none of the other seventeen ADRs, and puts the only decision about the notation after a test on the task family where the project itself predicts no gain. Stage 1a as written is thirteen deliverables and an estimated five to seven months for one person before any number can stop anything, while two model vendors and one platform already ship the script use case in languages models know. The part worth testing is the guarded run (manifest before the run, held writes, kept bindings), and four weeks without a core can test it.

`Ready to implement stage 1: no`

## 2. Scores

- Soundness of the core design: **4**, the core everything is defined on is unwritten, and ADR-0018 contradicts itself about its arithmetic.
- Fit to the goal: **3**, the project's own numbers put the notation level with Python on tokens and behind on familiarity.
- Quality of the evidence: **6**, careful, tagged reading; zero trajectories; misses OpenAI's programmatic tool calling and LACUNA.
- Feasibility for one person directing agents: **2**, 143 numbered decisions, and a benchmark to author before the first comparison.
- Clarity and internal consistency: **5**, README, decision rule and ADRs disagree on "beat" and on indentation.
- Novelty that matters: **4**, held writes made exact by purity is the one combination I did not find shipped.

## 3. Findings

**F1, blocker, TRAMA-00 "Stages" 1a; docs/eval "Size and budget".** Too large to test. Before step 3, the first A-against-B number, someone builds: (1) the core term language and its encoding; (2) a bidirectional checker with effect rows and failure types; (3) an evaluator with per-element steps; (4) three hashes; (5) a prelude; (6) surface A with its reject list, lowering, printer and diagnostics; (7) surface B with formatter and printer; (8) an MCP host: `trama_run`, kept bindings, policy, approval, redaction, bounds; (9) typed stubs and a hand catalogue; (10) a recorded, resettable tool world; (11) a four-arm, three-vendor harness with its analysis; (12) at least 100 tasks in 20 families, a reference solution per arm; (13) two tuned reference texts. Estimate: 25–35 thousand lines plus the benchmark; first A/B number not before month 3 (the parse-only checker alone is 859 lines). *Change:* replace stage 1a with §4.1. *Rejected:* 1a without surface B; items 1–5 and 8–12 remain. *Would change my mind:* a two-week spike giving a checker and evaluator that pass every spec example in under 5,000 lines. Confidence: medium.

**F2, blocker, ADR-0018 decisions 5–6; docs/eval "The decision rule"; README.** The comparison cannot decide. It runs on scripts, where docs/eval expects only "not worse"; routes (b) to (d) concern definitions and laws, built later. The rule continues on a point estimate at or below 1.0, so equal arms continue about half the time, more after the permitted rerun, while README and TRAMA-00 say the notation must beat the control. No outcome stops core and host: a control that loses to shipped Code Mode means "fix the host". *Change:* decide on the family where a win is predicted, on the measure "passes its own laws, fails hidden vectors"; require an interval below 1.0 there; give the host a stop rule. *Rejected:* non-inferiority on scripts as the gate. *Would change my mind:* a power analysis showing the script run can detect route (a). Confidence: high.

**F3, blocker, ADR-0018 context bullet 4 against decisions 1 and 3; TRAMA-02 §3; ADR-0002.** The control arm is undefined. Decision 1 gives the core TRAMA-02's meanings (checked 64-bit integers, `/` truncating, `%` by dividend, insertion-ordered sets); the context says a subset cannot make overflow a panic. So `(a + b) // 2`, `2 ** 64`, integer `x / y`, `xs[-1]` and iterating a set in surface A either keep Python's meaning (two arithmetics in one core, and the comparison no longer isolates notation) or take the core's (the silent dialect the ADR rejects with "refuses, it does not reinterpret"). Refusing `xs.append(x)` removes the most habitual line of model-written Python; ADR-0002 rejects significant indentation, and surface A is Python. Surface B is frozen pending a census; A's reject list is not: free parameters on the rival. *Change:* the control is unmodified Python-subset semantics on an existing interpreter with ambient access removed, its reject list frozen before run one. *Rejected:* core meanings under Python syntax. *Would change my mind:* census data showing models absorb the reject list in one repair round. Confidence: high.

**F4, major, annex B §2; prior work in ADR-0018 and ADR-0009.** The script use case ships, and the survey is behind.
- Anthropic's documentation marks programmatic tool calling stable on four platforms: Python in a persistent container, with 20–40% token savings reported on production requests carrying 10–49 tools (https://platform.claude.com/docs/en/agents-and-tools/tool-use/programmatic-tool-calling).
- OpenAI hosts a V8 runtime for model-written JavaScript; MCP tools are callable from it and an approval policy can pause the program (https://developers.openai.com/api/docs/guides/tools-programmatic-tool-calling). Annex B omits it.
- Monty's documentation index now lists a type checker, snapshot serialisation and Rust, npm and Python packages (https://docsearch.algolia.com/mcp/docs/repo/pydantic/monty).
- LACUNA type-checks each generated action before it runs, rejects it whole, limits tools and data flow, and reports parity with a baseline on τ²-bench (https://arxiv.org/abs/2605.28617). It is absent, and weakens ADR-0009's "no surveyed system".

*Change:* add them; restate the claim as what is left: manifest before the run, held writes and provenance, identical across vendors. Confidence: high.

**F5, major, second-round §6; ADR-0016 decision 9.** "Universal" is bought at the protocol, not the notation. MCP and AGENTS.md sit in a foundation whose platinum members include Anthropic, OpenAI, Google and Microsoft, both donated by vendors (https://www.linuxfoundation.org/press/linux-foundation-announces-the-formation-of-the-agentic-ai-foundation). A third-party language enters only as an MCP tool taking code as a string, where a Python subset is as universal at zero reference tokens. Annex A is the record: Zero changed authoring model four times in seven months; no surveyed language shows an end-to-end win; what spread used Python and JavaScript. What vendors have not unified is policy: different languages, different approval semantics. The plausible adopter is a host operator wanting one policy across vendors. *Change:* restate the universal claim as one manifest and approval semantics across vendors. *Would change my mind:* one host operator committing to deploy a new notation. Confidence: medium.

**F6, major, ADR-0009 decision 1; ADR-0008 question 3; second-round §9.** Held writes, the strongest idea, are under-specified and mis-scheduled. This parses inside a loop: `issue = github.create_issue(repo, item)`; `if issue.number % 2 == 0 { github.link(issue.number, parent) }`; `slack.post("#triage", "Filed " + issue.url)`. Later writes and a branch depend on the result of a held write. The ADR covers only a read that depends on a write, so the approval cannot show exact calls and phases grow with the list. Nothing says what happens when an approved write then fails. Phases need a journal or saved frames, which ADR-0008 defers and §9 places after stage 2; held writes are in 1b. *Change:* §4.2; on failure stop and report the executed prefix; schedule the journal with held writes. Confidence: high.

**F7, major, docs/eval "Arms", "Method".** One person cannot run this evaluation as written: tasks must come from someone who has not read the grammar, and "Code Mode as shipped" is Python at one vendor and JavaScript at another, so that arm is confounded with vendor. *Change:* take tasks and tool world from AgentDojo (annex E); compare each vendor with its own shipped mode. *Rejected:* authoring 100 tasks. Confidence: medium.

**F8, minor, TRAMA-01 comments; census probes.** `half = total // 2` parses and means `half = total` (run in scratch); no probe contains `//`. *Change:* a diagnostic for `//` after an operand, or another comment lexeme. Confidence: high.

## 4. Improvements the project has not considered

**4.1 Invert ADR-0018 for four weeks: TRAMA's notation over Python, not Python over a new core.**
- *Contains.* (a) One MCP tool, `run`, over Monty: ten AgentDojo tools as host functions; manifest = the tool names a script references, with constant targets; static policy; held writes; kept bindings; text answers. (b) Surface B as the existing parser, a name pass and a lowering to the same subset; laws lowered to generated property tests run on save. (c) Arms: each vendor's shipped programmatic calling; guarded Python; guarded TRAMA. (d) Tasks: AgentDojo with its injections; 40 LiveCodeBench definition tasks with hidden vectors.
- *Pre-registered.* Q1, guarded Python against shipped: success within 5 points, cost at most 1.15×, successful injections cut by three quarters, at most one approval per writing task. Q2, the project's stop rule on scripts. Q3, definitions: TRAMA cuts "passes own laws, fails hidden vectors" by a third at no higher cost for two vendors.
- *Reads.* Q3 yes: the language is justified where it claims, and a core is built for definitions. Q1 yes, Q3 no: the project becomes a vendor-neutral guarded run over a Python subset; threat model, ADR-0009 decisions 1–2, ADR-0013 decisions 1–2, text answers, census and decision rule carry over. All no: stop.
- *Leaves out.* Core, checker, evaluator, hashes, formatter, store, `find`/`view`/`put`, pins, static labels, plans, sealed approvals, the 270-million-token run.
- *Bias.* Surface B gets type errors second-hand; report those turns separately.
- *Rejected:* building the core first. *Would change my mind:* Monty unable to hold writes or resume.
- Nearest prior work: Monty; CaMeL's AgentDojo evaluation.

**4.2 Receipts for held writes.** The result of a held write is a typed placeholder; dependent writes are shown as templates over it, in one approval; a branch on a placeholder ends the phase. Nearest: Terraform's "known after apply".

**4.3 Laws without notation.** In the Python arm a law is a plain annotated function returning `bool`, generators derived from annotations; this separates route (d) from tooling. Nearest: Hypothesis `from_type`.

## 5. What to cut or postpone

Unnecessary until §4.1 reports: ADR-0008 entirely; ADR-0001, 0003, 0004, 0007 beyond `run`, 0010–0012, 0014, 0016, 0017; ADR-0018 decisions 1, 2 and 7; ADR-0009 decisions 3–10; TRAMA-02 §1 and §7–§9; TRAMA-03 except §3.4. Keep: ADR-0002, the manifest of ADR-0005, law syntax, ADR-0015's census, TRAMA-04 §7.

## 6. Choices you questioned

1. **A new typed core as the foundation.** Habit: the ADR itself calls it ordinary compiler design. Starting today: an existing interpreter, until a measurement asks for meanings it cannot give.
2. **Deciding on scripts first.** Convenience: scripts need less built. By fit, test first where the hypothesis predicts an effect: definitions with laws.
3. **"Universal" through a language.** Inherited from the brief, not chosen. By fit: portable policy and approvals over the languages vendors already run.

## 7. Not checked

Monty beyond a documentation index dated July 2026; TACIT and LACUNA beyond abstracts; OpenAI's release status; Google's offering; whether AgentDojo's tools fit Monty host functions; my line and month estimates; annexes C to H, TRAMA-01 and TRAMA-03 in full.
