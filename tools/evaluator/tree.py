"""The tree of a TRAMA text, read from `trama parse --tree` (docs/tasks/T-027)."""

import os
import re
import subprocess
from pathlib import Path

BINARY = Path(__file__).resolve().parents[2] / "target" / "release" / "trama"
SPAN = re.compile(r" (\d+:\d+)-\d+:\d+$")
STRING = re.compile(r'"((?:[^"\\]|\\.)*)"')
ESCAPE = re.compile(r"\\(?:u\{([0-9a-fA-F]+)\}|(.))")
PLAIN = {"n": "\n", "t": "\t", "r": "\r", "0": "\0"}


class ParseError(Exception):
    pass


class Node:
    __slots__ = ("kind", "text", "words", "at", "kids", "t", "slot", "aux")

    def __init__(self, kind, text, words, at):
        self.kind, self.text, self.words, self.at = kind, text, words, at
        self.kids, self.t, self.slot, self.aux = [], None, None, None

    def all(self, *kinds):
        return [k for k in self.kids if k.kind in kinds]

    def one(self, *kinds):
        return next((k for k in self.kids if k.kind in kinds), None)


def _line(line):
    span = SPAN.search(line)
    at = span.group(1) if span else None
    line = line[:span.start()] if span else line
    text = STRING.search(line)
    if text:
        value = ESCAPE.sub(lambda m: chr(int(m[1], 16)) if m[1] else PLAIN.get(m[2], m[2]), text[1])
        line = line[:text.start()] + line[text.end():]
    words = line.split()
    return Node(words[0], value if text else None, words[1:], at)


WRITTEN = re.compile(r"(?:^|(?<=[{;\s]))(?:let|var) +(\w+|\([^()\n]*\))( *: *)", re.M)


def lift(source: str) -> tuple:
    """(the text without the types written on `let` and `var`, [(line:column of the pattern, type)]).

    The trial of T-027, part 3: the grammar has no such types, so they are taken out before parsing,
    with spaces in their place, so that every other position stays what it was."""
    out, notes, at = [], [], 0
    for m in WRITTEN.finditer(source):
        if m.start() < at or '"' in source[source.rfind("\n", 0, m.start()) + 1:m.start()] or "//" in source[source.rfind("\n", 0, m.start()) + 1:m.start()]:
            continue
        end = re.compile(r" *=(?![=>])|\n|$").search(source, m.end())
        if not end.group().strip():
            continue
        start = m.start(1)
        line = source.count("\n", 0, start) + 1
        notes.append((f"{line}:{start - source.rfind(chr(10), 0, start)}", source[m.end():end.start()]))
        out += [source[at:m.end(1)], " " * (end.start() - m.end(1))]
        at = end.start()
    return "".join(out) + source[at:], notes


LEAVES = re.compile(r"(=> *)((?:return|break|continue)\b[^\n]*?)( *(?://[^\n]*)?)$", re.M)


def arms(source: str) -> str:
    """`Pattern => return x` as `Pattern => { return x }`, when the value ends on its line (the lean trial)."""
    def braced(m):
        code = STRING.sub("", m[2])
        whole = all(code.count(a) == code.count(b) for a, b in ("()", "[]", "{}"))
        return f"{m[1]}{{ {m[2]} }}{m[3]}" if whole else m[0]
    return LEAVES.sub(braced, source)


HALVED = re.compile(r"[\w)\]] *// *(\d[\w.]*|[a-z_][\w.]*)(?: *[)\]},]| +[-+*/%<>=&|]+ +[\w(].*)?[ )\]},]*$")


def halved(source: str):
    """Refuse `x // 2`, which would be read as `x` and a comment: a wrong result with no word said.
    A comment of one word is refused only when the word is a name of the text."""
    for number, line in enumerate(source.split("\n"), 1):
        m = HALVED.search(STRING.sub(lambda s: "_" * len(s[0]), line))
        if m and (m[1][0].isdigit() or re.search(rf"\b(?:let|var) +{re.escape(m[1])}\b|\b{re.escape(m[1])} *:", source)):
            raise ParseError(f"error T1001 {number}:{line.index('//') + 1} `//` starts a comment, so this would not divide: write `div(a, b)`")


def parse_typed(source: str) -> Node:
    """The tree of a text that may write the type of a `let` or a `var`: its Binding has it in `aux`."""
    if os.environ.get("TRAMA_TRIAL") in ("lean", "lean-nat", "hebra-lib", "hebra-long"):
        source = arms(source)
    if os.environ.get("TRAMA_TRIAL") == "hebra-long":
        halved(source)
    text, notes = lift(source)
    tree, types = parse(text), {}
    for at, written in notes:
        try:
            types[at] = parse(f"fn t(x: {written}) -> Int = 0\n").kids[0].one("Param").kids[1]
        except ParseError:
            raise ParseError(f"error T1001 {at} `{written}` is not a type") from None
        relocate(types[at], at)
    waiting = [tree]
    while waiting:
        node = waiting.pop()
        waiting += node.kids
        if node.kind == "Binding":
            node.aux = types.get(node.kids[0].at)
    return tree


def relocate(node: Node, at: str):
    node.at = at
    for kid in node.kids:
        relocate(kid, at)


# Words TRAMA reserves for what Hebra does not have. In the trial they are names: the parser is given a
# stand-in of the same length, so positions hold, and its answer is turned back.
FREED = {"plan": "zq4n", "tool": "zq4l"} if os.environ.get("TRAMA_TRIAL") in ("hebra-lib", "hebra-long") else {}


def swap(text: str, words: dict) -> str:
    return re.sub(r"\b(" + "|".join(words) + r")\b", lambda m: words[m.group(0)], text) if words else text


def parse(source: str) -> Node:
    if not BINARY.exists():
        raise SystemExit("target/release/trama is not built: run `cargo build --release`.")
    done = subprocess.run([str(BINARY), "parse", "--tree", "-"], input=swap(source, FREED), capture_output=True, text=True, encoding="utf-8")
    done.stdout = swap(done.stdout, {b: a for a, b in FREED.items()})
    if done.returncode != 0:
        raise ParseError("\n".join(l for l in done.stdout.split("\n") if l.startswith("error ")) or done.stderr[:500])
    stack = []
    for raw in done.stdout.split("\n"):
        if not raw.strip():
            continue
        depth = (len(raw) - len(raw.lstrip(" "))) // 2
        node = _line(raw.strip())
        del stack[depth:]
        if stack:
            stack[-1].kids.append(node)
        stack.append(node)
    return stack[0]
