#!/usr/bin/env python3
"""Compares the Rust lexer with the reference lexer of tools/check_examples.py, token by token.

The inputs are every sample `check_examples.py` checks, every probe of
docs/research/data/census/probes, the edges below, and 10,000 mutants of all of them made with a fixed
seed at the level of characters: delete one, duplicate one, swap two neighbours, or insert one drawn from every character
that appears in a sample or a probe, plus a few that sit on the edges between kinds of token. The
reference runs in this process; `trama lex --batch` runs once for all of them. Two results agree when
they have the same tokens, with the same kind, text, line, column and `newline_before`, or an error with
the same code at the same line and column.

Usage: python3 tools/check_lexer.py [repo_root] [--bin PATH]
The binary defaults to target/release/trama (build it with `cargo build --release`).
Exit code: 0 if every input agrees, 1 otherwise, 2 if the binary cannot be run.
"""
from __future__ import annotations

import json
import pathlib
import random
import subprocess
import sys
import unicodedata

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import check_examples  # noqa: E402
import grammar_cases  # noqa: E402

SEED = 20260
MUTANTS = 10_000
EXTRA = ['"', "\\", "@", "?", ".", "7", "\n", "é", "٣"]
SHOWN = 20

# Texts on the edges between kinds of token, from TRAMA-01 §2 and the behaviours T-002 lists as easy
# for a port to miss. No sample or probe exercises most of them, and a single edit of one rarely
# makes them: without these, a lexer that read a float after a dot, or a hash before a letter,
# passed this check (T-002, step 9).
EDGES = [
    "a.0.1", "pair.0.1.2", "x. 0.5", "x.05", "t.05s", "x.5s", "1.5s", "x.1e5",
    "5min", "5minx", "5ms_", "5mins", "1_s", "1__", "250ms 30d 2h 1s", "7m", "3hd",
    "@7c1e", "@abcx", "@abc", "@abcdef12", "@ABCD", "@7c1e_", "@7c1e.x", "@@abcd",
    "1e5", "1.", "1.e5", "1.5e", "1.5e+3", "1.0e-5", "1.5E3", "1._5", "1.5_e3", "1.5e+", "2.5e3x",
    "a\rb", "a\r\nb", "a\n\n  b", "\t\r \n",
    "/// doc\nx", "x // c\ny", "a//b", "a/ /b", "//", "///",
    "x = \u0663", "x = \"abc", "\"a\\\nb\"", "\"\\\"", "\"\\u{41}\" \"\\u{}\"", "\"\\u{D800}\"",
    "\"\\u{110000}\"", "\"\\u{10FFFF}\"", "\"\\u{1234567}\"", "\"\\u41\"", "\"\\x41\"", "\"\\xZ1\"",
    "\"\\q\"", "\"\\{\\}\\r\\t\\n\"", "\"\\\u00e9\"", "\"\u00e9\\x41\"",
    "a--b", "a -> b", "x-=1", "-->", "a- -b", "- -1",
    "017", "0_1", "05.5s", "0x10", "0", "0.5", "00", "0.05", "x.007",
    "?x ?_a ?A ? ?fn", "fn let Some T_x _ __", "|> || | &", "a&&b", "a & b", "=> == = ! !=",
    "+= -= *= /= %", "a $ b", "a ~ b", "a ' b", "a ` b", "\u00e9", "\u00a0", "",
    "\"a\u2028b\"", "\"a\u2029b\u0085c\"", "x \u2028", "\"\\\u2028\"",
    "@abcd_", "@abcdx", "@deadline", "1e5", "1E+5", "1e", "1e+", "x.1_0", "1_", "1__0", "1_000.0_1", "1.5_",
    "1.5s", "0x10", "\ufeffx", "x\ufeff", "a\rb", "// a\rb", "// a\r", "// a\r\n", "\r", "\r\r\n",
]
# Every character of Cf, every control character and both separators, raw in a string and in a comment, so
# that the two tables of Cf, and the rules over them, are compared character by character.
EDGES += [text for c in sorted({chr(cp) for low, high in check_examples.FORMAT for cp in range(low, high + 1)}
                               | {chr(cp) for cp in [*range(0x20), *range(0x7F, 0xA0), 0x2028, 0x2029]})
          for text in (f'"a{c}b"', f"// a{c}b\nx")]
EDGES += [text for _, text, _ in grammar_cases.CASES]


def reference(text: str):
    try:
        tokens = check_examples.tokenize(text)
    except check_examples.SyntaxProblem as problem:
        return ("error", problem.code, problem.line, problem.col)
    return ("tokens", [(t.kind, t.text, t.line, t.col, t.newline_before) for t in tokens])


def rust(record: dict):
    if "error" in record:
        error = record["error"]
        return ("error", error["code"], error["line"], error["column"])
    return ("tokens", [tuple(t) for t in record["tokens"]])


def mutate(rng: random.Random, text: str, alphabet: list[str]) -> str:
    op = rng.randrange(4)
    if not text:
        return rng.choice(alphabet)
    i = rng.randrange(len(text))
    if op == 0:
        return text[:i] + text[i + 1 :]
    if op == 1:
        return text[:i] + text[i] + text[i:]
    if op == 2 and len(text) > 1:
        i = min(i, len(text) - 2)
        return text[:i] + text[i + 1] + text[i] + text[i + 2 :]
    return text[:i] + rng.choice(alphabet) + text[i:]


def first_difference(want, got) -> str:
    if want[0] != got[0]:
        return f"reference {describe(want)}, rust {describe(got)}"
    if want[0] == "error":
        return f"{want[1]} at {want[2]}:{want[3]} in the reference, {got[1]} at {got[2]}:{got[3]} in rust"
    for i, (a, b) in enumerate(zip(want[1], got[1])):
        if a != b:
            return f"token {i}: reference {a}, rust {b}"
    return f"{len(want[1])} tokens in the reference, {len(got[1])} in rust"


def describe(result) -> str:
    return f"{result[1]} at {result[2]}:{result[3]}" if result[0] == "error" else f"{len(result[1])} tokens"


def format_table_problems() -> list[str]:
    """The table of Cf against Python's own. Python's Unicode must be the version the table names: the
    Python of docs/eval/protocol.json, which CI uses, so that a change to the table is always compared."""
    if unicodedata.unidata_version != check_examples.UNICODE_VERSION:
        return [f"the table of Cf is for Unicode {check_examples.UNICODE_VERSION} and this Python has "
                f"{unicodedata.unidata_version}: run it with the Python of docs/eval/protocol.json"]
    want = {cp for cp in range(0x110000) if unicodedata.category(chr(cp)) == "Cf"}
    have = {cp for low, high in check_examples.FORMAT for cp in range(low, high + 1)}
    return [f"Cf: U+{cp:04X} is {'missing from' if cp in want else 'wrongly in'} the table" for cp in sorted(want ^ have)]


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

    samples = [(f"sample {label}", text) for label, text, _ in check_examples.collect_samples(root)]
    probes = [(f"probe {p.name}", p.read_text(encoding="utf-8"))
              for p in sorted((root / "docs/research/data/census/probes").glob("*.probe"))]
    edges = [(f"edge {n}", text) for n, text in enumerate(EDGES)]
    seeds = [text for _, text in samples + probes + edges]
    alphabet = sorted(set("".join(seeds)) | set(EXTRA))
    rng = random.Random(SEED)
    mutants = [(f"mutant {n}", mutate(rng, rng.choice(seeds), alphabet)) for n in range(MUTANTS)]
    inputs = samples + probes + edges + mutants

    batch = "".join(json.dumps({"id": i, "text": text}) + "\n" for i, (_, text) in enumerate(inputs))
    run = subprocess.run([str(binary), "lex", "--batch"], input=batch, capture_output=True, text=True,
                         encoding="utf-8")
    if run.returncode not in (0, 1):
        print(f"`trama lex --batch` failed with exit code {run.returncode}: {run.stderr.strip()}")
        return 2
    # Split on `\n` only: `splitlines` also splits on U+2028, U+0085 and others, which JSON leaves raw.
    records = {r["id"]: r for r in map(json.loads, filter(None, run.stdout.split("\n")))}

    differences = format_table_problems()
    for i, (label, text) in enumerate(inputs):
        want = reference(text)
        got = rust(records[i]) if i in records else ("missing",)
        if want != got:
            reason = "no answer from rust" if got == ("missing",) else first_difference(want, got)
            differences.append(f"{label}: {reason}; text {text!r:.200}")
    for line in differences[:SHOWN]:
        print(f"DIFF {line}")
    if len(differences) > SHOWN:
        print(f"... and {len(differences) - SHOWN} more")
    print(f"{len(samples)} samples, {len(probes)} probes, {len(edges)} edges and {len(mutants):,} mutants compared, "
          f"{len(differences)} different")
    return 1 if differences else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
