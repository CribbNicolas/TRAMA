#!/usr/bin/env python3
"""The pass over names (T-005), checked without a reference to compare with.

1. **Clean**: the canonical programs of spec/examples, read together as one program, and
   spec/cases/cases.trama resolve with no diagnostic. triage.trama calls external tools; their
   catalogue is the `tool` and `type` lines of its own comment, which are read as a text of their own.
2. **Every use is seen**, in two ways. Each node of the tree that uses a name, as `trama parse
   --tree` lists them (a walk of its own, in the printer), must be covered by a use in the pass's
   table: a node the pass never walked into has none. Then each use of the table (a field
   excepted, which is the checker's; `x.f(a)` is not a mere field) is replaced in turn by a name that exists nowhere; the pass
   must report exactly one T2002, at that span, and no other error.
3. **Every definition matters**: each definition is blanked out in turn; the pass must report
   T2002 at each of its uses, and at nothing else.
4. **Every sample**: the pass runs over every sample that tools/check_examples.py reads, each alone,
   and fails on every code but T2002 and T2006. Most samples are fragments that use definitions
   not shown, so an unknown name or an unread binding is no finding there; any other code is. The table of
   cases of the pass (crates/core/tests/names) is left out: its diagnostics are meant, and
   `cargo test` checks them.

Usage: python3 tools/check_names.py [ROOT] [--bin PATH]   (the binary defaults to
target/release/trama; build it with `cargo build --release`)
"""

from __future__ import annotations

import json
import pathlib
import re
import subprocess
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import check_examples  # noqa: E402

CANONICAL = ["kernel.trama", "settings.trama", "shop.trama", "triage.trama", "stage3/plans.trama"]
CATALOGUE_LINE = re.compile(r"^//\s+((?:tool|type) .*)$")
FRESH = "zzqx"
# The table of cases of the pass, whose diagnostics are meant and checked by `cargo test`.
CASES = "crates/core/tests/names/"
# The nodes of the outline that use a name, with their span.
USE_NODE = re.compile(r"^\s*(Reference|Constructor|Member|LeadingMember|NamedType|ConstructorPattern|Stage)\b"
                      r".* (\d+):(\d+)-(\d+):(\d+)$")
# Names that spec/cases/cases.trama calls and the prelude does not have: proposals of the cases
# (its header says so) that T-004 did not take. Each is a question for the creator, in
# docs/review/IDEAS.md; until it is settled, its T2002 is expected and nothing else is.
PROPOSED = {"floor", "ceil", "trunc", "is_fail"}


def catalogue(text: str) -> str:
    """The `tool` and `type` lines of a script's comment: the catalogue it calls."""
    return "\n".join(m.group(1) for line in text.splitlines() if (m := CATALOGUE_LINE.match(line)))


def offset(text: str, line: int, column: int) -> int:
    """The index in `text` of a line and a column, both counted from 1, columns in characters."""
    start = 0
    for _ in range(line - 1):
        start = text.index("\n", start) + 1
    return start + column - 1


def run(binary: pathlib.Path, texts: list[str]) -> list[dict]:
    batch = "".join(json.dumps({"id": i, "text": t}) + "\n" for i, t in enumerate(texts))
    done = subprocess.run([str(binary), "names", "--batch"], input=batch, capture_output=True,
                          text=True, encoding="utf-8")
    if done.returncode not in (0, 1):
        raise SystemExit(f"`trama names --batch` failed with exit code {done.returncode}: {done.stderr.strip()}")
    records = {r["id"]: r for r in map(json.loads, filter(None, done.stdout.split("\n")))}
    return [records[i] for i in range(len(texts))]


def covered(node: tuple, spans: list[tuple]) -> bool:
    """Whether a use covers a node: it contains the node, or lies in it from its start or up to its
    end (a stage's name and not its arguments; a field and not its subject)."""
    (a, b) = node[:2], node[2:]
    for u in spans:
        (c, d) = u[:2], u[2:]
        if c <= a and b <= d:
            return True
        if a <= c and d <= b and (c == a or d == b):
            return True
    return False


def outline_nodes(binary: pathlib.Path, text: str) -> list[tuple[str, tuple]]:
    done = subprocess.run([str(binary), "parse", "--tree", "-"], input=text, capture_output=True,
                          text=True, encoding="utf-8")
    nodes = []
    for line in done.stdout.splitlines():
        if m := USE_NODE.match(line):
            nodes.append((m.group(1), tuple(int(m.group(i)) for i in range(2, 6))))
    return nodes


def where(labels: list[tuple[int, str]], line: int) -> str:
    """A line of the joined program as `file:line`."""
    first, name = max((s, n) for s, n in labels if s <= line)
    return f"{name}:{line - first + 1}"


def shown(d: dict) -> str:
    return f"{d['code']} {d['span'][0]}:{d['span'][1]} {d['message']}"


def main(argv: list[str]) -> int:
    args = argv[1:]
    binary = None
    if "--bin" in args:
        at = args.index("--bin")
        binary = pathlib.Path(args[at + 1])
        del args[at : at + 2]
    root = pathlib.Path(args[0] if args else ".").resolve()
    binary = binary or root / "target/release/trama"
    if not binary.exists():
        print(f"{binary} does not exist; build it with `cargo build --release`")
        return 2

    # The canonical programs as one text, with the catalogue of the script after them.
    parts, labels, line = [], [], 1
    for name in CANONICAL:
        text = (root / "spec/examples" / name).read_text(encoding="utf-8").rstrip("\n")
        labels.append((line, name))
        parts.append(text)
        line += text.count("\n") + 1
    labels.append((line, "the catalogue of triage.trama"))
    parts.append(catalogue((root / "spec/examples/triage.trama").read_text(encoding="utf-8")))
    program = "\n".join(parts) + "\n"
    cases = (root / "spec/cases/cases.trama").read_text(encoding="utf-8")
    base, cases_record = run(binary, [program, cases])
    failures = 0

    # 1. Clean.
    for label, record in (("the canonical programs", base), ("spec/cases/cases.trama", cases_record)):
        if "parse" in record:
            print(f"{label} do not parse: " + "; ".join(map(shown, record["parse"])))
            return 1
        known = [d for d in record["diagnostics"] if record is cases_record and d["code"] == "T2002"
                 and d["message"].split("`")[1] in PROPOSED]
        found = [d for d in record["diagnostics"] if d not in known]
        for d in found:
            at = where(labels, d["span"][0]) if record is base else f"cases.trama:{d['span'][0]}"
            print(f"  {label}: {at} {shown(d)}")
        failures += len(found)
        names = sorted({d["message"].split("`")[1] for d in known})
        print(f"{label}: {len(found)} diagnostics"
              + (f"; {len(known)} T2002 expected, on the proposed names {', '.join(names)}" if known else ""))

    # 2. Every use is seen: every node that uses a name has a use, and every use is reported.
    spans = [tuple(u[0]) for u in base["uses"]]
    nodes = outline_nodes(binary, program)
    unseen = [(kind, span) for kind, span in nodes if not covered(span, spans)]
    for kind, span in unseen:
        print(f"  not walked: {kind} at {where(labels, span[0])}:{span[1]}")
    print(f"every node: {len(nodes)} nodes that use a name, {len(unseen)} not in the table")
    failures += len(unseen)
    uses = [u for u in base["uses"] if u[3] != "field"]
    mutants = []
    for (line, col, end_line, end_col), name, _called, _what in uses:
        start, end = offset(program, line, col), offset(program, end_line, end_col)
        fresh = FRESH.capitalize() if name[:1].isupper() else FRESH
        mutants.append(program[:start] + fresh + program[end:])
    missed = 0
    for ((line, col, _, _), name, _, what), record in zip(uses, run(binary, mutants)):
        found = [d for d in record.get("diagnostics", []) if d["code"] == "T2002"]
        others = [d for d in record.get("diagnostics", []) if d["code"] != "T2002" and d["level"] == "error"]
        expected = [line, col, line, col + len(FRESH)]
        if "parse" in record or len(found) != 1 or found[0]["span"] != expected or others:
            missed += 1
            got = "; ".join(map(shown, record.get("parse", []) + found + others)) or "nothing"
            print(f"  missed: {where(labels, line)} `{name}` ({what}): {got}")
    print(f"every use: {len(uses)} uses mutated, {missed} missed")
    failures += missed

    # 3. Every definition matters.
    definitions = base["definitions"]
    blanked = []
    for (line, col, end_line, end_col), _ in definitions:
        start, end = offset(program, line, col), offset(program, end_line, end_col)
        blanked.append(program[:start] + re.sub(r"[^\n]", " ", program[start:end]) + program[end:])
    wrong = 0
    for ((span, qualified), record) in zip(definitions, run(binary, blanked)):
        targets = {f"definition {qualified}"}
        expected = sorted(u[0][:2] for u in base["uses"]
                          if u[3] in targets or u[3].startswith(f"variant {qualified}."))
        got = sorted(d["span"][:2] for d in record.get("diagnostics", []) if d["code"] == "T2002")
        others = [d for d in record.get("diagnostics", []) if d["code"] != "T2002" and d["level"] == "error"]
        if "parse" in record or got != expected or others:
            wrong += 1
            print(f"  wrong: removing `{qualified}` gave T2002 at {got}, expected {expected}"
                  + (f"; also {'; '.join(map(shown, others))}" if others else ""))
    print(f"every definition: {len(definitions)} definitions removed, {wrong} wrong")
    failures += wrong

    # 4. Every sample.
    samples = [(label, text) for label, text, must_parse in check_examples.collect_samples(root)
               if must_parse and not label.startswith(CASES)]
    counts: dict[str, int] = {}
    unbound = 0
    for (label, _), record in zip(samples, run(binary, [t for _, t in samples])):
        for d in record.get("diagnostics", []):
            counts[d["code"]] = counts.get(d["code"], 0) + 1
            if d["code"] not in ("T2002", "T2006"):
                unbound += 1
                print(f"  {label}: {shown(d)}")
    others = ", ".join(f"{code} {n}" for code, n in sorted(counts.items()) if code in ("T2002", "T2006"))
    print(f"every sample: {len(samples)} samples, {unbound} findings" + (f" (and, in fragments: {others})" if others else ""))
    failures += unbound

    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
