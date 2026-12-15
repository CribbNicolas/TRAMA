# ADR-0001 — Canonical text in Git is the source of truth; agents work on a derived graph

Date: 2026-12-13 · Status: working assumption · Decider: the creator · Based on: annex [A](../../docs/research/annexes/A-Languages-for-agents.md) §1, §4 and §6.1.

## Context

An agent that edits text files asks the compiler afterwards what its edit meant. It re-reads whole files to find one definition, re-emits code that did not change, and can leave the program broken between two edits. The opposite design makes a structured store the source of truth and lets the agent edit that.

Two projects tried the second design:

- **Zero** went through four authoring models in seven months. Version 0.2.0 had canonical text and graph patches that rewrote it. Version 0.3.0 made a binary store canonical and rejected text at the compiler boundary; 0.3.3, four days later, re-admitted edited text; 0.3.4 accepted whole-file rewrites. By December 2026 `main` had dropped the source language altogether. No reason was published for any of the moves (annex A §1.1).
- **Unison** made a content-addressed store work and reached 1.0, at the price of building its own version control, hosting, review tool, language server and MCP server (annex A §4.1).

Darklang dropped its structured editor, which was about half its code (annex A §4.3).

## Decision

1. **Canonical text in Git is the source of truth.** One file per namespace, definitions in the order they were written, one format produced by a formatter with no options.
2. **The typed graph is derived from that text.** It is an index addressed by hash, kept out of Git and rebuilt from the text at any time. It is never edited on its own, so it cannot drift and needs no drift check.
3. **Agents normally read and write through the tools**, and the tools rewrite the text. People read, review and merge text with the tools they already have, and a coding agent that edits the files with its own tools is a supported path, not a violation: agents carry file tools and will use them. `trama check --fix` brings any text back to canonical form by deriving its derived parts again; it is the merge driver for `.trama` files and a step of continuous integration.
4. **A definition has a self hash, a deep hash and a signature hash** (TRAMA-02 §1). The self hash covers the name, the elaborated body and the signatures of what it uses; `base` compares it, so editing a helper does not make its callers stale unless the helper's inferred signature changes. The deep hash is over the elaborated term with names abstracted, covers what the definition uses transitively, and keys the caches of checking, law results and measurements; a type's name is part of its deep hash and a function's is not.
5. **The meaning of a file does not depend on the rest of the graph.** Canonical text writes names of the same namespace and of the prelude short, and every other name qualified (TRAMA-02 §2).
6. **The unit of change is the whole definition.** Zero drifted from node-level operations to whole-function replacement within a week (annex A §1.1).
7. **Every write carries the hash it was based on.** A stale or ill-typed write changes nothing.

## Alternatives rejected

- **A binary graph as the source** (Zero 0.3). It loses review in Git, needs a drift check between two editable representations, and was walked back in days.
- **A store with its own version control** (Unison). It works, and it means rebuilding everything Git already gives.
- **Text files edited directly by agents**, the current practice. It keeps the costs this project exists to remove.

## Consequences and risks

- Most of the benefit comes from content hashing and a semantic index, not from where the bytes live (annex A §4.4). This decision bets on that.
- A rename is not free as in a pure store: it rewrites the text of every definition that mentions the name and changes the self hash of each. The deep hash of a function or a law does not change, so no law runs again; a renamed type is a new type.
- Merge conflicts happen in text, as usual. Derived parts make Git's line merge conflict where no author's line does, so merging is done definition by definition with the derived parts erased and regenerated (TRAMA-02 §1).
- Where a definition is stored is decided by its namespace, never by the agent.
- The index has to be rebuilt fast. Rebuilding by hash with early cut-off is established practice in build systems and in incremental compilers (annex G §7.1).

## Open

One file per namespace or one file per definition. The first is easier to read; the second gives the smallest diffs and conflicts.
