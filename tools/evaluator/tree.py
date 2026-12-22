"""The tree of a TRAMA text, read from `trama parse --tree` (docs/tasks/T-027)."""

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


def parse(source: str) -> Node:
    if not BINARY.exists():
        raise SystemExit("target/release/trama is not built: run `cargo build --release`.")
    done = subprocess.run([str(BINARY), "parse", "--tree", "-"], input=source, capture_output=True, text=True, encoding="utf-8")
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
