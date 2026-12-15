"""Render a task's function, and its values, in Python and in Rust (T-008).

Usage:  python3 tools/eval/render.py TASK_FILE python|rust

It prints the header a solution starts from: the records, the declared failure (Python), and the
signature with an empty body. A model is shown this header; a solution keeps it and fills the body.

- Python: records are dataclasses; the declared failure is raising `Failure`, a class the header
  defines; `option<T>` is `T | None`.
- Rust: records are structs; a function that can fail returns `Result<T, String>`; arguments are
  passed by value.

drive.py uses the same functions to write the literals of each case. Neither language's message of
failure is ever compared.
"""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from tasklib import parse_type, records_of, uses  # noqa: E402


# Python

def py_type(tree) -> str:
    kind = tree[0]
    if kind in ("int", "float", "bool", "str"):
        return kind
    if kind == "list":
        return f"list[{py_type(tree[1])}]"
    if kind == "map":
        return f"dict[str, {py_type(tree[2])}]"
    if kind == "option":
        return f"{py_type(tree[1])} | None"
    if kind == "tuple":
        return "tuple[" + ", ".join(py_type(t) for t in tree[1]) + "]"
    return tree[1]


def py_value(value, tree, records, module="") -> str:
    """A Python expression for a value. Records are built with their class, prefixed with `module`."""
    kind = tree[0]
    if kind == "float":
        return repr(float(value))
    if kind in ("int", "bool", "str"):
        return repr(value)
    if kind == "list":
        return "[" + ", ".join(py_value(v, tree[1], records, module) for v in value) + "]"
    if kind == "map":
        return "{" + ", ".join(f"{k!r}: {py_value(v, tree[2], records, module)}" for k, v in value.items()) + "}"
    if kind == "option":
        return "None" if value is None else py_value(value, tree[1], records, module)
    if kind == "tuple":
        return "(" + "".join(py_value(v, t, records, module) + ", " for v, t in zip(value, tree[1])) + ")"
    fields = records[tree[1]]
    return f"{module}{tree[1]}(" + ", ".join(f"{name}={py_value(value[name], t, records, module)}" for name, t in fields) + ")"


def py_header(function) -> str:
    records = records_of(function)
    lines = ["from __future__ import annotations", ""]
    if records:
        lines += ["from dataclasses import dataclass", ""]
    if function["fails"]:
        lines += ["", "class Failure(Exception):", '    """The declared failure: raise it, with any message."""', ""]
    for name, fields in records.items():
        lines += ["", "@dataclass", f"class {name}:"] + [f"    {field}: {py_type(t)}" for field, t in fields] + [""]
    params = ", ".join(f"{p['name']}: {py_type(parse_type(p['type']))}" for p in function["params"])
    lines += ["", f"def {function['name']}({params}) -> {py_type(parse_type(function['result']))}:", "    ..."]
    return "\n".join(lines).replace("\n\n\n\n", "\n\n\n") + "\n"


# Rust

def rs_type(tree) -> str:
    kind = tree[0]
    if kind == "int":
        return "i64"
    if kind == "float":
        return "f64"
    if kind == "bool":
        return "bool"
    if kind == "str":
        return "String"
    if kind == "list":
        return f"Vec<{rs_type(tree[1])}>"
    if kind == "map":
        return f"HashMap<String, {rs_type(tree[2])}>"
    if kind == "option":
        return f"Option<{rs_type(tree[1])}>"
    if kind == "tuple":
        return "(" + "".join(rs_type(t) + ", " for t in tree[1]) + ")"
    return tree[1]


def rs_string(text: str) -> str:
    out = []
    for ch in text:
        if ch == "\\":
            out.append("\\\\")
        elif ch == '"':
            out.append('\\"')
        elif ch == "\n":
            out.append("\\n")
        elif ch == "\r":
            out.append("\\r")
        elif ch == "\t":
            out.append("\\t")
        elif ord(ch) < 0x20 or ord(ch) == 0x7F:
            out.append(f"\\u{{{ord(ch):x}}}")
        else:
            out.append(ch)
    return '"' + "".join(out) + '"'


def rs_value(value, tree, records) -> str:
    kind = tree[0]
    if kind == "int":
        return f"{value}_i64"
    if kind == "float":
        text = repr(float(value))
        return text + ("" if any(c in text for c in ".e") else ".0") + "_f64"
    if kind == "bool":
        return "true" if value else "false"
    if kind == "str":
        return rs_string(value) + ".to_string()"
    if kind == "list":
        return "vec![" + ", ".join(rs_value(v, tree[1], records) for v in value) + "]"
    if kind == "map":
        if not value:
            return "std::collections::HashMap::new()"
        pairs = ", ".join(f"({rs_string(k)}.to_string(), {rs_value(v, tree[2], records)})" for k, v in value.items())
        return f"std::collections::HashMap::from([{pairs}])"
    if kind == "option":
        return "None" if value is None else f"Some({rs_value(value, tree[1], records)})"
    if kind == "tuple":
        return "(" + "".join(rs_value(v, t, records) + ", " for v, t in zip(value, tree[1])) + ")"
    fields = records[tree[1]]
    return f"{tree[1]} {{ " + ", ".join(f"{name}: {rs_value(value[name], t, records)}" for name, t in fields) + " }"


def rs_header(function) -> str:
    records = records_of(function)
    trees = [parse_type(p["type"]) for p in function["params"]] + [parse_type(function["result"])]
    trees += [t for fields in records.values() for _, t in fields]
    lines = []
    if any(uses(t, "map") for t in trees):
        lines += ["use std::collections::HashMap;", ""]
    for name, fields in records.items():
        lines += ["#[derive(Debug, Clone, PartialEq)]", f"pub struct {name} {{"]
        lines += [f"    pub {field}: {rs_type(t)}," for field, t in fields] + ["}", ""]
    params = ", ".join(f"{p['name']}: {rs_type(parse_type(p['type']))}" for p in function["params"])
    result = rs_type(parse_type(function["result"]))
    if function["fails"]:
        result = f"Result<{result}, String>"
    lines += [f"pub fn {function['name']}({params}) -> {result} {{", "    todo!()", "}"]
    return "\n".join(lines) + "\n"


def main(argv):
    if len(argv) != 3 or argv[2] not in ("python", "rust"):
        print(__doc__.split("\n\n")[1], file=sys.stderr)
        return 2
    function = json.loads(Path(argv[1]).read_text(encoding="utf-8"))["function"]
    print(py_header(function) if argv[2] == "python" else rs_header(function), end="")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
