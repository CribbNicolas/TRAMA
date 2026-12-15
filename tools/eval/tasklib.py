"""Neutral types and values for the task set of the coarse tests (T-008).

A task's function is written in neutral types, as text:

    int                 a signed 64-bit integer
    float               a 64-bit float
    bool, str
    list<T>
    map<str, T>         keys are strings
    option<T>           none is written null
    tuple<A, B, ...>    written as a JSON array
    Name                a record declared in the function's `records`, in PascalCase

A value in a task file is JSON that matches its type. A record is an object with exactly its fields,
in snake_case. This module parses types, checks values against them, and converts the source's
values (camelCase fields, an absent optional field) into that form. It is shared by build_tasks.py,
check_tasks.py, render.py and drive.py, and needs only the standard library.
"""

import re

PRIMITIVES = ("int", "float", "bool", "str")
INT_MIN, INT_MAX = -(2**63), 2**63 - 1


def snake(name: str) -> str:
    """camelCase or PascalCase to snake_case: `heyBob` -> `hey_bob`, `playerA` -> `player_a`."""
    return re.sub(r"(?<=[a-z0-9])([A-Z])", r"_\1", name).lower()


def parse_type(text: str):
    """A type as a tree: ("int",), ("list", T), ("map", K, V), ("option", T), ("tuple", [T...]), ("record", Name)."""
    tokens = re.findall(r"[A-Za-z_][A-Za-z0-9_]*|[<>,]", text)
    if "".join(tokens) != re.sub(r"\s+", "", text):
        raise ValueError(f"cannot read the type {text!r}")
    position = 0

    def take(expected=None):
        nonlocal position
        if position >= len(tokens):
            raise ValueError(f"the type {text!r} ends too early")
        token = tokens[position]
        if expected is not None and token != expected:
            raise ValueError(f"in the type {text!r}: expected {expected!r}, found {token!r}")
        position += 1
        return token

    def one():
        word = take()
        if word in PRIMITIVES:
            return (word,)
        if word in ("list", "option"):
            take("<"); inner = one(); take(">")
            return (word, inner)
        if word == "map":
            take("<"); key = one(); take(","); value = one(); take(">")
            if key != ("str",):
                raise ValueError(f"in the type {text!r}: map keys are str")
            return ("map", key, value)
        if word == "tuple":
            take("<"); items = [one()]
            while tokens[position] == ",":
                take(","); items.append(one())
            take(">")
            return ("tuple", items)
        if re.fullmatch(r"[A-Z][A-Za-z0-9]*", word):
            return ("record", word)
        raise ValueError(f"in the type {text!r}: unknown type {word!r}")

    tree = one()
    if position != len(tokens):
        raise ValueError(f"the type {text!r} has text after its end")
    return tree


def show(tree) -> str:
    """A type tree back as text."""
    kind = tree[0]
    if kind in PRIMITIVES:
        return kind
    if kind in ("list", "option"):
        return f"{kind}<{show(tree[1])}>"
    if kind == "map":
        return f"map<str, {show(tree[2])}>"
    if kind == "tuple":
        return "tuple<" + ", ".join(show(t) for t in tree[1]) + ">"
    return tree[1]


def records_of(function) -> dict:
    """The function's records as {Name: [(field, type tree), ...]}, in declared order."""
    return {name: [(field["name"], parse_type(field["type"])) for field in fields]
            for name, fields in function.get("records", {}).items()}


def check_value(value, tree, records, where="value"):
    """Raise ValueError when a task-file value does not match its type."""
    kind = tree[0]
    if kind == "int":
        if not (isinstance(value, int) and not isinstance(value, bool)) or not INT_MIN <= value <= INT_MAX:
            raise ValueError(f"{where}: expected a 64-bit int, found {value!r}")
    elif kind == "float":
        if not isinstance(value, (int, float)) or isinstance(value, bool):
            raise ValueError(f"{where}: expected a float, found {value!r}")
    elif kind == "bool":
        if not isinstance(value, bool):
            raise ValueError(f"{where}: expected a bool, found {value!r}")
    elif kind == "str":
        if not isinstance(value, str):
            raise ValueError(f"{where}: expected a str, found {value!r}")
    elif kind == "list":
        if not isinstance(value, list):
            raise ValueError(f"{where}: expected a list, found {value!r}")
        for i, item in enumerate(value):
            check_value(item, tree[1], records, f"{where}[{i}]")
    elif kind == "map":
        if not isinstance(value, dict):
            raise ValueError(f"{where}: expected a map, found {value!r}")
        for key, item in value.items():
            check_value(item, tree[2], records, f"{where}[{key!r}]")
    elif kind == "option":
        if value is not None:
            check_value(value, tree[1], records, where)
    elif kind == "tuple":
        if not isinstance(value, list) or len(value) != len(tree[1]):
            raise ValueError(f"{where}: expected a tuple of {len(tree[1])}, found {value!r}")
        for i, (item, part) in enumerate(zip(value, tree[1])):
            check_value(item, part, records, f"{where}[{i}]")
    else:
        fields = records.get(tree[1])
        if fields is None:
            raise ValueError(f"{where}: the record {tree[1]} is not declared")
        if not isinstance(value, dict) or sorted(value) != sorted(name for name, _ in fields):
            raise ValueError(f"{where}: expected the fields of {tree[1]}, found {value!r}")
        for name, part in fields:
            check_value(value[name], part, records, f"{where}.{name}")


def from_source(value, tree, records, where="value"):
    """A value of the source's canonical data in task-file form: record fields renamed to snake_case,
    an absent optional field written null. Raises ValueError on anything else that does not fit."""
    kind = tree[0]
    if kind == "list":
        if not isinstance(value, list):
            raise ValueError(f"{where}: expected a list, found {value!r}")
        return [from_source(item, tree[1], records, f"{where}[{i}]") for i, item in enumerate(value)]
    if kind == "map":
        if not isinstance(value, dict):
            raise ValueError(f"{where}: expected a map, found {value!r}")
        return {key: from_source(item, tree[2], records, f"{where}[{key!r}]") for key, item in value.items()}
    if kind == "option":
        return None if value is None else from_source(value, tree[1], records, where)
    if kind == "tuple":
        return [from_source(item, part, records, f"{where}[{i}]") for i, (item, part) in enumerate(zip(value, tree[1]))]
    if kind == "record":
        if not isinstance(value, dict):
            raise ValueError(f"{where}: expected a record {tree[1]}, found {value!r}")
        fields = records[tree[1]]
        by_snake = {snake(key): item for key, item in value.items()}
        unknown = set(by_snake) - {name for name, _ in fields}
        if unknown:
            raise ValueError(f"{where}: fields {sorted(unknown)} are not in {tree[1]}")
        result = {}
        for name, part in fields:
            if name not in by_snake and part[0] != "option":
                raise ValueError(f"{where}: the field {name} of {tree[1]} is missing")
            result[name] = from_source(by_snake.get(name), part, records, f"{where}.{name}")
        return result
    if kind == "float" and isinstance(value, int) and not isinstance(value, bool):
        return float(value)
    check_value(value, tree, records, where)
    return value


def uses(tree, kind) -> bool:
    """Whether a type tree contains the given kind anywhere (records not followed)."""
    if tree[0] == kind:
        return True
    if tree[0] in ("list", "option"):
        return uses(tree[1], kind)
    if tree[0] == "map":
        return uses(tree[2], kind)
    if tree[0] == "tuple":
        return any(uses(part, kind) for part in tree[1])
    return False


def all_types(function):
    """Every type tree of a function: its parameters, its result and its records' fields."""
    found = [parse_type(p["type"]) for p in function["params"]] + [parse_type(function["result"])]
    for fields in records_of(function).values():
        found += [part for _, part in fields]
    return found
