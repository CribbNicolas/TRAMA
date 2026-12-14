# ADR-0018 — One core, two surfaces

Date: 2026-12-14 · Status: proposed · Decider: the creator · Based on: [TRAMA-00](../TRAMA-00-Principles-and-Scope.md) (the thesis); [docs/eval](../../docs/eval/README.md); annex [B](../../docs/research/annexes/B-Code-Mode-MCP-and-sandboxed-execution.md) §2.4 and §5; annex [D](../../docs/research/annexes/D-NERD-and-token-measurements.md) §5 and §11; annex [E](../../docs/research/annexes/E-Untrusted-data-and-information-flow.md) §2.5.

## Context

TRAMA's thesis has two halves that the documents so far have built as one thing: a set of guarantees (effects known before a run, no ambient access, exact replay, values without identity, checks cached by hash) and a notation.

- **The guarantees do not need the notation.** What a script can touch is the set of catalogued tools it can reach, and that can be computed for a checked subset of a language models already know: an interpreter of a Python subset with no ambient access and with state that can be saved at each host call exists (annex B §2.4), and capability tracking has been done for agent-written code in an existing typed language (annex E §2.5).
- **The notation has not earned anything yet.** Measured on six samples it is level with Python (annex D §5), and a new notation pays the price of unfamiliarity (annex A §3.3).
- **The comparison that decides** (docs/eval) needs the same tools and the same checks over a known language. Built as a separate stack by the party that hopes the new notation wins, that control would be late and weak.
- **What a subset cannot give** is a change of meaning. It can only refuse. It cannot make integer overflow a checked panic, give `xs.append(x)` value semantics without rejecting it, type failures as part of a signature, or give effect rows, laws and plans a native place in a definition. Those are the routes by which a notation of its own could win; none is measured.

## Decision

1. **The defined object is a core**: a small typed language of terms with value semantics, effect rows, failures and the definitions of TRAMA-02. Hashes, steps, laws, the manifest of a script and every check are defined on core terms, never on a surface.
2. **A surface is a front end that produces core terms.** It has a parser, a set of forms it rejects with a diagnostic that names the accepted form, and a printer from core terms back to its own text.
3. **Surface A is a checked subset of Python**, parsed by an existing parser. It is built first, because every model already writes it. It rejects what the core cannot mean (mutation through aliases, ambient imports, classes with identity, exceptions as control flow outside the failure forms) and says which form to use.
4. **Surface B is TRAMA's own notation** (TRAMA-01). It exists as a grammar and a parser today, and its design is frozen until the census of stage 0.5 has run on both surfaces.
5. **The comparison of docs/eval is between the two surfaces over one core**, with the same tools, answers and checks. It then measures the notation and nothing else, and its control is not a throwaway.
6. **What can make surface B win is written down before any run**: (a) shorter text at the boundary where code is an argument (annex D §5); (b) fewer programs that run and are wrong, because overflow, failure and mutation mean one thing; (c) derived parts of a signature that the formatter writes; (d) a native place for laws and, later, plans. If the measurements show none of these, the notation stops and surface A is the language.
7. **Canonical text in Git is in one surface per repository**, chosen by its owner. The other surface is a projection.

## Spec changes if accepted

- TRAMA-02 is restated over the core, with one section per surface for what it rejects and how it prints. TRAMA-01 becomes the specification of surface B.
- TRAMA-00: stage 1a is the host, the core and surface A; surface B joins when the census says its grammar is ready.
- docs/eval: the control arm is surface A.
- ADR-0002 and ADR-0003 become decisions about surface B. ADR-0008: the core is the library; surfaces are thin.

## Alternatives rejected

- **Surface B only**, the plan until now. Its control arm would be a second stack, and a tie would end the project with nothing to show.
- **Surface A only.** It gives up, unmeasured, the four routes of decision 6.
- **A dialect of Python that changes meanings silently.** Code that looks like a known language and behaves slightly differently is where silent errors come from (ADR-0002); surface A refuses, it does not reinterpret.
- **Reusing an existing interpreter as the core.** It would have no effect rows, no hashes and no laws; it is the right baseline and the wrong foundation.

## Consequences and risks

- **Two front ends are more work than one**, though each is small next to the core, and surface A reuses a parser.
- **The reject list of surface A is a design in itself**: too strict and models fight it, too loose and it is a dialect.
- **Python's syntax has no place for an effect row or a law.** Surface A needs a convention for them (decorators or annotations), and the convention may cost what a notation would have saved.
- **A repository in surface A and one in surface B have to interoperate through hashes of core terms**, which makes the encoding of core terms part of the specification early.
- **If surface B loses, TRAMA is a core and a tool server with a familiar language on top.** That is a smaller thing than was set out to build, and one that works.

## Prior work, and what is added here

- Interpreters of restricted Python for code written by agents, and capability tracking for agent-written code in an existing language: annex B §2.4, annex E §2.5.
- A typed core with several surface syntaxes is ordinary compiler design.
- Added: the notation as a measured variable over a fixed core, with the mechanisms by which it could win stated before the measurement.
