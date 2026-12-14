# ADR-0009 — Provenance of tool data: inferred labels, a policy over flows, and what an approval shows

Date: 2026-12-14 · Status: proposed · Decider: the creator · Based on: annex [E](../../docs/research/annexes/E-Untrusted-data-and-information-flow.md); annex [B](../../docs/research/annexes/B-Code-Mode-MCP-and-sandboxed-execution.md) §4 and §6.

**Scope: parked.** TRAMA is a language. This record designs part of a host for scripts that call external tools: who curates the tools, what a person approves, where state is kept. That is a separate project, and nothing here is built or decided in this repository. It is kept as the record of what the language would need from such a host, and of what review found. Open problems for whoever builds it, from review: what a held call returns and where a held run has to stop (a read after a write, a branch on a write's result, a write that feeds a write); what happens when an approved write fails or times out; re-reading and comparing at approval time, since approvals arrive late; the approval path over MCP, which needs a login bound to the person and a store; what a person must see to catch one wrong call among fifty; how many approvals a day a person can give with care; and a signed hash as endorsement, which people cannot read and a comment line bypasses.

## Context

[ADR-0005](0005-inferred-effects-and-pinned-tools.md) pins the interface of a tool and says what the pin does not cover: malicious content inside a result. That gap is where the incidents are.

- **The harm is a flow.** An issue on a public repository made an agent copy private data into a public pull request; a support ticket made another read a secrets table and write it into the ticket. No tool or description was compromised, and every tool would pass a pin (annex E §1.2). An effect row lists both ends of such a flow and not the path.
- **Defences inside the model do not hold.** Twelve published defences were bypassed by adaptive attacks, most above 90% (annex E §5). Deterministic checks outside the model have not been beaten by rephrasing; they are bypassed at their edges.
- **The designs that work track where data came from.** CaMeL has one model write a program without seeing tool results and an interpreter carry the sources of every value to a policy at each call; it solves 77% of a benchmark's tasks against 84% undefended, at about 2.7 times the tokens, and 0% where the plan has to depend on data (annex E §2.2, §5). FIDES keeps untrusted results in variables the planner sees by name and orders types by how much influence they can carry; Microsoft ships it as middleware and says it does not work under code execution, where tools called from generated code bypass it (annex E §2.3).
- **All of them track labels while the program runs.** No surveyed system infers them before running for code an agent writes (annex E §2.5).
- **Static information-flow control has existed since the 1970s and saw little use.** The reasons given: libraries without labels, verbose annotations, and false alarms, most of them from implicit flows through unchecked exceptions (annex E §3.5, §3.6). Flow Caml showed that labels can be inferred in full, with a level per exception in the effect row (annex E §3.2).
- **Approval is a weak control when it is frequent.** Users of one coding agent accept 93% of permission prompts (annex E §5).

Those old obstacles weigh less in TRAMA. Every byte from outside enters through a catalogued tool, the clock or randomness, so there is no unlabelled source. Sources and sinks are already named by scopes. There is no null and no unchecked exception, and failures are in the row (annex E §4.1).

## Decision

**The order matters, and the first two decisions carry most of the weight.** They need no inference before the run and can be measured first; the static labels of decisions 3 to 10 are built only if what they would add is shown to be worth a refused script.

1. **Writes are held, and the person approves the ones that will happen.** A script is a pure function of the results of its effects. The host runs it with every write, and every argument that would go to a party other than its source, held back; it then shows the exact calls (tool, target, and the size and source of each content argument) and executes them only after approval. An approval therefore sees values and not categories, and nothing has happened when it is refused. When a read depends on a write, the run is approved in as many phases as there are such dependencies.
2. **Every value carries the set of scopes it came from while the script runs.** The set is what redaction reads (decision 12), what a kept binding keeps ([ADR-0013](0013-runs-as-values.md)), and what the held calls of decision 1 display.
3. **Every value has an inferred label with two parts**: the scopes its content derives from, and the scopes that chose it. Sources are the reading tools, a model call, `clock` and `rand`. Nothing is annotated; labels are derived like effect rows and stay out of the canonical text and of the structural hash.
4. **Rules.** A value built from others takes the union of their labels. `if`, `match`, `catch` and loops add the label of what they test to the "chosen by" part of what they produce and of every variable assigned inside. A `fail` entry in a row carries the label of what decided it.
5. **Every parameter of every tool is a sink**, marked in the catalogue by who observes it: only the source it came from, the operator of the server, or anyone ([ADR-0017](0017-the-catalogue.md)). A search query or a URL carries data out as well as a message does, so reading is not a security class; it is a mark that only scheduling may use. The other sinks are the value a script returns, failure and panic reports, and `trama_put`.
6. **A target is a value of a distinct type, and a typed target is not a trusted one.** A parameter that selects what is acted on (a channel, an address, a URL, a path) has a distinct type in the curated signature. Such a value comes from a constant in the script, from a tool that returns that type, or from a validator that the host's policy lists by structural hash. A target returned by a tool keeps the label of that tool, and the table of decision 5 decides where it may go: the sender of a message read from a mailbox has the type of an address and the value an attacker chose. Building a target from labelled text without a listed validator is a flow that asks. What a validator accepts may not depend on labelled data.
7. **The host's policy is a table of flows**: from a source scope to a sink, each allowed, ask or denied. A source can be marked private at curation; private data to a sink that another party observes asks.
8. **Scopes are refined by their constant target**: a script's row reads `{github.read("acme/web"), slack.write("#triage")}`, with `*` where the target is computed. Grants are patterns over targets, so an allowed flow is narrow, and the same line no longer describes both a triage script and one that posts a whole private repository. The executor refuses a call outside the grant while running; refusing needs no pause.
9. **"Chosen by" is reported and does not ask** until its rate on harmless scripts has been measured. Defaults lean to report or ask, not to deny: in the systems measured, the policy checks cost more usefulness than the tracking did (annex E §5).
10. **The check runs with the type check, before the first instruction, over every path.** A script that needs a denied flow does not start. A dry run and an approval request list the flows and every literal that reaches a target, and the approval is for those. The text of the request is built by the checker in a fixed grammar; nothing the model worded appears in it. For scopes the host marks as high risk the request is answered on a page of the host that authenticates the person, and a client the host cannot vouch for gets `needs_approval` and no dialog.
11. **What reaches the model is a sink, and the host does not pretend to know the conversation.** Kept bindings are not shown. A returned value that derives from a tool is listed with its scopes. MCP has no sessions, and a host that is not the only way in and out of a conversation cannot know what the model has read, so no guarantee rests on a mark of the conversation: the literals a script sends are shown at approval whatever their history (decision 1).
    - **A saved definition is unendorsed until a person signs it.** An endorsement is a record in Git that names the deep hash of a definition and who accepted it. A literal that reaches a tool from an unendorsed definition is shown at approval as if the calling script had written it, and the documentation line of an unendorsed definition is not shown by `trama_find`. Text edited outside the tools is unendorsed like any other.
    - **A model call inside a script** would be a catalogued tool with no tools of its own, whose output keeps the sources of its input and which is a public sink when the model is outside the host. It is postponed.
12. **Failure and panic text that carries a label is redacted** before it reaches the model. A panic counts as one bit about whether a run ended, never as labelled control flow: labelling unchecked failures is where most false alarms came from in earlier systems (annex E §3.5).
13. **The specification states what is not covered**: panics, exhausted budgets, timing and the counts in a run summary as low-capacity channels; rules about values (an allow-list, an amount), which the host checks while running; facts known only at run time, such as whether a repository is public.

```text
Nat ! {github.read, slack.write, fail ToolError}
flows
  slack.post.channel  "#triage"
  slack.post.text     from github.read("acme/web")
  slack.post          once per item of github.read("acme/web")
needs approval: slack.write("#triage")
```

## Spec changes if accepted

- TRAMA-02: a section on labels after §4; §5 gains private and public marks, target types and validators; §4.2 gives `fail` entries a label.
- TRAMA-03 §3.4 and §5: the list of held calls and the phases of a run; the `flows` block on a dry run, in `needs_approval` and in the elicitation message; the scopes of a returned value and the count of small values returned; redaction of failure and panic text that carries a label. §4.2: codes for a denied flow and for a target built from labelled text.
- ADR-0005 decision 6 and decision 7: results are labelled, and policy covers flows as well as scopes. ADR-0007: approvals of held writes need a store on the host.
- `docs/eval`: refused scripts and asks per task; utility on tasks whose plan depends on data; adaptive attacks.

## Candidates that follow from this, not yet decided

- **`reveal` as an effect.** Text that derives from a tool would print as its type and size in a returned value unless the script calls `reveal`; the row then says `reveal github.read` before the run, the policy can count it, and answers get shorter.
- **A check on literals that leave.** The host can keep hashes of the private values it has returned to a principal and ask when a later literal that matches one reaches a sink another party observes. It catches copies and is defeated by any encoding.
- **Credentials for one run**, derived from the approved manifest and narrowed to it, so that the upstream server enforces the grant and the checker leaves the trusted base for that tool.

## Alternatives rejected

- **Labels tracked while running**, as CaMeL, FIDES, ELBA and LLMbda do. A violation is found at the offending call, after earlier effects, and only on the path taken (annex E §4.6). TRAMA can still add run-time checks for values.
- **A planner that never sees tool results.** It fails every task whose plan depends on data (annex E §5). Returning data stays possible here, and is recorded.
- **Explicit flows only**, as the taint tools in wide use do. A constant selected by tool data would go unreported (annex E §2.5 on branch steering).
- **Treating content as harmless.** Two of the three incidents leaked through content sent to a destination the user had chosen (annex E §1.2), which is why decision 5 has private and public marks.
- **Labels written by the author.** It is what limited the earlier languages.
- **A filter or classifier on tool results.** It is a defence inside the model's channel.

## Consequences and risks

- **Nothing here is measured or proved.** The rate at which a static check refuses or asks on real agent scripts is unknown; a refusal costs a round trip, which is priority 1. The evaluation has to measure it before this is accepted.
- **Over-approximation refuses some harmless scripts**, and labels cannot depend on run-time facts.
- **Curation doubles.** Each tool needs source classes, target types and sink marks; both CaMeL's authors and Microsoft name this as the obstacle (annex E §6.3).
- **An approval given before the run is blind to values.** Approving one concrete value needs a pause ([ADR-0008](0008-implementation-and-back-end.md)).
- **Intended flows pass.** When the user wants data to decide what is done, the flow is endorsed and an attack that looks like the task goes through (annex E §5).
- **Labels stop at the catalogue.** Data written to a store and read back carries the store's scope.
- **Held writes cost latency and an approval for every script that writes**, unless the policy allows that exact target. The saving is that most of the inference in decisions 3 to 10 may never be needed.
- **A private value that the model read and typed back as a literal** leaves without any label. Held writes show it; nothing else here stops it.
- **A value chosen by private data among constants** leaks one branch at a time, and is only reported (decision 9).
- **A store that accepts private writes and is read back** returns the data under the store's own scope.
- **Marks fixed at curation over-approximate.** Whether a repository is public is a fact of the moment, so private-to-public rules will ask more often than they need to.
- **Content that a receiver renders is a target in disguise**, such as a link inside a message.

## Prior work, and what is added here

- Indirect prompt injection and the designs against it: Greshake et al. (2023), the Dual LLM pattern (Willison, 2023), CaMeL (Debenedetti et al., 2025), FIDES (Costa et al., 2025), the design patterns of Beurer-Kellner et al. (2025), LLMbda (Garby, Gordon and Sands, 2026), TACIT (Odersky et al., 2026), ELBA (Zhou, D'Antoni and Polikarpova, 2026), ROPE and Prudentia (annex E §2).
- Language-based information-flow control: Denning (1976), JFlow (Myers, 1999), Flow Caml (Pottier and Simonet), the survey by Sabelfeld and Myers (2003), declassification (Sabelfeld and Sands) (annex E §3).
- Holding effects and approving the concrete ones is the plan-and-apply practice of infrastructure tools.
- Added: held writes made exact by a language in which a script is a pure function of its effect results; labels for integrity inferred before running, for scripts an agent writes, in a language where the catalogue already names every source and sink; targets as distinct types with validators pinned by hash. We did not find this combination in what we read, and the survey is not exhaustive (annex E §2.5).
