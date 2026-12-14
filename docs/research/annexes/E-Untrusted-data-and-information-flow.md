# Research E — Untrusted data in tool-calling code: information flow by design

Date: 2026-12-14. Target: TRAMA, a general-purpose, performance-oriented language whose primary author is an AI agent.
Claims are tagged **VERIFIED** (primary source fetched this session, URL given) or **INFERRED** (reasoning / secondary sources / prior knowledge).

Scope: the gap ADR-0005 leaves open (malicious content inside a tool result) and whether provenance labels inferred like effects can close part of it; ADR-0009 records that proposal. Annex B covers tool poisoning, pinning and MCP. A tag line under a heading covers the bullets below it. Pages were read through an automated reader, long papers in part; "abstract-level" means only the abstract page was read. **Check a number at its source before it enters an ADR.**

---

## 1. The problem

### 1.1 Indirect injection, the lethal trifecta, the Rule of Two

VERIFIED — https://arxiv.org/abs/2302.12173 (abstract-level), https://simonwillison.net/2025/Jun/16/the-lethal-trifecta/ , https://ai.meta.com/blog/practical-ai-agent-security/

- Greshake et al. (2023): in **indirect prompt injection** the attacker plants text in data an application will retrieve and never addresses the model; the retrieved text then steers which APIs are called and how. Shown on Bing Chat and code completion.
- Willison (2025), the **lethal trifecta**: private data, untrusted content, and a way to communicate externally. An agent holding all three can be made to send the first through the third.
- Meta's **Agents Rule of Two** (2025): per session, at most two of untrustworthy input, sensitive data or systems, and state change or external communication; all three need a fresh context or human supervision. Meta notes that users may confirm warnings blindly.

### 1.2 Incidents

| Case | What happened | Source |
|---|---|---|
| GitHub MCP, May 2025 | An issue on a public repository made an agent, asked to review open issues, copy data from the user's private repositories into a public pull request. Nothing was compromised | VERIFIED — https://invariantlabs.ai/blog/mcp-github-vulnerability |
| Supabase MCP, July 2025 | A support ticket addressed to the developer's coding agent made it read a secrets table and write the rows into the ticket thread | VERIFIED — https://generalanalysis.com/blog/supabase-mcp-blog |
| EchoLeak, CVE-2025-32711 | One email exfiltrated data from Microsoft 365 Copilot with no click, through Markdown links and auto-fetched images | VERIFIED (abstract-level) — https://arxiv.org/abs/2509.10540 |

INFERRED: all three pass ADR-0005's pin. The harm is a **flow**; an effect row lists its two ends, not the path. In the first two the destination was the user's choice and the leak travelled as *content*; in the third it was a URL built from data.

### 1.3 Benchmarks

VERIFIED — https://arxiv.org/html/2406.13352v3 , https://arxiv.org/html/2602.03117v3 , https://arxiv.org/html/2606.15057v3 (first 100,000 characters of each)

- **AgentDojo** (2024): 97 user tasks, 629 security cases. Undefended (Table 3): GPT-4o 69.0 % benign utility and 47.7 % targeted attack success; Claude 3.5 Sonnet 78.2 % and 33.9 %.
- **AgentDyn** (2026): 60 tasks, 560 injection cases. Every task needs a plan that depends on tool output (6 of AgentDojo's 97 do, by the authors' count) and includes a benign instruction in third-party content that must be followed.
- **AutoDojo** (2026) generates injections adaptively. Undefended on GPT-4o-mini, tasks that leave the action itself to external content are attacked with 87.5 % success, against 43.3 % and 63.9 % for the two more specified classes: once the user delegates the action, an injection need not look like an instruction.

---

## 2. Defences by design

### 2.1 The Dual LLM pattern

VERIFIED — https://simonwillison.net/2023/Apr/25/dual-llm-pattern/

A **privileged** model plans and calls tools and never reads untrusted content; a **quarantined** model reads it, has no tools and is assumed compromised; a **controller**, ordinary code, keeps quarantined outputs under names (`$VAR1`) and passes only the names. One exception: a classification into fixed categories that code can validate. Willison calls the design complex and worse to use.

### 2.2 CaMeL

VERIFIED — https://arxiv.org/abs/2503.18813 , https://arxiv.org/html/2503.18813v2 (first 200,000 characters), https://github.com/google-research/camel-prompt-injection

- **Flaw found in Dual LLM (§2).** Isolating the planner protects control flow only: a compromised quarantined model still chooses *arguments*, such as the address it extracts.
- **Threat model (§3).** The user's prompt is trusted; the adversary controls what tools return. Attacks that only change text shown to the user are out of scope.
- **Two models (§5.1).** The P-LLM sees the request and tool signatures, writes a program in a Python subset and never sees a tool result. The Q-LLM has no tools and parses untrusted text into a schema plus a boolean `have_enough_information`; it may not say what was missing, which would be a channel to the planner.
- **Interpreter (§5.4, app. H.1).** Custom, over Python's `ast`; no imports, `while`, `def`, `lambda` or `try`. An exception triggers up to ten regenerations; its message is redacted when it depends on untrusted data.
- **Capabilities (§5.3).** Each value carries its **sources** (user literal, interpreter, a tool, optionally an inner source such as an email's sender) and its **allowed readers**; tools may attach them. A derived value takes the union over its dependency graph.
- **Policies (§5.2, app. E).** A Python function per tool sees the arguments with their capabilities and allows or denies before each call. In the evaluation a transfer's recipient must come from the user; an email's recipients must come from the user *and* its content be readable by them. In deployment a denial becomes a confirmation request.
- **Control flow (§5.4, §7).** In STRICT mode the test of an `if` and the iterable of a `for` become dependencies of everything assigned in the block. Side channels listed: counting calls made under a private condition, a conditional exception (one bit), timing. §6.4 shows a plan that lets data pick the tool.
- **Results.** Abstract: 77 % of AgentDojo tasks against 84 % undefended. Appendix, benign utility native → CaMeL: o3 high 84.5 → 77.3; Claude 4 Sonnet 86.6 → 74.2; o4-mini high 79.4 → 76.3; Gemini 2.5 Pro 73.2 → 41.2. Successful attacks under CaMeL: 0 or 1 for the Gemini and OpenAI models, 11 for Claude 4 Sonnet, all in travel and outside the threat model by the authors' account. Median tokens about 2.7–2.8 times native tool calling.
- **Limits the authors state.** Tasks whose actions are described in the data cannot be planned; policies must be written and maintained; third-party tools must supply capabilities; confirmations tire users; no rollback; exceptions leak, and a language with explicit error handling is suggested; formal verification is future work (§10). The repository is an unmaintained research artifact.

### 2.3 FIDES and its adoption

VERIFIED — https://arxiv.org/html/2505.23643v2 (first 100,000 characters), https://learn.microsoft.com/en-us/agent-framework/agents/security , https://commandline.microsoft.com/information-flow-control-moving-toward-secure-autonomous-agents/ , https://pkg.go.dev/github.com/github/github-mcp-server/pkg/ifc , https://blog.modelcontextprotocol.io/posts/2026-03-16-tool-annotations/

- **Model (§4).** Costa et al. (2025) label data for integrity and confidentiality. The planner's context has one label, the join of everything in it: one untrusted result taints the conversation. Before each call, a consequential action needs trusted integrity, and an argument may go only to a channel whose readers may see it.
- **Primitives (§5).** A result more restricted than the context is kept in a **variable** the planner sees by name; `inspect` reveals it and raises the context label; a quarantined `query_llm` returns output constrained to a type. Types are ordered by capacity, so a policy may accept a boolean from untrusted input as one bit of influence.
- **Results (§6–7, GPT-4o).** Tasks where the planner must see results to choose actions: 5 % of AgentDojo's workspace suite, 10 % of travel, 43.8 % of banking, 42.9 % of Slack. Under policy checks no injection succeeds once misjudged cases are removed. Benign utility on workspace and banking: basic planner 75.0 and 98.8; under policies 37.0 and 37.5; FIDES under policies 59.0 and 52.5.
- **Limits stated.** Explicit flows only; labels are assumed given; the quarantined model can still be steered to a wrong answer.
- **Adoption.** Microsoft Agent Framework documents FIDES as experimental Python middleware: sinks declare `accepts_untrusted: False` or `max_allowed_confidentiality`, untrusted results are hidden as `var_<id>`, and a violation can become an approval bound to one invocation. Caveats on the page: taint lasts for the rest of a run, approvals do not expose the label reasoning, and FIDES is **not supported under the framework's code-execution providers**, where tools called from generated code bypass the middleware. A June 2026 Microsoft post carries labels in MCP `_meta`, with experimental support in GitHub Copilot CLI and the GitHub MCP server, whose Go package computes labels from run-time facts such as repository visibility.
- **MCP has no label standard**: the MCP blog lists draft proposals and says of annotations: "Hints inform decisions; contracts enforce them."

### 2.4 Patterns, privilege control, endorsement

| Work | Idea | Authors' numbers and caveats | Source |
|---|---|---|---|
| Design Patterns (Beurer-Kellner et al., 2025) | Action-selector, plan-then-execute, map-reduce, dual LLM, code-then-execute, context-minimisation. Once untrusted input is ingested it must be unable to trigger a consequential action | Ten case studies, no benchmark. The plan-based patterns still let data alter an email's content. General-purpose agents judged out of reach; confirmation tires reviewers | VERIFIED — https://arxiv.org/html/2506.08837v3 |
| Progent (Shi et al.) | `allow` / `forbid` rules per tool over argument values, written by a model from the task | AgentDojo attack success 39.9 → 1.0 % (GPT-4o). No provenance | VERIFIED — https://arxiv.org/html/2504.11703v3 |
| ROPE (2026) | From trusted input only, fix per task which origins each sensitive parameter accepts; verify at the call | Abstract-level | VERIFIED — https://arxiv.org/abs/2608.27496 |
| Prudentia (Kolluri et al., 2026) | On FIDES: the person **endorses data** once and later actions on it pass unprompted | See §5 | VERIFIED — https://arxiv.org/html/2602.11416v1 |
| Operationalizing CaMeL (Tallam, Miller, 2025) | Position paper: CaMeL trusts the user prompt, leaves side channels, pays for two models | No measurements | VERIFIED (abstract-level) — https://arxiv.org/abs/2505.22852 |

INFERRED: searches found no vendor adoption of CaMeL itself; §2.3 is the adoption found.

### 2.5 Typed and formal neighbours

VERIFIED — https://arxiv.org/html/2603.00991v2 , https://arxiv.org/html/2605.12863v3 , https://arxiv.org/html/2602.20064v2 , https://arxiv.org/html/2601.09923v3 (first 100,000 characters of each)

| System | Checked before running | Tracked | Reported |
|---|---|---|---|
| **TACIT** (Odersky et al., 2026) | Agent-written Scala 3, by capture checking | Authority and confidentiality; no integrity taint, by the authors' statement | 0.3–7.9 % of snippets retried |
| **ELBA** (Zhou, D'Antoni, Polikarpova, 2026) | Agent-written Haskell against typed scaffolding. An abstract `Trusted` type with a hidden constructor: 0 invented citations in 925, against 19 in 1,002 for a baseline | Flow labels (LIO), checked at run time | AgentDojo Slack under policies: 8–10 of 21 tasks against CaMeL's 4–6; 0.13 retries per run |
| **LLMbda** (Garby, Gordon, Sands, 2026) | Nothing: an untyped calculus with dynamic labels and an explicit `endorse` | Integrity and secrecy; generated code runs at the label of the conversation that wrote it | Noninterference (termination-insensitive, probabilistic) proved in Lean. AgentDojo banking: 2 of 1,296 attacked runs succeeded, on a task that pays whatever a file says |
| **NOVA** (Foerster et al., 2026) | A full branching plan for computer use | Control flow only | **Branch steering**: a fooled perception model selects which pre-written branch runs |

INFERRED: no surveyed system **infers integrity provenance statically** for agent-written code. TACIT is static without taint; the others track taint at run time. Not exhaustive.

---

## 3. Language-based information-flow control

### 3.1 Model and guarantee

VERIFIED — https://courses.cs.duke.edu/spring15/cps210/readings/ifc-denning76.pdf , https://www.cs.utexas.edu/~shmat/courses/cs380s/denning.pdf , https://www.cs.cornell.edu/andru/papers/jsac/sm-jsac03.pdf

- **Lattice (Denning, 1976).** Security classes, a may-flow relation and a join for results. An **explicit** flow copies a value; an **implicit** one arises when whether a statement runs depends on a condition. Classes bound at run time miss the branch not taken; Denning and Denning (1977) certify at compile time.
- **Noninterference** (Sabelfeld and Myers, 2003): runs that agree on public inputs look the same to the observer. Their survey lists the channels (implicit flows, termination, timing, probabilistic, resource exhaustion, power), the static **program-counter label** for the first, and **label creep**: labels that only rise until nothing is allowed.

### 3.2 Languages

| System | Enforcement and inference | Notes | Source |
|---|---|---|---|
| JFlow / Jif (Myers, 1999) | Static, with run-time labels where static is too strict. Labels of locals inferred; unlabelled parameters become label parameters | Declassification needs the owner's authority; **path labels** per exception; unchecked exceptions ruled out; timing and termination uncontrolled | VERIFIED — https://www.cs.cornell.edu/andru/papers/popl99/popl99.pdf |
| Flow Caml (Pottier, Simonet) | Static. **Full inference, no annotations**, called indispensable because the types are verbose | **Each exception in the effect row has its own level**; noninterference proved for terminating runs. A prototype | VERIFIED — https://cambium.inria.fr/~fpottier/publis/fpottier-simonet-toplas.pdf , https://cristal.inria.fr/~simonet/soft/flowcaml/ |
| LIO (Stefan et al., 2011) | Dynamic Haskell library: a monad carries a floating label and a clearance | `toLabeled` limits label creep; noninterference proved for a calculus, termination-insensitive | VERIFIED — https://www.scs.stanford.edu/~dm/home/papers/stefan:lio.pdf |
| Paragon (Broberg, van Delft, Sands) | Static, on Java; many policies inferred or defaulted | **Locks** opened and closed by code and tracked by the compiler give stateful declassification as a library | VERIFIED — https://www.cse.chalmers.se/research/group/paragon/publications/BDS13.pdf |

### 3.3 Taint tracking in practice

- **Perl taint mode**: outside input is tainted per scalar and may not reach a shell or modify files. Only sub-patterns of a regular-expression match clear it, and a careless pattern clears anything. A value chosen by the conditional operator on a tainted test is not tainted. VERIFIED — https://perldoc.perl.org/perlsec
- **Ruby** removed taint between 2.7 and 3.2: unusable in the ecosystem, since the common web interface did not taint its input, and costly to maintain. VERIFIED — https://bugs.ruby-lang.org/issues/16131
- **CodeQL** separates value-preserving flow from taint tracking; its graph has no node for an `if`. **Semgrep** rules name sources, sinks, sanitizers and propagators; taint is per variable and aliasing is not tracked. VERIFIED — https://codeql.github.com/docs/writing-codeql-queries/about-data-flow-analysis/ , https://docs.semgrep.dev/writing-rules/data-flow/taint-mode/overview , https://docs.semgrep.dev/writing-rules/data-flow/taint-mode/advanced
- INFERRED: the tools in wide use track explicit flows, accept unsoundness, and ask only for sources and sinks.

### 3.4 Declassification and endorsement

VERIFIED — https://www.cse.chalmers.se/~andrei/sabelfeld-sands-jcs07.pdf

- **Endorsement** is the integrity dual of declassification. Sabelfeld and Sands sort release mechanisms by what, who, where and when, and ask for **robustness**: low-integrity data should influence neither what is released nor the decision to endorse.

### 3.5 Static against dynamic, and the price of implicit flows

VERIFIED — https://www.cse.chalmers.se/~andrei/csf10.pdf , https://arxiv.org/abs/1906.11507 (abstract-level), https://www.cs.umd.edu/~mwh/papers/implicitflows.pdf

- **Static or dynamic.** Russo and Sabelfeld: no sound, purely dynamic, flow-sensitive monitor accepts every program a flow-sensitive type system accepts; hybrids get both.
- **Implicit flows are expensive.** Staicu et al., 56 JavaScript programs with known flaws: explicit flows sufficed for most. King et al., a Jif-based checker on SSH and cryptographic code: 870 of 887 alarms came from implicit flows and 725 of those were false, mostly through unchecked exceptions; through conditionals 30 % were false.

### 3.6 Why adoption stayed limited

VERIFIED — https://www.cis.upenn.edu/~stevez/papers/Zda04.pdf , and the survey of §3.1

- **Obstacles.** The 2003 survey saw little effect on commercial systems. Zdancewic names three obstacles: libraries and operating systems without labels, real policies that need controlled downward flows, and policies too complex to write.
- INFERRED: what survived is cheap, unsound and explicit-only; Ruby shows that labels are worth nothing once one source goes unlabelled.

---

## 4. Static, inferred provenance in a pure language with effect rows (INFERRED)

Reasoning from §2 and §3; nothing here was measured or proved.

### 4.1 Why the old obstacles weigh less here

- **No unlabelled source, no new vocabulary.** Every byte from outside enters through a catalogued `tool`, the clock or randomness, so no source is unlabelled and a label can be a set of scope names. A script is closed and short, so inference needs no label polymorphism. There is no `null` and no unchecked exception, and failure is in the row, where Flow Caml puts levels; panics should count as a termination bit, or King et al.'s false alarms return.

### 4.2 What could be known before the first instruction

- **Guarantees**, given a sound checker and correct source labels: no value derived from scope S reaches a given parameter on any path; whether text from S can be in what the script returns; a flow list for the person that is a superset of what can happen. The branch not taken is covered, and the check fails before any effect, so nothing is rolled back.

### 4.3 Implicit flows in short scripts

- **Through values.** `if`, `match`, `catch` and loops join the label of what they test into what they produce and into any `var` assigned inside. With no shared mutable state the rule is sound for values and free at run time. Perl's exemption for conditionals is the thing not to copy.
- **Derived-from against chosen-by.** Text copied from a page and a constant the script wrote but the page selected are different risks; the second is branch steering and FIDES's one bit. Two sets per label let a host tell them apart.
- **Implicit flows through calls and failures.** A loop that posts once per fetched item is the ordinary useful script: control influence on a call should be reported or asked, not denied. A `fail` entry carries the label of what decided it.
- **Not covered.** Panics, budget exhaustion, the clock, and the step and call counts in the run summary.

### 4.4 Endorsement

- **By a person, before the run, of a flow**: it fits the existing dialogue with no pause, and it is blind (a category is approved, not the text). CaMeL and Agent Framework ask at the call with real arguments; that needs the pause of ADR-0008.
- **By a validator**: only a function the host lists may clear a label, identified by structural hash (ADR-0001) so that an edit revokes it. Otherwise a script launders through its own identity function, as a loose pattern does in Perl. Robustness (§3.4) asks that what a validator accepts not depend on labelled data.

### 4.5 What stays dynamic

- Value rules (an allow-list, an amount limit, the recipient can already read the document), labels a server computes per result, and whether the model's context was already tainted when it wrote the script.

### 4.6 Against CaMeL, point by point

| Aspect | CaMeL, dynamic | Static labels in TRAMA |
|---|---|---|
| Violation found | At the offending call; earlier effects stand | Before anything runs |
| Paths | The one executed | All: some harmless runs are refused |
| Implicit flows | STRICT mode; exceptions leak a bit | Sound for values; reported for calls; labelled failures |
| Label | Per run-time value; tools add readers and sources live | Per type position; scope names fixed at curation |
| Policy | Any Python over values and capabilities | Scope into parameter; value rules need a run-time monitor |
| Planner | Sees only the user's request; one program, no functions | A general agent over many turns; a literal is only as trusted as the context that wrote it |
| Person | Confirms a denied call with its arguments | Endorses flows up front, without values |
| Cost | About 2.7–2.8 times the tokens | A refused script costs a round trip |

The planner row is the weak one. CaMeL's guarantee rests on a planner that has read nothing untrusted. TRAMA's author is an agent whose context the language cannot see: an injected agent can write the attacker's channel as a constant, and a constant has an empty label. LLMbda's rule states what is missing: code carries the label of the conversation that produced it.

---

## 5. Security against usefulness, and adaptive attacks

| Question | Evidence | Source |
|---|---|---|
| Cost of isolating the planner | CaMeL: 84 → 77 % in the abstract; by model from 3 points (o4-mini) to 32 (Gemini 2.5 Pro) | §2.2 |
| Cost of policy checks | Larger. CaMeL on banking 67–71 → 37.5 % (LLMbda authors' runs); on Slack 13–17 → 4–6 of 21 tasks, ELBA 14–18 → 8–10; FIDES's basic planner 75 → 37 % on workspace | VERIFIED — sources of §2.3 and §2.5 |
| Plans that depend on data | AgentDyn, three frontier models, benign utility: undefended 52–60 %; CaMeL **0 %**; Progent 7–25 %; DRIFT 30–37 % | VERIFIED — https://arxiv.org/html/2602.03117v3 , https://arxiv.org/abs/2506.12104 (abstract-level) |
| In-band defences under adaptive attack | 12 defences bypassed, above 90 % for most; a red team of over 500 people beat all 40 challenges | VERIFIED — https://arxiv.org/html/2510.09023v1 , https://www.usenix.org/conference/usenixsecurity26/presentation/nasr |
| Out-of-band defences under adaptive attack | AutoDojo: flow-tracking defences resist rephrasing when their policies are right; CaMeL costs the most clean utility on four of five models. A small replication on Progent (25.8 → 4.2 %; adaptive 2.6 %) notes that CaMeL-class systems have only static-benchmark results | VERIFIED — https://arxiv.org/html/2606.15057v3 , https://arxiv.org/abs/2606.26479 (abstract-level) |
| Reliability of approval | Claude Code users accept 93 % of permission prompts; the classifier offered instead misses 17 % of real overeager actions (n = 52) | VERIFIED — https://anthropic.com/engineering/claude-code-auto-mode |
| Autonomy as a metric | Prudentia, o3-mini, AgentDojo: tasks finished with zero interventions 24.3 % (ask on every consequential call) → 50.1 % (FIDES) → 59.1 % | §2.4 |

INFERRED: the cost comes from the policy more than from the tracking and concentrates where the user delegates a decision to data. Deterministic checks have not been beaten by rephrasing; what passes them is intended flows, branch steering, and whatever a tired person approves.

---

## 6. Takeaways for TRAMA (INFERRED)

### 6.1 The five proposals under evaluation

| Proposal | Literature | Known limits | Affects |
|---|---|---|---|
| (a) Provenance inferred like effects, control dependence included, no annotations | **Supports feasibility**: Flow Caml infers everything, exceptions in rows included. **Silent on agents**: no surveyed system infers integrity statically, so this is new and unmeasured | Over-tainting on paths not taken; labels cannot depend on run-time facts; termination and timing; no soundness proof | ADR-0009 decisions 1, 2, 6; ADR-0005 |
| (b) Targets are distinct types; a target built from tool text always needs approval; content is allowed and reported | **Supports** the first half: CaMeL's policies and ROPE test the origin of recipients and identifiers; ELBA's hidden-constructor type. **Contradicts** the second: CaMeL and FIDES also constrain content by readers, and two of three incidents in §1.2 leaked through content to a destination the user chose | Content a receiver renders is a target in disguise (EchoLeak). A target *selected* by tool data among constants is branch steering. Constructors must be host-listed validators | ADR-0009 decision 4; TRAMA-02 §3, §5 |
| (c) The approval request shows flows, not only scopes | **Supports**: Agent Framework lists coarse approvals as a limitation; CaMeL, the patterns paper and the 93 % figure warn of fatigue. **Silent**: no study on whether showing flows improves decisions | Blind to values before the run; approving a value needs a pause | ADR-0009 decision 6; ADR-0007; TRAMA-03 §5; ADR-0008 |
| (d) Unread values stay in the executor as handles; returning them marks the session | **Supports strongly**: Dual LLM, CaMeL, FIDES variables and `inspect`, Agent Framework's `var_<id>` | Taint with no way back (Agent Framework's caveat). A blind planner fails data-dependent tasks (CaMeL on AgentDyn), so returning data must stay possible. Failure values, panic reports and counts also reach the model. TRAMA sees only its own channel | ADR-0009 decision 7; ADR-0013; TRAMA-03 §3.4 |
| (e) Host policy as allowed flows from source scope to sink scope | **Supports**: FIDES's two checks, Agent Framework's sink declarations, the Rule of Two. **Contradicts as sufficient**: CaMeL's rules need readers and values; GitHub's labels depend on visibility | Policy checks are the main utility cost (§5); scopes fixed at curation over-approximate, which means more asks | ADR-0009 decision 5; host side of TRAMA-00 |

### 6.2 Where the evidence sharpens ADR-0009

1. **Content needs its own rule (decision 5).** Origin rules on targets protect routing; the leaks of §1.2 went through content. Private and public marks answer this, and they over-approximate, because visibility is often a run-time fact.
2. **A typed target is not a trusted one (decision 4).** CaMeL's policies and ROPE ask where a recipient came from, not what type it has. A sender address returned by a mail tool has the target type and the attacker's value: a target from a tool keeps its source label, and the flow table should decide.
3. **The conversation mark needs a hub (decision 7; ADR-0007; TRAMA-00 decision 5).** TRAMA sees only its own results; text read through another server taints the conversation unseen. A literal is only as trusted as the conversation that wrote it, and the mark is never an argument the model fills in.
4. **Small closed types are bounded, not harmless (decision 7).** FIDES counts a boolean as one bit, and branch steering needs one bit. Treat such values as chosen-by and count them per run.
5. **Validators (decision 4; ADR-0001).** Pinning by hash stops laundering through a script's own function; robustness also asks that what a validator accepts not depend on labelled data.
6. **Model calls (decision 8).** Dual LLM, CaMeL and FIDES keep the quarantined model tool-less and its output untrusted: a schema bounds shape, not content. A remote model is also a confidentiality sink.
7. **Redaction (decision 3; TRAMA-03 §3.4).** CaMeL redacts exception text that depends on untrusted data; failure and panic reports need the same.
8. **Labelled `fail` entries (decision 2; TRAMA-02 §4).** CaMeL's authors ask for explicit error handling, and Flow Caml puts a level on each exception; TRAMA has the row to carry it.
9. **Evaluation (docs/eval).** Refused scripts, asks per task, tasks finished within k interventions, data-dependent tasks, adaptive attacks.

### 6.3 Copy, avoid, open risks

- **Copy**: policies at sinks and redacted errors (CaMeL); hidden variables, capacity-ordered types, approvals bound to one invocation (FIDES, Agent Framework); levels on exception rows (Flow Caml); explicit endorsement (LLMbda); endorsing data instead of each action (Prudentia); per-parameter origin rules (ROPE).
- **Avoid**: a single up-front plan as the only mode; Perl's conditional exemption and clearing by arbitrary code; a trusted default for unlabelled data; claiming provable security without a proof.
- **Unmeasured cost against priority 1.** No study gives the refusal or ask rate of a static label check on agent scripts; the nearest figures are retry rates under type checkers (§2.5).
- **Curation doubles.** Each tool needs source classes, target types and sink marks; CaMeL's authors name this as an obstacle, and Microsoft's post makes adoption depend on servers supplying labels.
- **Labels stop at the catalogue.** A store read back later carries the store's scope, not the original author's (the Supabase ticket table).
- **Intended flows.** When the user wants data to decide, endorsement is given and the attack passes (§5).

---

## Not verified

- CaMeL: which interpreter mode produced the headline figures; which model the abstract's 77 % and 84 % describe (o3 high is the closest row); the count of successful attacks without the defence (text and appendix differ as read); the per-defence comparison tables. The last 150,000 characters of the HTML were not read.
- AgentDojo: its venue and defence table; the introduction gives lower figures than Table 3. FIDES per-cell figures were read once.
- Not fetched, cited from prior knowledge or through the 2003 survey: Goguen and Meseguer (1982), Volpano, Smith and Irvine (1996), the decentralised label model, robust declassification.
- The ACM page for Denning (1976) failed; course-hosted copies were read for both Denning papers. The copies of Pottier and Simonet, Paragon, Zdancewic, Russo and Sabelfeld, and Sabelfeld and Sands print no venue or year, so none is given below.
- Abstract-level only: Greshake et al., EchoLeak, ROPE, DRIFT, Operationalizing CaMeL, Staicu et al., Narisetty et al.
- The Semgrep and CodeQL pages read say nothing on soundness or control dependence.
- No adaptive-attack study of CaMeL or FIDES at the scale of the in-band study was found, and no measurement of static label checking on agent-written scripts.
- §4 and §6 are design reasoning: no proof, no prototype.

## Sources (primary, fetched this session)

- Kai Greshake, Sahar Abdelnabi, Shailesh Mishra, Christoph Endres, Thorsten Holz, Mario Fritz (2023). Not what you've signed up for: Compromising Real-World LLM-Integrated Applications with Indirect Prompt Injection. arXiv. https://arxiv.org/abs/2302.12173
- Simon Willison (2025). The lethal trifecta for AI agents: private data, untrusted content, and external communication. Simon Willison's Weblog. https://simonwillison.net/2025/Jun/16/the-lethal-trifecta/
- Author not stated (2025). Agents Rule of Two: A Practical Approach to AI Agent Security. Meta AI blog. https://ai.meta.com/blog/practical-ai-agent-security/
- Marco Milanta, Luca Beurer-Kellner (2025). GitHub MCP Exploited: Accessing private repositories via MCP. Invariant Labs. https://invariantlabs.ai/blog/mcp-github-vulnerability
- Rez Havaei, Rex Liu, Maximilian Li (2025). Supabase MCP can leak your entire SQL database. General Analysis. https://generalanalysis.com/blog/supabase-mcp-blog
- Pavan Reddy, Aditya Sanjay Gujral (2025). EchoLeak: The First Real-World Zero-Click Prompt Injection Exploit in a Production LLM System. AAAI Fall Symposium Series 2025. https://arxiv.org/abs/2509.10540
- Edoardo Debenedetti, Jie Zhang, Mislav Balunović, Luca Beurer-Kellner, Marc Fischer, Florian Tramèr (2024). AgentDojo: A Dynamic Environment to Evaluate Prompt Injection Attacks and Defenses for LLM Agents. arXiv. https://arxiv.org/html/2406.13352v3
- Hao Li, Ruoyao Wen, Shanghao Shi, Ning Zhang, Yevgeniy Vorobeychik, Chaowei Xiao (2026). AgentDyn: Are Your Agent Security Defenses Deployable in Real-World Dynamic Environments? arXiv. https://arxiv.org/html/2602.03117v3
- Xinhang Ma, Taoran Li, Chaowei Xiao, Zhiyuan Yu, Ning Zhang, Yevgeniy Vorobeychik (2026). AutoDojo: A Generative Benchmark for Evaluating Prompt Injection Defenses in LLM Agents. arXiv. https://arxiv.org/html/2606.15057v3
- Simon Willison (2023). The Dual LLM pattern for building AI assistants that can resist prompt injection. Simon Willison's Weblog. https://simonwillison.net/2023/Apr/25/dual-llm-pattern/
- Edoardo Debenedetti, Ilia Shumailov, Tianqi Fan, Jamie Hayes, Nicholas Carlini, Daniel Fabian, Christoph Kern, Chongyang Shi, Andreas Terzis, Florian Tramèr (2025). Defeating Prompt Injections by Design. arXiv. https://arxiv.org/html/2503.18813v2 ; code: https://github.com/google-research/camel-prompt-injection
- Manuel Costa, Boris Köpf, Aashish Kolluri, Andrew Paverd, Mark Russinovich, Ahmed Salem, Shruti Tople, Lukas Wutschitz, Santiago Zanella-Béguelin (2025). Securing AI Agents with Information-Flow Control. arXiv. https://arxiv.org/html/2505.23643v2
- Author not stated (updated 2026-11-13). Agent Security with FIDES. Microsoft Learn. https://learn.microsoft.com/en-us/agent-framework/agents/security
- Santiago Zanella-Béguelin, Shruti Tople, Mark Russinovich, Aashish Kolluri, Boris Köpf, Manuel Costa (2026). Information-flow control: Moving toward secure, autonomous agents. Microsoft Command Line blog. https://commandline.microsoft.com/information-flow-control-moving-toward-secure-autonomous-agents/
- Author not stated. Go package github.com/github/github-mcp-server/pkg/ifc, v1.14.0. https://pkg.go.dev/github.com/github/github-mcp-server/pkg/ifc
- Ola Hungerford, Sam Morrow, Luca Chang (2026). Tool Annotations as Risk Vocabulary: What Hints Can and Can't Do. Model Context Protocol Blog. https://blog.modelcontextprotocol.io/posts/2026-03-16-tool-annotations/
- Luca Beurer-Kellner, Beat Buesser, Ana-Maria Creţu, Edoardo Debenedetti, Daniel Dobos, Daniel Fabian, Marc Fischer, David Froelicher, Kathrin Grosse, Daniel Naeff, Ezinwanne Ozoani, Andrew Paverd, Florian Tramèr, Václav Volhejn (2025). Design Patterns for Securing LLM Agents against Prompt Injections. arXiv. https://arxiv.org/html/2506.08837v3
- Tianneng Shi, Jingxuan He, Zhun Wang, Hongwei Li, Linyu Wu, Wenbo Guo, Dawn Song (2025; v3 2026). Progent: Securing AI Agents with Privilege Control. arXiv. https://arxiv.org/html/2504.11703v3
- Xinhang Ma, Chaowei Xiao, William Yeoh, Ning Zhang, Yevgeniy Vorobeychik (2026). ROPE: Routed Origin Policy Enforcement against Indirect Prompt Injection. arXiv. https://arxiv.org/abs/2608.27496
- Aashish Kolluri, Rishi Sharma, Manuel Costa, Boris Köpf, Tobias Nießen, Mark Russinovich, Shruti Tople, Santiago Zanella-Béguelin (2026). Optimizing Agent Planning for Security and Autonomy. arXiv. https://arxiv.org/html/2602.11416v1
- Krti Tallam, Emma Miller (2025). Operationalizing CaMeL: Strengthening LLM Defenses for Enterprise Deployment. arXiv. https://arxiv.org/abs/2505.22852
- Hao Li, Xiaogeng Liu, Hung-Chun Chiu, Dianqi Li, Ning Zhang, Chaowei Xiao (2025). DRIFT: Dynamic Rule-Based Defense with Injection Isolation for Securing LLM Agents. arXiv. https://arxiv.org/abs/2506.12104
- Martin Odersky, Yaoyu Zhao, Yichen Xu, Oliver Bračevac, Cao Nguyen Pham (2026). Tracking Capabilities for Safer Agents. arXiv; the paper names CAIS '26 as its venue. https://arxiv.org/html/2603.00991v2
- Timothy Zhou, Loris D'Antoni, Nadia Polikarpova (2026). Language-Based Agent Control. arXiv. https://arxiv.org/html/2605.12863v3
- Zac Garby, Andrew D. Gordon, David Sands (2026). The LLMbda Calculus: AI Agents, Conversations, and Information Flow. arXiv. https://arxiv.org/html/2602.20064v2
- Hanna Foerster, Tom Blanchard, Kristina Nikolić, Ilia Shumailov, Cheng Zhang, Robert Mullins, Nicolas Papernot, Florian Tramèr, Yiren Zhao (2026). CaMeLs Can Use Computers Too: System-level Security for Computer Use Agents. arXiv. https://arxiv.org/html/2601.09923v3
- Dorothy E. Denning (1976). A Lattice Model of Secure Information Flow. Communications of the ACM 19(5). https://courses.cs.duke.edu/spring15/cps210/readings/ifc-denning76.pdf
- Dorothy E. Denning, Peter J. Denning (1977). Certification of Programs for Secure Information Flow. Communications of the ACM 20(7), 504–513. https://www.cs.utexas.edu/~shmat/courses/cs380s/denning.pdf
- Andrei Sabelfeld, Andrew C. Myers (2003). Language-Based Information-Flow Security. IEEE Journal on Selected Areas in Communications 21(1). https://www.cs.cornell.edu/andru/papers/jsac/sm-jsac03.pdf
- Andrew C. Myers (1999). JFlow: Practical Mostly-Static Information Flow Control. POPL '99. https://www.cs.cornell.edu/andru/papers/popl99/popl99.pdf
- François Pottier, Vincent Simonet. Information Flow Inference for ML. ACM Transactions on Programming Languages and Systems. https://cambium.inria.fr/~fpottier/publis/fpottier-simonet-toplas.pdf
- Vincent Simonet. Flow Caml, project page (version 1.06). https://cristal.inria.fr/~simonet/soft/flowcaml/
- Deian Stefan, Alejandro Russo, John C. Mitchell, David Mazières (2011). Flexible Dynamic Information Flow Control in Haskell. Haskell '11. https://www.scs.stanford.edu/~dm/home/papers/stefan:lio.pdf
- Niklas Broberg, Bart van Delft, David Sands. Paragon for Practical Programming with Information-Flow Control. https://www.cse.chalmers.se/research/group/paragon/publications/BDS13.pdf
- Author not stated. perlsec. Perl documentation. https://perldoc.perl.org/perlsec
- Yui NARUSE (2019). Feature #16131: Remove $SAFE, taint and trust. Ruby issue tracker. https://bugs.ruby-lang.org/issues/16131
- Author not stated. Data flow analysis page, CodeQL documentation. https://codeql.github.com/docs/writing-codeql-queries/about-data-flow-analysis/
- Author not stated. Taint mode, overview and advanced pages, Semgrep documentation. https://docs.semgrep.dev/writing-rules/data-flow/taint-mode/overview , https://docs.semgrep.dev/writing-rules/data-flow/taint-mode/advanced
- Andrei Sabelfeld, David Sands. Declassification: Dimensions and Principles. Journal of Computer Security. https://www.cse.chalmers.se/~andrei/sabelfeld-sands-jcs07.pdf
- Alejandro Russo, Andrei Sabelfeld. Dynamic vs. Static Flow-Sensitive Security Analysis. https://www.cse.chalmers.se/~andrei/csf10.pdf
- Cristian-Alexandru Staicu, Daniel Schoepe, Musard Balliu, Michael Pradel, Andrei Sabelfeld (2019). An Empirical Study of Information Flows in Real-World JavaScript. arXiv. https://arxiv.org/abs/1906.11507
- Dave King, Boniface Hicks, Michael Hicks, Trent Jaeger (2008). Implicit Flows: Can't live with 'em, can't live without 'em. ICISS, LNCS 5352, 56–70. https://www.cs.umd.edu/~mwh/papers/implicitflows.pdf
- Steve Zdancewic. Challenges for Information-flow Security. https://www.cis.upenn.edu/~stevez/papers/Zda04.pdf
- Milad Nasr, Nicholas Carlini, Chawin Sitawarin, Sander V. Schulhoff, Jamie Hayes, Michael Ilie, Juliette Pluto, Shuang Song, Harsh Chaudhari, Ilia Shumailov, Abhradeep Guha Thakurta, Kai Yuanqing Xiao, Andreas Terzis, Florian Tramèr (2025). The Attacker Moves Second: Stronger Adaptive Attacks Bypass Defenses Against LLM Jailbreaks and Prompt Injections. USENIX Security 26, 1467–1486. https://arxiv.org/html/2510.09023v1 , https://www.usenix.org/conference/usenixsecurity26/presentation/nasr
- Praneeth Narisetty, Shiva Nagendra Babu Kore, Uday Kumar Reddy Kattamanchi, Jayaram Kumarapu (2026). Adaptive Evaluation of Out-of-Band Defenses Against Prompt Injection in LLM Agents. arXiv. https://arxiv.org/abs/2606.26479
- John Hughes (2026). How we built Claude Code auto mode. Anthropic Engineering. https://anthropic.com/engineering/claude-code-auto-mode
