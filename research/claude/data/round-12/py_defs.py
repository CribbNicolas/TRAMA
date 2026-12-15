#!/usr/bin/env python3
"""Round 12: split the functions of a Python tree into the parts a card would show.

Usage: python3 -I py_defs.py DIR > py_defs.jsonl

For every function or method in DIR's .py files (not nested inside another function;
folders named test or tests skipped), writes one JSON line:

  full    the source of the definition, decorators included
  header  the lines from the decorators to the end of the `def` line(s)
  doc     the docstring as written in the source, if any
  docline its first non-empty line

A file that does not parse with this interpreter is skipped and named on stderr.
"""
import ast
import json
import pathlib
import sys

root = pathlib.Path(sys.argv[1])


def walk(node, in_fn=False):
    for child in ast.iter_child_nodes(node):
        if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef)):
            if not in_fn:
                yield child
            yield from walk(child, True)
        else:
            yield from walk(child, in_fn)


for f in sorted(root.rglob("*.py")):
    rel = f.relative_to(root).as_posix()
    if {"test", "tests"} & set(f.relative_to(root).parts[:-1]):
        continue
    try:
        src = f.read_text(encoding="utf-8")
        tree = ast.parse(src)
    except (SyntaxError, UnicodeDecodeError, ValueError) as e:
        print(f"skip {rel}: {type(e).__name__}", file=sys.stderr)
        continue
    lines = src.split("\n")
    for fn in walk(tree):
        start = min([fn.lineno] + [d.lineno for d in fn.decorator_list]) - 1
        end = fn.end_lineno
        first = fn.body[0]
        doc, rest = "", first
        if isinstance(first, ast.Expr) and isinstance(first.value, ast.Constant) and isinstance(first.value.value, str):
            doc = "\n".join(lines[first.lineno - 1:first.end_lineno])
            rest = fn.body[1] if len(fn.body) > 1 else None
        hdr_end = first.lineno - 1  # header: up to the line before the first statement
        header = "\n".join(lines[start:hdr_end]) if hdr_end > start else lines[start]
        dl = next((l.strip() for l in (ast.get_docstring(fn) or "").split("\n") if l.strip()), "")
        print(json.dumps({"file": rel, "name": fn.name, "full": "\n".join(lines[start:end]),
                          "header": header, "doc": doc, "docline": dl}))
