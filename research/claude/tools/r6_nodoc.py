#!/usr/bin/env python3
"""Round 6: add to each line of r6_edits.py output the function without its docstring (`whole_nodoc`), since a
docstring is resent by a whole-definition edit and TRAMA may keep documentation elsewhere. Usage: r6_nodoc.py < in > out"""
import ast, json, sys, textwrap
for line in sys.stdin:
    g = json.loads(line); text = g["whole"]
    try:
        node = ast.parse(textwrap.dedent(text)).body[0]
        b = node.body[0]
        if isinstance(b, ast.Expr) and isinstance(b.value, ast.Constant) and isinstance(b.value.value, str):
            lines = text.split("\n"); text = "\n".join(lines[:b.lineno - 1] + lines[b.end_lineno:])
    except Exception: pass
    g["whole_nodoc"] = text; print(json.dumps(g))
