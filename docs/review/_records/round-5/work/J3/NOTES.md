# J3 working notes (round 5)

Read so far: brief, README, TRAMA-00/01/02, ADR 0003/0004/0005/0006/0008/0018/0019, examples, check_examples.py, annex C section 1, second round, skill.

Web (11 of 12 used):
- Swift book, Declarations "In-Out Parameters" (raw source on GitHub, swiftlang/swift-book): copy-in copy-out; do not rely on by-reference; no access to original during call; same value to two in-out params not allowed; capturing closure must be nonescaping.
- Swift book, Memory Safety: long-term write access for the whole call, begins AFTER non-in-out args are evaluated; overlapping struct fields allowed only for locals not captured by escaping closure.
- Swift forums, McCall, "Clarifying the semantics of abnormally terminating a storage access": on a throw, partial mutations of stored memory remain.
- Mojo ownership page (mojolang.org/docs/manual/values/ownership): `mut` = optimized replacement for copy+return; argument exclusivity is a compile error, also mut vs immutable ref of same value; not enforced for trivial register types.
- Hylo tour, functions: inout args must be unique (`offset_inout(&v, by: v)` is an error, fix `v.copy()`); valid at entry and exit; "move-in/move-out"; inout and sink inter-definable.
- Rust nomicon, exception safety: after a panic a structure may be observed logically inconsistent but safe.
- Futhark language reference 3.11: `*` consuming parameter, static alias analysis, use-after-consume is a compile error.

Key conclusions so far: see adr-0019-rules.md, cases.md, adversarial/ (written next).
