### J1
## Your lens: language design and semantics

You review as someone who designs type systems and languages. Questions to answer: Is the core language coherent and complete enough to implement stage 1 without inventing semantics on the way? Where is it ambiguous, unsound or silently underspecified (type inference with effect rows and no user-defined interfaces, value semantics and reuse, failures as effects with formatter-placed `try`, names and resolution, the structural hash, laws and generators, plans and their classes, holes)? Does the grammar really parse in one pass as claimed, and do the examples agree with it? Which constructs will models get wrong? Is anything here a worse version of something another language already solved?

Reading list: spec/TRAMA-01-Grammar.md, spec/TRAMA-02-Semantics.md, spec/examples/ (all four files), .agents/skills/trama-syntax/SKILL.md, spec/adr/0001 to 0006, spec/adr/0011, spec/adr/0014, tools/check_examples.py (skim), docs/research/annexes/C-Performance-without-low-level-authoring.md (§1, §2 and §8).

### J2
## Your lens: the agent's experience and the token economics

You review as someone who builds tools for coding agents and measures them. Questions to answer: Would a frontier model really solve tasks at a lower total cost with these five tools and these answers than with Python or TypeScript and its usual tools? Walk through three realistic sessions call by call (write a function with a law; change a signature that has callers; a script over three external tools that fails half-way) and count the turns and the tokens the design implies; say where it wastes them. Are the tool definitions, the server instructions and the syntax reference what a model needs, in the right order? Are the token measurements sound, and do the conclusions follow from them? Which of the second-round proposals (ADR-0010, 0012, 0013, 0015) earn their cost, and which add answer length or failure modes for little? What is missing that today's best agent tools already do?

Reading list: spec/TRAMA-03-MCP-Surface.md, spec/mcp/tools.json, spec/mcp/server-instructions.txt, .agents/skills/trama-syntax/SKILL.md, spec/adr/0003, 0007, 0010, 0012, 0013, 0015, docs/research/annexes/D-NERD-and-token-measurements.md, docs/research/data/tokens/RESULTS.md, docs/eval/README.md, docs/research/annexes/G-Edits-context-and-code-actions.md (§9 and whatever it points you to).

### J3
## Your lens: security, effects and external tools

You review as a security engineer who has to sign off on agents running scripts against real systems. Questions to answer: State the threat model the documents imply and say what is missing from it. Do inferred effect rows, tools pinned by a hash of their interface, curated signatures, approval before the first instruction, and the proposed provenance labels and flow policy (ADR-0009) actually stop the attacks that have happened, or do they move them? Attack the design: write concrete scripts or tool results that get private data out, cause a write the user did not want, or get an approval under false pretences, and say what the specification does about each. Is the approval flow over MCP correct against the current protocol revision, and is the sealed state enough? What does the catalogue have to be for any of this to hold, and is that realistic? What would a red team try first?

Reading list: spec/TRAMA-02-Semantics.md (§4 and §5), spec/TRAMA-03-MCP-Surface.md (§3.4 and §5), spec/adr/0005, 0007, 0009, 0013, 0014, docs/research/annexes/B-Code-Mode-MCP-and-sandboxed-execution.md (§3 to §7), docs/research/annexes/E-Untrusted-data-and-information-flow.md (§4 to §6, and §2 as needed).

### J4
## Your lens: implementation strategy, staging and evaluation

You review as the engineer who would have to build this with coding agents and prove that it works. Questions to answer: Is the staging right, and what is the smallest thing that can be built and measured first? ADR-0008 is open: research and recommend the implementation language and architecture for THIS project (an agent-written toolchain with a deterministic reference executor, an MCP server, later a native path and WebAssembly components), applying the creator's rule above with particular care: do not pick what is familiar. Is the evaluation plan able to falsify the project's thesis cheaply and early, and is it statistically sound? Which decisions carry the most implementation risk (type and effect inference, the store and structural hash, laws, plans, the journal)? What is over-specified for stage 0 and what is dangerously under-specified? Is the scope of sixteen ADRs right for one person, and what should be cut?

Reading list: spec/adr/0008, 0001, 0004, 0006, 0013, 0014, 0016, docs/eval/README.md, tools/ (all four files, skim), docs/research/annexes/C-Performance-without-low-level-authoring.md (§5 to §8), docs/research/annexes/H-Static-cost-targets-and-bootstrapping.md (§3 to §6), docs/research/annexes/A-Languages-for-agents.md (§1 and §6).

### DA
## Your role: devil's advocate

You are not a neutral judge. Your job is to make the strongest honest case that TRAMA should not be built, or that it will fail at its goal, and then to say what would have to be true for you to be wrong. Attack the thesis itself, not the typos. Lines of attack to research and develop (choose the ones that are strongest, and add your own): models are trained on existing languages and get better at them every release, so any new language starts behind and falls further behind; the measured token advantage of the notation is small and the process cost of unfamiliarity is large; the nearest project (Zero) changed its authoring model four times and its own measurements cut against lookup tools; existing ecosystems already deliver most of the benefit (typed Python or TypeScript in a Code Mode, with property tests and a policy engine); the safety story depends on a curated catalogue nobody will maintain; one person cannot build a language, a toolchain, a store, an MCP server, a native back end and an evaluation; universality needs adoption that a solo project will not get. Use evidence: sources with URLs, and the project's own annexes against it.

Then do the constructive half, which matters as much: (1) the smallest version of the idea that survives your attack, and what it would have to drop; (2) the cheapest experiment that could kill the thesis in a week, with its pass and fail criteria; (3) for each of your main objections, the change to the project that would answer it.

In the report, use the same sections as the other reviewers; in **Findings**, each finding is an objection with its evidence and the change that would answer it.

Reading list: README.md, spec/TRAMA-00-Principles-and-Scope.md, docs/research/01-Origin.md, docs/research/02-Second-round.md, docs/research/annexes/A-Languages-for-agents.md (§1, §3, §4.4, §6), docs/research/annexes/D-NERD-and-token-measurements.md, docs/research/annexes/H-Static-cost-targets-and-bootstrapping.md (§4, §5, §6.6), docs/eval/README.md, spec/adr/0002, 0007, 0008, 0015, 0016, and anything else you need.
