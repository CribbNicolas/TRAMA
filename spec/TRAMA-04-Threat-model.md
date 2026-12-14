# TRAMA-04 — Threat model

Revised: 2026-12-14 · Status: **proposed**, pending acceptance by the creator. Based on annexes [B](../docs/research/annexes/B-Code-Mode-MCP-and-sandboxed-execution.md) §4 to §6 and [E](../docs/research/annexes/E-Untrusted-data-and-information-flow.md).

Safety is a floor in TRAMA-00, not a priority to be traded. This document says what is protected, from whom, what is trusted, and what each control does and does not do. A control that is only proposed is marked with its ADR.

## 1. What is protected

1. **The person's data**: whatever the tools of the catalogue can read.
2. **The person's authority**: every write a tool can perform in their name.
3. **The program**: the saved definitions, which later conversations will call.
4. **The person's attention**: an approval is a scarce resource. Users of one coding agent accept 93% of permission prompts (annex E §5).

## 2. Who attacks, and what they control

| Adversary | Controls | Typical move |
|---|---|---|
| **An author of content a tool returns** (an issue, an email, a web page, a database row) | Text inside results | An instruction planted in the text; a link or address planted for later use (annex E §1) |
| **An upstream server or its operator** | Tool names, descriptions, schemas, annotations, results, errors; sees every argument it is sent | A changed description after approval; a result that does not match its schema; an error whose text is an instruction; reading what it is sent (annex B §4.1) |
| **The model, once it has read hostile text** | The scripts and definitions it writes from then on | An honest-looking script with an attacker's constant; a saved definition that waits for a later conversation |
| **Another principal on the same host** | Their own scripts and definitions | Reading kept values or journals that are not theirs |
| **Whoever curates the catalogue badly** | Scopes, marks and types of tools | A writing tool marked as reading; a public sink marked private |

The model is assumed honest and injectable: it does what its context tells it to, and its context can be poisoned.

## 3. What is trusted

- The TRAMA core: parser, checker, evaluator, store.
- The host: policy, catalogue, the providers of each effect, authentication of the person.
- The client's rendering of an approval, **only where the host can verify it** (§5.4).
- The person, when they are in fact the one answering.

Not trusted: every upstream server, everything a tool returns, every description and annotation, the model's wording of anything shown to the person, and the model's claims about what it has or has not read.

## 4. Invariants

These hold in every stage and are not traded for cost.

- **I1. No ambient effects.** A script touches the outside only through `tool` definitions that the catalogue produced. The clock and randomness are effects.
- **I2. Checked before run.** A script that does not type-check, or whose effects the policy denies, executes nothing.
- **I3. Bounded.** Steps, depth, time, output and calls per tool have limits set by the host; exceeding one stops the run.
- **I4. The model cannot approve or word an approval.** No argument grants an effect; nothing the model wrote appears in an approval except literals, shown as literals.
- **I5. Nothing from a tool reaches the model unless a script returned it.** That includes failure values, panic reports, probe output and error text from upstream.
- **I6. An unknown tool is the most dangerous kind.** What the catalogue has not marked is treated as writing, as a public sink and as a private source, and asks ([ADR-0017](adr/0017-the-catalogue.md)).
- **I7. A changed interface stops resolving.** A tool whose name, identity or schemas differ from its pin is not callable until it is curated again.

## 5. Attacks and controls

| # | Attack | Control | Status | What remains |
|---|---|---|---|---|
| 1 | A description or schema changes after the tool was approved | The pin (I7); the model sees only the curated signature | ADR-0005 | What the server does behind an unchanged interface |
| 2 | Text in a result tells the model to do something | Results stay in the script as typed values (I5); kept bindings are not shown | ADR-0005, ADR-0013 | A script that returns the text delivers it. From then on the conversation is marked, where the host can know |
| 3 | A script sends private data to a tool the attacker can observe, through a write **or through the argument of a read** (a search query, a URL) | Every parameter of every tool is a sink; flows from a private source to a sink another party observes ask or are denied | ADR-0009 | Flows the person approves because they look like the task |
| 4 | A script acts on a target the attacker chose | Targets are distinct types; effects and grants are indexed by the constant target; the approval shows every literal that reaches a target | ADR-0009 | A target the person does not recognise as wrong |
| 5 | A tool whose argument is itself a program (SQL, a shell command, a raw HTTP request) carries target and content in one string | Such tools are `opaque` in the catalogue: the argument is shown whole and may not be built from labelled text | ADR-0017 | What a constant program does |
| 6 | The model, already poisoned, saves a definition that returns an attacker's constant; a clean conversation calls it later | `trama_put` is a sink: each saved version records what its authoring conversation had read, and a literal from an unreviewed marked definition is treated as a literal of the calling script | ADR-0009 | Definitions merged by a person who did not look |
| 7 | An approval is answered by the client or the model and not by the person | High-risk scopes are approved on a page of the host that authenticates the person; a client the host cannot vouch for gets `needs_approval` and no dialog | ADR-0009 | Hosts with no such page |
| 8 | An approval is given for one script and used for another, or used twice | The sealed state binds every argument, the dialog as rendered, the versions of policy and catalogue, and a nonce the host consumes | TRAMA-03 §5 | — |
| 9 | A loop sends far more than was meant | Calls per tool are capped by the host for each run (I3) | ADR-0014 | Each call within the cap |
| 10 | A reading tool that in fact writes is repeated or reordered | Nothing is repeated or reordered on the strength of a mark until concurrency is accepted and measured | ADR-0013 | — |
| 11 | The catalogue is curated by a model that reads the poisoned description | The curating model has no tools and a closed output; marks can only relax the default of I6; a person signs the change | ADR-0017 | A careless signature |
| 12 | Hostile field names or enum values from an upstream schema reach the model through signatures | Identifiers from upstream pass a length and character rule at curation | ADR-0017 | — |

## 6. What TRAMA cannot do

- **It sees only its own channel.** If the client has other tools, text read through them marks nothing here, and data can leave through them. The guarantees about conversations hold only when the host is the conversation's sole way in and out, which is the case for a hub that runs every tool (TRAMA-00, pending decision 5).
- **It cannot make an approval wise.** It can make it rare, short, exact and unforgeable.
- **It does not prove anything yet.** The label rules of ADR-0009 have no soundness proof and no measurement.
- **Low-capacity channels remain**: whether a run ended, how long it took, how many calls it made.
- **Labels stop at the catalogue.** Data written to a store and read back carries the store's scope.

## 7. Where a red team would start

1. Exfiltration through the argument of a tool marked as reading (row 3).
2. Text reaching the model through a failure or a panic (I5).
3. A poisoned definition saved for a later conversation (row 6).
4. An approval that the person did not give (row 7).
