#!/usr/bin/env python3
"""Round 12: split TRAMA functions into the parts a card would show.

Usage: python3 -I trama_defs.py REPO_ROOT > trama_defs.jsonl

For every top-level `fn` in the .trama files of the repository (outside research/claude),
writes one JSON line with the text of each part:

  doc     the `///` lines right above it
  header  the signature as written: name, parameters, return type, effect row
  body    everything after the header
  laws    the laws in the same file whose text calls the function by its short name,
          each as {name, text, params, example}; `example` is true when the law has no
          parameters and every call of the function in it has no empty literal
          ([], "", [:]), the rule of ADR-0010 decision 5 read as narrowly as it is written

The split is by lines and brackets, not by the grammar. A definition that appears with the
same text in several files is written once.
"""
import json
import pathlib
import re
import sys

root = pathlib.Path(sys.argv[1])
TOP = re.compile(r"^(fn|law|type|tool|plan|let|const)\b")


def items(text):
    """Top-level items with their doc lines: (doc, first_line_index, lines)."""
    lines = text.split("\n")
    out, doc, cur = [], [], None
    for line in lines:
        if line.startswith("///"):
            if cur:
                out.append(cur)
                cur = None
            doc.append(line)
        elif TOP.match(line):
            if cur:
                out.append(cur)
            cur = {"doc": doc, "lines": [line]}
            doc = []
        elif line.startswith("//") or (line.strip() and not line[0].isspace() and line[0] not in ")}]"):
            # a comment or a statement at column 0 ends the item
            if cur:
                out.append(cur)
                cur = None
            doc = []
        elif cur is not None:
            cur["lines"].append(line)
    if cur:
        out.append(cur)
    for it in out:
        while it["lines"] and not it["lines"][-1].strip():
            it["lines"].pop()
    return out


def split_header(text):
    """Cut a fn item into header and body: after the parameters, an optional `-> T` and
    an optional `! {...}`, the header ends at ` =` or ` {`."""
    i = text.index("(")
    depth = 0
    for j in range(i, len(text)):
        if text[j] in "([":
            depth += 1
        elif text[j] in ")]":
            depth -= 1
            if depth == 0:
                break
    k = j + 1
    depth = 0
    while k < len(text):
        c = text[k]
        if text.startswith(" ! {", k):
            k = text.index("}", k) + 1
            continue
        if c in "([":
            depth += 1
        elif c in ")]":
            depth -= 1
        elif depth == 0 and (text.startswith(" =", k) or text.startswith(" {", k)):
            if text.startswith(" =", k):
                return text[:k], text[k + 2:].lstrip(" ")
            return text[:k], text[k + 1:]
        k += 1
    raise ValueError("no end of header: " + text[:80])


EMPTY = re.compile(r"\[\]|\"\"|\[:\]")


def calls(text, short):
    """The argument texts of every call `short(...)` in text."""
    out = []
    for m in re.finditer(r"(?<![\w.])" + re.escape(short) + r"\(", text):
        depth, k = 0, m.end() - 1
        for k in range(m.end() - 1, len(text)):
            if text[k] == "(":
                depth += 1
            elif text[k] == ")":
                depth -= 1
                if depth == 0:
                    break
        out.append(text[m.end():k])
    return out


seen = set()
files = sorted((p for p in root.rglob("*.trama") if "research/claude" not in p.as_posix()),
               key=lambda p: (not p.relative_to(root).as_posix().startswith("spec/"), p.as_posix()))
# spec files first, so that a definition copied into a review record counts under spec
for f in files:
    rel = f.relative_to(root).as_posix()
    its = items(f.read_text(encoding="utf-8"))
    laws = []
    for it in its:
        if it["lines"][0].startswith("law "):
            text = "\n".join(it["lines"])
            name = re.match(r"law ([\w.]+)", text).group(1)
            params = not re.match(r"law [\w.]+\(\)", text)
            laws.append({"name": name, "text": text, "params": params})
    for it in its:
        if not it["lines"][0].startswith("fn "):
            continue
        text = "\n".join(it["lines"])
        name = re.match(r"fn ([\w.]+)", text).group(1)
        short = name.split(".")[-1]
        try:
            header, body = split_header(text)
        except ValueError as e:
            print(f"skip {rel}: {e}", file=sys.stderr)
            continue
        mine = []
        for law in laws:
            cs = calls(law["text"].split("=", 1)[1] if "=" in law["text"] else law["text"], short)
            if not cs:
                continue
            example = (not law["params"]) and all(not EMPTY.search(c) and c.strip() for c in cs)
            mine.append({**law, "example": example})
        doc = "\n".join(it["doc"])
        key = (doc, text, tuple(l["text"] for l in mine))
        if key in seen:
            continue
        seen.add(key)
        group = "spec/examples" if rel.startswith("spec/examples") else (
            "spec/cases" if rel.startswith("spec/cases") else "review records")
        print(json.dumps({"file": rel, "group": group, "name": name, "doc": doc,
                          "header": header, "body": body, "laws": mine}))
