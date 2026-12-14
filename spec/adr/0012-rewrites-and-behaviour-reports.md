# ADR-0012 — Edits inside a definition, rewrites across definitions, and a behaviour report on every change

Date: 2026-12-14 · Status: proposed · Decider: the creator · Based on: annex [G](../../docs/research/annexes/G-Edits-context-and-code-actions.md) §1, §2, §8 and §9 (a), (b), (e); annex [C](../../docs/research/annexes/C-Performance-without-low-level-authoring.md) §5; annex [D](../../docs/research/annexes/D-NERD-and-token-measurements.md) §5.

## Context

The unit of change in v0.1 is the whole definition ([ADR-0001](0001-canonical-text-and-derived-graph.md), [ADR-0007](0007-fixed-stateless-mcp-surface.md)). Three gaps follow from that choice.

- **A change larger than one definition is resent piece by piece.** A new signature breaks its callers, and T8002 asks for every one of them, whole, in the same call. Tools for this exist since Coccinelle, which was built for the changes callers need after an interface changes and has been used in over 6,000 Linux commits (annex G §2.1). The tools that ask the least of an author write the rule in the language itself, with holes: Refaster, Rerast, Retrie. Several type-check a rule and none checks that it keeps the meaning. In the one study found, a model that wrote the transform was more precise than a model that rewrote each site (annex G §2.3); at Slack a rule alone converted about 45% of a migration (annex G §2.2).
- **A change smaller than one definition resends all of it.** In one preprint, on 97 reference edits, the mean output was 274 tokens for regeneration and 48 for a search-and-replace edit, and the replace failed in 11 because its search text was not unique (annex G §1.4). No source reports accuracy by the size of the unit; whole small units are edited at least as reliably as parts (annex G §1.6).
- **Nothing says whether a change altered behaviour unless a law notices**, and a model's laws can be weak (annex C §5.2). The store still holds the previous version, and laws already generate inputs from types (TRAMA-02 §6).

Review is the other bottleneck. Review capacity was the limit in one of Google's reported migrations, and of 567 pull requests written with an agent, 84% were merged and 45% of those needed human changes first (annex G §2.2, §8).

## Decision

1. **`trama_put` takes `{op: "rewrite", from, to, in?}`.** `from` and `to` are TRAMA expressions in which `?name` stands for any sub-expression. Names are resolved against the graph, so a pattern matches a definition and not a spelling, and each hole has the type inference gives it. `in` limits the rewrite to a namespace. One pass, outermost first, no repetition to a fixed point.
2. **A rewrite between pure expressions is a law with a direction.** Before anything is applied, inputs are generated for the holes and `from == to` is tested. The answer says `tested` with the number of inputs, as it does for a plan (TRAMA-02 §7.1), or it gives the smallest counterexample and applies nothing. A rule meant to change behaviour is sent with `changes: true` and is not tested.
3. **`code` and `ops` can travel together.** A definition with a new signature and the rule that moves its callers are one transaction. The pattern is resolved against the graph before the change, so the old definition is still the one it names, and "old call equals new call" is the test.
4. **`trama_put` takes `{op: "replace", name, old, new}`.** `old` must occur exactly once in the canonical text of that one definition, compared as a sequence of tokens, so spacing and line breaks cannot cause a miss. The result is checked like any other change. A miss (T8003) gives the number of matches and the nearest line. The whole definition remains the default; the reference says from which length a replace pays, and that number comes from the evaluation.
5. **Every change of a pure definition is compared with the version it replaces.** When the signature is unchanged, both versions run on generated inputs, with a seed derived from the two hashes and a fixed budget. The answer gains one line: `behaviour same on 200 inputs`, or `behaviour differs` with the smallest input found and both values. It never blocks saving. A definition with effects is compared only when a journal is replayed ([ADR-0013](0013-runs-as-values.md)).
6. **Order.** `rewrite` and `replace` come with stage 1b, since a signature change with callers is where whole definitions cost most; a rewrite is type-checked from the start and tested once generators exist (stage 2). The behaviour comparison is stage 2.
7. **`trama report <base>..<head>`** on the command line gives the reviewer what the graph knows: definitions added, removed, renamed and changed; differences in signatures and effect rows, a new scope first; each law with its result, strength and discard rate, and what did not run; plans with their class; the behaviour line of every changed definition. It is derived on demand and never stored.

```text
saved shop.top : ([Order], Nat, Order) -> [(CustomerId, Money)]  pure  @d41a  (was @c05e)
rewrote 7 calls in 5 definitions: shop.top(?o, ?n) => shop.top(?o, ?n, Desc)  tested on 200 inputs
laws 9 ran, 14 cached
all laws pass
```

## Spec changes if accepted

- TRAMA-03 §3.3: the two operations; `code` with `ops`; the `rewrote` and `behaviour` lines; T8003. TRAMA-03 §4.2: the new code.
- TRAMA-01 §10: a hole inside a `from` or `to` pattern.
- TRAMA-02 §6: generation for a pair of versions. TRAMA-02 §7.1: `tested` covers rewrites.
- A `report` command in the command line of [ADR-0008](0008-implementation-and-back-end.md).
- `docs/eval`: replace misses and their round trips; sites rewritten by rule against sites resent.

## Alternatives rejected

- **Edits addressed by line number.** In the same preprint exact match fell from 100% to 15% when an endpoint was off by one (annex G §1.4).
- **Unified diffs or a vendor's patch format.** Strong models generated search and replace more accurately than unified diffs in one benchmark, and one report has a patch format failing in about half the attempts of two models (annex G §1.4).
- **A second model that applies the edit.** It exists because files are long (annex G §1.3).
- **A rule notation of its own**, as Coccinelle, GritQL and Semgrep have. Models invent rules in notations they have not seen (annex G §2.3); here the pattern is the language.
- **Rewriting to a fixed point.** Termination and confluence would be the author's problem, as GHC says of its rewrite rules (annex G §2.1).
- **Blocking a save when behaviour differs.** Most changes are meant to change something.

## Consequences and risks

- **`tested` is evidence and not a proof**, for a rewrite and for a behaviour line alike. Generated inputs can miss the region that matters, as they can for a law.
- **The behaviour comparison costs time on every save.** It is budgeted, and its result is cached under the pair of hashes.
- **A rule covers the sites it matches.** The rest stay in the T8002 list; in the migrations reported, rules alone did not reach half (annex G §2.2).
- **`replace` adds a way to fail** that the whole definition does not have, and the smallest model in one benchmark collapsed on search and replace (annex G §1.4). If definitions stay short it may not pay, and the evaluation decides.
- **A report can lend confidence it has not earned** when laws are weak. It shows law strength ([ADR-0010](0010-examples-and-law-strength.md)) for that reason. No study was found that measures review with such a report against review of a diff (annex G §8).

## Prior work, and what is added here

- Semantic patches and rules written in the language itself: Coccinelle, Refaster, Rerast, Retrie, GHC rewrite rules (annex G §2.1). Added: the rule is tested as a law before it is applied, and a signature change is tested against the previous definition, which the store still has.
- Exact search and replace as an edit: the contracts of Anthropic's and OpenAI's editing tools (annex G §1.2). Added: comparison by tokens of a canonical text.
- Differential testing against a reference version: annex C §5.1. Added: it runs on every save, with no test written, because every pure definition has a previous version and a generator.
- Breaking changes derived from type data: cargo-semver-checks (annex G §8).
