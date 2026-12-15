# ADR-0021 — Using a target's ecosystem

Date: 2026-12-14 · Status: **open** · Decider: the creator · Based on: [TRAMA-00](../TRAMA-00-Principles-and-Scope.md) ("What it is"); [ADR-0018](0018-one-notation-translated.md); [ADR-0005](0005-inferred-effects-and-pinned-tools.md).

## Context

- **A repository written in TRAMA has to reach the outside**: a network, files, a database, a screen. None of that is in the language, and all of it exists in the ecosystem of whatever TRAMA is translated to.
- **A language that is translated lives or dies by this.** The ones that are used for real programs each have a way to declare what exists on the other side; the ones that do not stay toys.
- **TRAMA already has the shape for it.** A `tool` definition is a function that exists elsewhere, with a signature, effects and failures stated in TRAMA ([ADR-0005](0005-inferred-effects-and-pinned-tools.md)). An outside function of the target is the same thing.
- **It pulls against being free of any target**: a program that names a Rust library runs on one target.

## Questions to decide

1. **The form of a declaration**: an outside function with a signature, its effects and its failures, and the name it has in each target.
2. **What may cross**: values only, since nothing in TRAMA is shared or aliased; what happens to a function passed outwards; how a failure or a panic of the other side arrives.
3. **Who writes the declarations**: by hand; generated from what a target publishes about a library's types; or by an agent reading documentation, with the result reviewed.
4. **Trust.** The effects of an outside function are claimed, not derived. They are asserted text, and a wrong claim breaks what the row promises.
5. **Portability**: a small standard set of capabilities (network, files, time, randomness) with an implementation per target, so that most programs name no target; and raw declarations for the rest, which tie a program to one.
6. **Waiting.** Most of what is outside is asynchronous, and the language has no notion of it yet.
7. **The project**: modules, the build command, what is committed (the translation is an output and is not), and how a failure at run time is reported with TRAMA's names and positions.

## Not decided here

Everything. This record exists so that the question is not discovered at stage 2. How other translated languages answer it (declarations of outside functions, an expected interface with one actual implementation per target, typed ports) is to be read at their sources before a proposal is written.
