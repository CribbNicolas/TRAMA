#!/usr/bin/env python3
"""Compares the Rust parser with the reference parser of tools/check_examples.py, and checks that the
tree loses nothing (T-003).

The inputs are every sample `check_examples.py` checks, every probe of docs/research/data/census/probes,
the edges below, and 10,000 mutants made with a fixed seed at the level of tokens, from the
reference's tokens of every sample and probe that parses: delete a token, duplicate one, swap two
neighbours, replace one with a token drawn from any sample or probe, or move a line break to before
or after a token. A mutant keeps the original spacing. The reference runs in this process; `trama parse --batch` runs once for all.

Five counts must be zero:
  verdict    the two parsers disagree on whether the text parses;
  position   both reject it, and the first diagnostic is at another line or column;
  shape      both accept it, and they read its expressions differently: the reference builds a small
             tuple for each, and every one it reads at the lowest binding power is compared, in the
             order it finishes them, with the Rust tree projected onto what the tuple keeps
             (crates/cli/src/shape.rs). A difference of precedence, of associativity or of where an
             expression ends shows here and nowhere else;
  tokens     the Rust parser accepts it, and the tokens of the printed tree differ from the text's;
  tree       parsing the printed text gives another tree, or fails.
A T1002 of the Rust parser and a RecursionError of the reference count as the same verdict, wherever
each stops: the two limits differ (crates/core/REFERENCE.md), and no input here comes near either.

Tokens are compared by kind and text, leaving out `newline_before`, `;`, and a comma before a closing
bracket, which the printer's layout decides. Two more rules, each a place where the language has two
spellings for one thing, are named here and recorded in crates/core/REFERENCE.md:
  strings by value  a string is compared by what it denotes: its text with the escapes decoded, and
                    the tokens of each interpolated expression. In a pattern a string is not read
                    for interpolations, so two strings that denote the same text when every brace is
                    taken as text are equal too. Tokens do not say whether a string is in a pattern,
                    so this holds for every string: an interpolation printed as text is caught by
                    the counts of shape and tree instead;
  leading bar       a `|` right after `=` starts the first variant of a sum, where it may be written
                    or left out when there are two variants or more; the printer always writes it.
One rule moves a position of the reference before it is compared, and is recorded there too:
  interpolation positions  a lexical error inside an interpolation is taken to be at the string.

Usage: python3 tools/check_parser.py [repo_root] [--bin PATH]
The binary defaults to target/release/trama (build it with `cargo build --release`).
Exit code: 0 if all five counts are zero, 1 otherwise, 2 if the binary cannot be run.
"""
from __future__ import annotations

import json
import pathlib
import random
import subprocess
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import check_examples  # noqa: E402

SEED = 20261
MUTANTS = 10_000
SHOWN = 20
CLOSING = {")", "]", "}"}


_interpolations = check_examples.Parser.interpolations


def _interpolations_at_the_string(self, tok):
    """The rule "interpolation positions": a lexical error inside an interpolation, which the
    reference reports at line 1 and the column within the interpolated text, is moved to the string,
    where both parsers report a syntax error inside an interpolation (crates/core/REFERENCE.md)."""
    try:
        return _interpolations(self, tok)
    except check_examples.SyntaxProblem as problem:
        if (problem.line, problem.col) != (tok.line, tok.col):
            raise check_examples.SyntaxProblem(problem.message, tok.line, tok.col) from problem
        raise


check_examples.Parser.interpolations = _interpolations_at_the_string

RECORDED: list[str] = []
_expr = check_examples.Parser.expr


def _recording_expr(self, min_bp: int = 0):
    result = _expr(self, min_bp)
    if min_bp == 0:
        RECORDED.append(shape(result))
    return result


check_examples.Parser.expr = _recording_expr


def shape(node) -> str:
    """What the reference keeps of an expression, written as crates/cli/src/shape.rs writes it."""
    kind = node[0]
    if kind == "name":
        return f"n:{node[1]}"
    if kind == "ctor":
        return f"c:{node[1]}"
    if kind in ("literal", "hole", "collection", "block", "if", "match"):
        return {"literal": "lit", "hole": "?", "collection": "coll"}.get(kind, kind)
    if kind == "field":
        return f"(. {shape(node[1])} {node[2]})"
    if kind == "call":
        args = "".join(f" {name + '=' if name else ''}{argument(value)}" for name, value in node[2])
        return f"(call {shape(node[1])}{args})"
    if kind in ("index", "with", "unary", "catch", "try", "fail", "lambda"):
        return f"({kind} {shape(node[1])})"
    if kind == "pipe":
        return f"(|> {shape(node[1])})"
    if kind == "binary":
        return f"({node[1]} {shape(node[2])} {shape(node[3])})"
    if kind in ("compare", "implies"):
        return f"({'cmp' if kind == 'compare' else kind} {shape(node[1])} {shape(node[2])})"
    if kind == "tuple":
        return "(tuple" + "".join(f" {shape(item)}" for item in node[1]) + ")"
    raise ValueError(f"no shape for {node!r}")


def argument(value) -> str:
    return f"(impl {shape(value[1])})" if value[0] == "implicit_lambda" else shape(value)


def reference(text: str):
    """("accept",) or ("reject", line, column), or ("deep",) when Python's recursion ran out.
    RECORDED holds the shapes of what it read."""
    RECORDED.clear()
    try:
        check_examples.parse(text)
    except check_examples.SyntaxProblem as problem:
        return ("reject", problem.line, problem.col)
    except RecursionError:
        return ("deep",)
    return ("accept",)


def rust(record: dict):
    if record["diagnostics"]:
        first = record["diagnostics"][0]
        if first["code"] == "T1002":
            return ("deep",)
        return ("reject", first["line"], first["column"])
    return ("accept",)


# --- edges ------------------------------------------------------------------------------------
# Expressions that put each pair of operators side by side, each prefix and postfix form beside each
# operator, and each operator at the start of a line. No sample mixes most of these, and a mutant of
# one token rarely makes them: without them, `&&` read at the power of `||`, `implies` read from the
# left and `|>` read above `+` all passed this check (T-003, step 9).

INFIX = ["||", "&&", "==", "!=", "<", "<=", ">", ">=", "+", "-", "*", "/", "%", "implies"]
OPERAND_AFTER = {"|>": "f(y)"}


def edges() -> list[str]:
    out = []
    for one in INFIX + ["|>"]:
        for two in INFIX + ["|>"]:
            b = OPERAND_AFTER.get(one, "b")
            c = OPERAND_AFTER.get(two, "c")
            out.append(f"x = a {one} {b} {two} {c}")
        b = OPERAND_AFTER.get(one, "b")
        out += [f"x = a\n{one} {b}", f"x = a {one}\n{b}", f"x = (a\n{one} {b})", f"x = -a {one} {b}",
                f"x = !a {one} {b}", f"x = fail a {one} {b}", f"x = try a {one} {b}", f"x = a {one} try {b}",
                f"x = a {one} -{b}", f"x = a {one} {b}.c", f"x = a.c {one} {b}", f"x = a {one} {b}(c)",
                f"x = a {one} {b}[c]", f"x = a {one} {b} with (c: d)", f"x = y => a {one} {b}",
                f"x = a {one} y => {b}", f"x = a catch {{ e => b }} {one} {b}",
                f"x = a {one} {b} catch {{ e => c }}", f"x = f(.a {one} {b})", f"x = f(.a, .b {one} {b})",
                f"match a {{ x if x {one} {b} => 1 }}", f"x = {b} {one} a |> g"]
    out += ["x = a implies b implies c", "x = a - b - c", "x = a / b / c", "x = a |> f |> g",
            "x = - - a", "x = !!a", "x = a.0.1", "x = try a |> f catch { e => b }",
            "x = a catch { e => b } catch { f => c }", "x = fail fail a", "x = (a, b) => a + b",
            "x = ((a, b)) => a", "x = ((a)) => a", "x = () => 1", "x = [a: b + c, d: e]",
            "x = a(b)(c)[d].e", "x = -a.b(c)", "x = a |> ?", "x = a |> b.c(d) + e",
            # A member of a number: the printer once wrote `1 .0` as `1.0` (the fresh review).
            "x = 1 .0", "x = 0 .0 .1", "x = a / -1 .0", "x = 2.5 .0", "x = 5s .0", "x = 1 .a",
            "x = (1).0", "x = 1. 0"]
    return out


# --- mutants -----------------------------------------------------------------------------------

def pieces(text: str):
    """The reference's tokens of a text, each with the spacing before it, and the spacing at the end."""
    tokens = [t for t in check_examples.tokenize(text) if t.kind != "eof"]
    starts = [0]
    for line in text.split("\n")[:-1]:
        starts.append(starts[-1] + len(line) + 1)
    out, end = [], 0
    for t in tokens:
        at = starts[t.line - 1] + t.col - 1
        out.append([text[end:at], t.text])
        end = at + len(t.text)
    return out, text[end:]


def mutate(rng: random.Random, text: str, pool: list[str]) -> str:
    toks, tail = pieces(text)
    if not toks:
        return rng.choice(pool)
    k = rng.randrange(len(toks))
    op = rng.randrange(6)
    if op == 0:
        del toks[k]
    elif op == 1:
        toks.insert(k + 1, [" ", toks[k][1]])
    elif op == 2 and len(toks) > 1:
        k = min(k, len(toks) - 2)
        toks[k][1], toks[k + 1][1] = toks[k + 1][1], toks[k][1]
    elif op == 3:
        toks[k][1] = rng.choice(pool)
    elif op == 4:
        toks[k][0] = toks[k][0] + "\n" if "\n" not in toks[k][0] else " "
    else:
        after = toks[k + 1] if k + 1 < len(toks) else None
        if after is not None:
            after[0] = "\n" if "\n" not in after[0] else " "
        else:
            tail = "\n" + tail
    return "".join(space + token for space, token in toks) + tail


# --- the comparison of tokens ------------------------------------------------------------------

def decode(body: str):
    """A string's parts: ("text", decoded) and ("expr", tokens), as the reference splits them."""
    parts, text, i = [], [], 0
    while i < len(body):
        ch = body[i]
        if ch == "\\":
            nxt = body[i + 1]
            if nxt == "u":
                end = body.index("}", i)
                text.append(chr(int(body[i + 3 : end], 16)))
                i = end + 1
                continue
            text.append({"n": "\n", "t": "\t", "r": "\r"}.get(nxt, nxt))
            i += 2
            continue
        if ch == "{":
            depth, j = 1, i + 1
            while j < len(body) and depth:
                if body[j] == "\\":
                    j += 1
                elif body[j] == "{":
                    depth += 1
                elif body[j] == "}":
                    depth -= 1
                j += 1
            if depth == 0:
                try:
                    inner = significant(check_examples.tokenize(body[i + 1 : j - 1]))
                except check_examples.SyntaxProblem:
                    inner = None
                if inner is not None:
                    if text:
                        parts.append(("text", "".join(text)))
                        text = []
                    parts.append(("expr", inner))
                    i = j
                    continue
        text.append(ch)
        i += 1
    if text:
        parts.append(("text", "".join(text)))
    return parts


class String:
    """A string token, compared by value (the rule "strings by value")."""

    def __init__(self, body: str):
        self.parts = decode(body)
        self.text = plain(body)

    def __eq__(self, other) -> bool:
        return isinstance(other, String) and (self.parts == other.parts or self.text == other.text)

    def __repr__(self) -> str:
        return f"string {self.parts!r}"


def plain(body: str) -> str:
    """A string's text with every brace taken as text, as in a pattern."""
    out, i = [], 0
    while i < len(body):
        if body[i] == "\\":
            if body[i + 1] == "u":
                end = body.index("}", i)
                out.append(chr(int(body[i + 3 : end], 16)))
                i = end + 1
                continue
            out.append({"n": "\n", "t": "\t", "r": "\r"}.get(body[i + 1], body[i + 1]))
            i += 2
            continue
        out.append(body[i])
        i += 1
    return "".join(out)


def significant(tokens) -> list:
    """The tokens that the layout does not decide, in the form they are compared in."""
    tokens = [t for t in tokens if t.kind != "eof"]
    out = []
    for n, t in enumerate(tokens):
        if t.kind == "op" and t.text == ";":
            continue
        if t.kind == "op" and t.text == "," and n + 1 < len(tokens) and tokens[n + 1].text in CLOSING:
            continue
        if t.kind == "op" and t.text == "|" and out and out[-1] == ("op", "="):
            continue  # the leading bar of a sum
        if t.kind == "string":
            out.append(String(t.text[1:-1]))
            continue
        out.append((t.kind, t.text))
    return out


def tokens_differ(text: str, printed: str) -> str | None:
    want = significant(check_examples.tokenize(text))
    try:
        got = significant(check_examples.tokenize(printed))
    except check_examples.SyntaxProblem as problem:
        return f"the printed text does not lex: {problem.message}"
    for i, (a, b) in enumerate(zip(want, got)):
        if a != b:
            return f"token {i}: {a} in the text, {b} printed"
    if len(want) != len(got):
        return f"{len(want)} tokens in the text, {len(got)} printed"
    return None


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
    edge_texts = [(f"edge {n}", text) for n, text in enumerate(edges())]
    seeds = [text for _, text in samples + probes if reference(text) == ("accept",)]
    pool = sorted({t.text for text in seeds for t in check_examples.tokenize(text) if t.kind != "eof"})
    rng = random.Random(SEED)
    mutants = [(f"mutant {n}", mutate(rng, rng.choice(seeds), pool)) for n in range(MUTANTS)]
    inputs = samples + probes + edge_texts + mutants

    batch = "".join(json.dumps({"id": i, "text": text}) + "\n" for i, (_, text) in enumerate(inputs))
    run = subprocess.run([str(binary), "parse", "--batch"], input=batch, capture_output=True, text=True,
                         encoding="utf-8")
    if run.returncode not in (0, 1):
        print(f"`trama parse --batch` failed with exit code {run.returncode}: {run.stderr.strip()}")
        return 2
    records = {r["id"]: r for r in map(json.loads, filter(None, run.stdout.split("\n")))}

    found = {"verdict": [], "position": [], "shape": [], "tokens": [], "tree": []}
    for i, (label, text) in enumerate(inputs):
        if i not in records:
            found["verdict"].append(f"{label}: no answer from rust")
            continue
        record = records[i]
        want, got = reference(text), rust(record)
        if want[0] != got[0]:
            found["verdict"].append(f"{label}: reference {want}, rust {got}; text {text!r:.200}")
        elif want != got:
            found["position"].append(f"{label}: reference {want[1]}:{want[2]}, rust {got[1]}:{got[2]} "
                                     f"{record['diagnostics'][0]['message']!r}; text {text!r:.200}")
        if got == ("accept",) and want == got and RECORDED != record["shapes"]:
            at = next((n for n, (a, b) in enumerate(zip(RECORDED, record["shapes"])) if a != b),
                      min(len(RECORDED), len(record["shapes"])))
            mine = record["shapes"][at] if at < len(record["shapes"]) else "nothing"
            theirs = RECORDED[at] if at < len(RECORDED) else "nothing"
            found["shape"].append(f"{label}: expression {at}: reference {theirs}, rust {mine}; text {text!r:.200}")
        if got == ("accept",):
            reason = tokens_differ(text, record["printed"])
            if reason:
                found["tokens"].append(f"{label}: {reason}; printed {record['printed']!r:.300}")
            if record["reparsed"] != "same":
                found["tree"].append(f"{label}: the printed text {record['reparsed']}; printed {record['printed']!r:.300}")

    status = 0
    for name, lines in found.items():
        for line in lines[:SHOWN]:
            print(f"{name.upper()} {line}")
        if len(lines) > SHOWN:
            print(f"... and {len(lines) - SHOWN} more of {name}")
        status |= bool(lines)
    accepted = sum(1 for i in records if not records[i]["diagnostics"])
    print(f"{len(samples)} samples, {len(probes)} probes, {len(edge_texts)} edges and {len(mutants):,} mutants "
          f"({accepted:,} parse): "
          + ", ".join(f"{len(lines)} differences of {name}" for name, lines in found.items()))
    return status


if __name__ == "__main__":
    sys.exit(main(sys.argv))
