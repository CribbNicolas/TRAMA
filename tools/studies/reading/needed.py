#!/usr/bin/env python3
"""What an ideal surface, knowing the change in advance, would have had to show (T-007, "needed").

Usage:  python3 -I tools/studies/reading/needed.py REPO PATCH

REPO is a checkout at the commit the agent started from; PATCH is a file holding the agent's final
change as a unified diff. It prints one JSON object: the texts that are needed, each with its role,
file and name, and the parts of the change it could not read as Python. Tokens are counted by the
caller (ceiling.mjs). Standard library only; it reads REPO and PATCH and nothing else.

The rules, from T-007:
- edited: the full text, decorators included, of every function or method of the starting code
  that the change touches. A function nested in another counts as the outer one. A change inside a
  class but outside its methods needs the class's signature and the lines it removes; a change at
  the top of a module needs the lines it removes. Code the change adds is written, not read,
  so an insertion needs the text around it only where it lands inside an existing function; landing
  in an existing class, it needs that class's signature.
- referenced: the signature and docstring of every definition of the starting code that the change
  refers to by name, from an edited function or from the code it adds (new files included; outside
  functions, only the names on the lines added count): a
  function or class of the same module, a name imported from a module of the repository, a module of
  the repository and its attribute, or self.NAME and cls.NAME for a method of the enclosing class.
- caller: the signature and docstring of every definition that calls, by name, an edited function
  whose signature the change alters or that it removes; for a constructor, by its class's name.
  Other special methods (__eq__ and the like) are called implicitly and have no callers by name.
- other file: in a file that is not Python, or not readable as Python, the lines the change removes.
"""
from __future__ import annotations

import ast
import json
import os
import re
import sys

HUNK = re.compile(r"^@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@")


def parse_patch(text: str) -> list[dict]:
    """The files of a unified diff, each with its hunks as (old start, lines with their sign)."""
    files, current, hunk = [], None, None
    for line in text.split("\n"):
        if line.startswith("diff --git "):
            current = {"old": None, "new": None, "hunks": []}
            files.append(current)
            hunk = None
        elif current is None:
            continue
        elif line.startswith("--- ") and hunk is None:
            current["old"] = None if line[4:].strip() == "/dev/null" else line[4:].strip().removeprefix("a/")
        elif line.startswith("+++ ") and hunk is None:
            current["new"] = None if line[4:].strip() == "/dev/null" else line[4:].strip().removeprefix("b/")
        elif m := HUNK.match(line):
            hunk = {"old_start": int(m.group(1)), "new_start": int(m.group(3)), "lines": []}
            current["hunks"].append(hunk)
        elif hunk is not None and line[:1] in (" ", "-", "+"):
            hunk["lines"].append((line[0], line[1:]))
        elif hunk is not None and line.startswith("\\"):
            continue
    return files


def apply(old: str, hunks: list[dict]) -> str:
    """The file after the change, from the file before it and the hunks."""
    lines = old.split("\n")
    out, at = [], 0
    for hunk in hunks:
        start = max(hunk["old_start"] - 1, 0) if any(s != "+" for s, _ in hunk["lines"]) else hunk["old_start"]
        out.extend(lines[at:start])
        at = start
        for sign, text in hunk["lines"]:
            if sign == " ":
                out.append(lines[at]); at += 1
            elif sign == "-":
                at += 1
            else:
                out.append(text)
    out.extend(lines[at:])
    return "\n".join(out)


def touched(hunks: list[dict], old_lines: list[str]) -> tuple[set[int], list[tuple[int, int]]]:
    """Old lines the change removes or replaces, and each run of added lines as (the last old line
    before it that is not blank, the least indentation in the run)."""
    removed, inserted = set(), []
    for hunk in hunks:
        old = hunk["old_start"] - 1 if any(s != "+" for s, _ in hunk["lines"]) else hunk["old_start"]
        block = []  # the indentations of one run of added lines, which all land at the same place
        def close():
            if block:
                before = old
                while before > 0 and before <= len(old_lines) and not old_lines[before - 1].strip():
                    before -= 1
                inserted.append((before, min(block)))
                block.clear()
        for sign, text in hunk["lines"]:
            if sign == "+":
                if text.strip():
                    block.append(len(text) - len(text.lstrip()))
                continue
            close()
            old += 1
            if sign == "-":
                removed.add(old)
        close()
    return removed, inserted


def first_line(node: ast.AST) -> int:
    decorators = getattr(node, "decorator_list", [])
    return min([node.lineno] + [d.lineno for d in decorators])


def text_of(lines: list[str], start: int, end: int) -> str:
    return "\n".join(lines[start - 1:end])


def signature(node: ast.AST, lines: list[str]) -> str:
    """Decorators, the header up to its body, and the docstring if there is one."""
    body = node.body[0]
    header_end = body.lineno - 1 if body.lineno > node.lineno else node.lineno
    parts = [text_of(lines, first_line(node), header_end)]
    if isinstance(body, ast.Expr) and isinstance(getattr(body, "value", None), ast.Constant) and isinstance(body.value.value, str):
        parts.append(text_of(lines, body.lineno, body.end_lineno))
    return "\n".join(parts)


FUNCTIONS = (ast.FunctionDef, ast.AsyncFunctionDef)


class Unit:
    """A function or method: its node, the qualified name of its class (for self and cls), its own
    qualified name, and the functions it is nested in, outermost first."""
    def __init__(self, node, owner, qualname, enclosing):
        self.node, self.owner, self.qualname, self.enclosing = node, owner, qualname, enclosing
        self.start, self.end = first_line(node), node.end_lineno


def units(tree: ast.Module) -> list[Unit]:
    """Every function and method of a module, nested ones included."""
    found = []
    def walk(body, owner, prefix, enclosing):
        for node in body:
            if isinstance(node, FUNCTIONS):
                name = f"{prefix}.{node.name}" if prefix else node.name
                found.append(Unit(node, owner, name, enclosing))
                walk(node.body, owner, name, enclosing + [node])
            elif isinstance(node, ast.ClassDef):
                name = f"{prefix}.{node.name}" if prefix else node.name
                walk(node.body, name if not enclosing else owner, name, enclosing)
            else:
                for field in ("body", "orelse", "finalbody", "handlers"):
                    for child in getattr(node, field, []) or []:
                        if isinstance(child, ast.ExceptHandler):
                            walk(child.body, owner, prefix, enclosing)
                        elif isinstance(child, ast.stmt):
                            walk([child], owner, prefix, enclosing)
    walk(tree.body, None, None, [])
    return found


def innermost(found: list[Unit], line: int, indent: int | None = None) -> Unit | None:
    """The smallest unit holding a line. For an insertion (indent given), line is the last line that
    is not blank before it, and the insertion is inside a unit that line ends only if it is indented
    deeper than the unit's own definition."""
    best = None
    for unit in found:
        if not unit.start <= line <= unit.end:
            continue
        if indent is not None and line == unit.end and indent <= unit.node.col_offset:
            continue
        if best is None or unit.end - unit.start < best.end - best.start:
            best = unit
    return best


def own_nodes(node: ast.AST):
    """The nodes of a piece of code, without going into the functions and classes nested in it."""
    yield node
    for child in ast.iter_child_nodes(node):
        if isinstance(child, (*FUNCTIONS, ast.ClassDef, ast.Lambda)) and child is not node:
            if isinstance(child, ast.Lambda):
                yield from own_nodes(child)
            continue
        yield from own_nodes(child)


def classes(tree: ast.Module) -> dict[str, ast.ClassDef]:
    """Every class reached through classes only, by its qualified name."""
    found = {}
    def walk(body, prefix):
        for node in body:
            if isinstance(node, ast.ClassDef):
                name = f"{prefix}.{node.name}" if prefix else node.name
                found[name] = node
                walk(node.body, name)
    walk(tree.body, None)
    return found


def class_path(body: list[ast.stmt], line: int) -> tuple[list[tuple[str, ast.ClassDef]], ast.stmt | None]:
    """The classes around a line, outermost first, and the innermost statement there that is not one."""
    path, prefix = [], None
    node = statement_at(body, line)
    while isinstance(node, ast.ClassDef):
        prefix = f"{prefix}.{node.name}" if prefix else node.name
        path.append((prefix, node))
        node = statement_at(node.body, line)
    return path, node


def statement_at(body: list[ast.stmt], line: int) -> ast.stmt | None:
    for node in body:
        if first_line(node) <= line <= node.end_lineno:
            return node
    return None


class Module:
    def __init__(self, repo: str, path: str, source: str | None = None):
        self.path = path
        if source is None:
            with open(os.path.join(repo, path), encoding="utf-8", errors="replace") as handle:
                source = handle.read()
        self.source = source
        self.lines = self.source.split("\n")
        self.tree = ast.parse(self.source)
        self.top = {n.name: n for n in self.tree.body if isinstance(n, (*FUNCTIONS, ast.ClassDef))}
        self.classes = classes(self.tree)


def module_file(repo: str, dotted: str) -> str | None:
    """The file of a module of the repository, looked for at the root and under src/."""
    parts = dotted.split(".")
    for base in ("", "src", "lib"):
        stem = os.path.join(base, *parts)
        for candidate in (stem + ".py", os.path.join(stem, "__init__.py")):
            if os.path.isfile(os.path.join(repo, candidate)):
                return candidate
    return None


def package_of(path: str) -> list[str]:
    parts = path[:-3].split("/")
    for base in ("src", "lib"):
        if parts and parts[0] == base:
            parts = parts[1:]
    return parts[:-1]


class Repository:
    def __init__(self, root: str):
        self.root = root
        self.cache: dict[str, Module | None] = {}

    def module(self, path: str | None) -> Module | None:
        if path is None:
            return None
        if path not in self.cache:
            try:
                self.cache[path] = Module(self.root, path)
            except (SyntaxError, ValueError, OSError):
                self.cache[path] = None
        return self.cache[path]

    def definition(self, path: str, name: str, depth: int = 0):
        """A top-level definition of a module, following names it imports from elsewhere."""
        module = self.module(path)
        if module is None:
            return None
        if name in module.top:
            return module, module.top[name]
        if depth < 3:
            imported = self.imports(module).get(name)
            if imported and imported[1]:
                return self.definition(imported[0], imported[1], depth + 1)
            for star in self.stars(module):
                found = self.definition(star, name, depth + 1)
                if found:
                    return found
        return None

    def stars(self, module: Module) -> list[str]:
        """The modules of the repository a module imports everything from (`from x import *`)."""
        found = []
        package = package_of(module.path)
        for node in module.tree.body:
            if isinstance(node, ast.ImportFrom) and any(a.name == "*" for a in node.names):
                if node.level:
                    base = package[: len(package) - node.level + 1] if node.level > 1 else package
                    dotted = ".".join(base + ([node.module] if node.module else []))
                else:
                    dotted = node.module or ""
                target = module_file(self.root, dotted) if dotted else None
                if target:
                    found.append(target)
        return found

    def module_named(self, path: str, name: str | None, depth: int = 0) -> str | None:
        """The module a name stands for, when it is a module: imported as one, or a name a module
        takes from another (sqlglot's `from sqlglot import exp`, where exp is a module)."""
        if name is None:
            return path
        module = self.module(path)
        if module is None or depth >= 3:
            return None
        imported = self.imports(module).get(name)
        return self.module_named(imported[0], imported[1], depth + 1) if imported else None

    def imports(self, module: Module) -> dict[str, tuple[str, str | None]]:
        """Local name -> (file of a module of the repository, name in it or None for the module)."""
        found = {}
        package = package_of(module.path)
        for node in ast.walk(module.tree):
            if isinstance(node, ast.ImportFrom):
                if node.level:
                    base = package[: len(package) - node.level + 1] if node.level > 1 else package
                    dotted = ".".join(base + ([node.module] if node.module else []))
                else:
                    dotted = node.module or ""
                for alias in node.names:
                    if alias.name == "*":
                        continue
                    target = module_file(self.root, dotted) if dotted else None
                    sub = module_file(self.root, f"{dotted}.{alias.name}" if dotted else alias.name)
                    local = alias.asname or alias.name
                    if sub:
                        found[local] = (sub, None)
                    elif target:
                        found[local] = (target, alias.name)
            elif isinstance(node, ast.Import):
                for alias in node.names:
                    target = module_file(self.root, alias.name)
                    if target:
                        found[alias.asname or alias.name.split(".")[0]] = (target if alias.asname else module_file(self.root, alias.name.split(".")[0]) or target, None)
        return found


def references(repo: Repository, code: Module, node: ast.AST, owner: str | None, base: Module | None, only: set[int] | None = None):
    """The definitions of the starting code that a piece of code refers to by name.

    code is the module the piece is in (before or after the change), for its imports; names of the
    module itself, and the methods of its class, are looked for in base, the module as it started.
    With only, just the names on those lines count."""
    imports = repo.imports(code)
    top = base.top if base else {}
    cls = base.classes.get(owner) if base and owner else None
    methods = {c.name: c for c in cls.body if isinstance(c, (*FUNCTIONS, ast.ClassDef))} if isinstance(cls, ast.ClassDef) else {}
    for child in own_nodes(node):
        if only is not None and getattr(child, "lineno", None) not in only:
            continue
        if isinstance(child, ast.Name) and isinstance(child.ctx, ast.Load):
            if child.id in top:
                yield base, top[child.id]
            elif child.id in imports:
                path, name = imports[child.id]
                found = repo.definition(path, name) if name else None
                if found:
                    yield found
        elif isinstance(child, ast.Attribute) and isinstance(child.value, ast.Name):
            first = child.value.id
            if first in ("self", "cls") and child.attr in methods:
                yield base, methods[child.attr]
            elif first in imports:
                path = repo.module_named(*imports[first])
                found = repo.definition(path, child.attr) if path else None
                if found:
                    yield found


def added_lines(hunks: list[dict]) -> set[int]:
    """Lines of the file after the change that the change adds."""
    added = set()
    for hunk in hunks:
        new = hunk.get("new_start", 1) - 1
        for sign, text in hunk["lines"]:
            if sign == " ":
                new += 1
            elif sign == "+":
                new += 1
                if text.strip():
                    added.add(new)
    return added


def shape(node: ast.AST) -> str:
    return ast.dump(ast.Module(body=[ast.FunctionDef(name=node.name, args=node.args, body=[], decorator_list=[], returns=node.returns, type_params=[])], type_ignores=[]))


def python_files(root: str):
    for folder, dirs, files in os.walk(root):
        dirs[:] = sorted(d for d in dirs if d != ".git")
        for name in sorted(files):
            if name.endswith(".py"):
                yield os.path.relpath(os.path.join(folder, name), root)


def callers(repo: Repository, names: set[str], skip: set[tuple[str, int]]):
    """Definitions that call one of these names, as unit or top-level statement."""
    pattern = re.compile(r"\b(" + "|".join(map(re.escape, sorted(names))) + r")\b")
    for path in python_files(repo.root):
        try:
            with open(os.path.join(repo.root, path), encoding="utf-8", errors="replace") as handle:
                if not pattern.search(handle.read()):
                    continue
        except OSError:
            continue
        module = repo.module(path)
        if module is None:
            continue
        for found in units(module.tree):
            unit = found.node
            if (path, unit.lineno) in skip:
                continue  # an edited unit, or one inside it: its text is needed already
            for node in own_nodes(unit):
                if isinstance(node, ast.Call):
                    f = node.func
                    called = f.id if isinstance(f, ast.Name) else f.attr if isinstance(f, ast.Attribute) else None
                    if called in names:
                        yield module, unit
                        break


def main() -> int:
    if len(sys.argv) != 3:
        print(__doc__.split("\n\n")[1], file=sys.stderr)
        return 2
    repo = Repository(sys.argv[1])
    with open(sys.argv[2], encoding="utf-8") as handle:
        patch = parse_patch(handle.read())

    items, unreadable, seen = [], [], set()

    def add(role: str, module_path: str, name: str, start: int, text: str) -> None:
        key = (module_path, start, role in ("edited",))
        if (module_path, start, True) in seen or key in seen:
            return
        seen.add(key)
        items.append({"role": role, "file": module_path, "name": name, "line": start, "text": text})

    edited_units, changed_names, pieces = [], set(), []
    for change in patch:
        path, new_path = change["old"], change["new"]
        base = repo.module(path) if path and path.endswith(".py") else None
        removed, inserted = touched(change["hunks"], base.lines if base else [])
        if path is not None and base is None:
            if path.endswith(".py"):
                unreadable.append(path)
            try:
                with open(os.path.join(repo.root, path), encoding="utf-8", errors="replace") as handle:
                    lines = handle.read().split("\n")
            except OSError:
                unreadable.append(path)
                continue
            for line in sorted(removed):
                add("other file", path, "", line, lines[line - 1] if line <= len(lines) else "")
            continue

        after = None
        if new_path and new_path.endswith(".py"):
            source = apply(base.source, change["hunks"]) if base else "\n".join(t for h in change["hunks"] for sign, t in h["lines"] if sign == "+")
            try:
                after = Module(repo.root, new_path, source)
                after.tree = ast.parse(source)
                after.top = {n.name: n for n in after.tree.body if isinstance(n, (*FUNCTIONS, ast.ClassDef))}
                after.classes = classes(after.tree)
            except SyntaxError:
                unreadable.append(new_path)
                after = None
        before = units(base.tree) if base else []
        before_names = {u.qualname for u in before}
        after_units = {u.qualname: u for u in units(after.tree)} if after else {}

        if base is not None:
            hits = {}
            for line in removed:
                unit = innermost(before, line)
                if unit:
                    hits[unit.qualname] = unit
            for line, indent in inserted:
                unit = innermost(before, line, indent)
                if unit:
                    hits[unit.qualname] = unit
            for unit in sorted(hits.values(), key=lambda u: u.start):
                edited_units.append((base, unit))
                add("edited", path, unit.qualname, unit.start, text_of(base.lines, unit.start, unit.end))
                for outer in unit.enclosing:
                    add("edited", path, outer.name, first_line(outer), signature(outer, base.lines))
                new = after_units.get(unit.qualname)
                if new is None or shape(new.node) != shape(unit.node):
                    # A constructor is called by its class's name; other special methods implicitly.
                    if unit.node.name == "__init__" and unit.owner is not None:
                        changed_names.add(unit.owner.split(".")[-1])
                    elif not (unit.node.name.startswith("__") and unit.node.name.endswith("__")):
                        changed_names.add(unit.node.name)
            inside = {line for unit in before for line in range(unit.start, unit.end + 1)}
            for line in sorted(removed - inside):
                around, node = class_path(base.tree.body, line)
                for name, cls in around:
                    add("edited", path, name, first_line(cls), signature(cls, base.lines))
                add("edited", path, around[-1][0] if around else "", line, base.lines[line - 1])

        if after is not None:
            added = added_lines(change["hunks"])
            after_list = list(after_units.values())
            covered = set()
            for line in sorted(added):
                unit = innermost(after_list, line)
                if unit is None:
                    continue
                covered.add(line)
                if unit.qualname in {u.qualname for _, u, *_ in pieces if isinstance(u, Unit)}:
                    continue
                pieces.append((after, unit, unit.owner, base, None))
                if unit.qualname not in before_names and not unit.enclosing and unit.owner and base and unit.owner in base.classes:
                    cls = base.classes[unit.owner]
                    add("edited", path, unit.owner, first_line(cls), signature(cls, base.lines))
            for line in sorted(added - covered):
                around, node = class_path(after.tree.body, line)
                for name, cls in around:
                    if base and name in base.classes:
                        old = base.classes[name]
                        add("edited", path, name, first_line(old), signature(old, base.lines))
                    elif first_line(cls) <= line <= cls.body[0].lineno - 1 or line == cls.lineno:
                        for part in [*cls.decorator_list, *cls.bases, *cls.keywords]:
                            pieces.append((after, part, None, base, None))
                if node is not None:
                    pieces.append((after, node, around[-1][0] if around else None, base, added))

    for module, unit in edited_units:
        for target, definition in references(repo, module, unit.node, unit.owner, module):
            add("referenced", target.path, definition.name, first_line(definition), signature(definition, target.lines))
    for code, piece, owner, base, only in pieces:
        node = piece.node if isinstance(piece, Unit) else piece
        for target, definition in references(repo, code, node, owner, base, only):
            add("referenced", target.path, definition.name, first_line(definition), signature(definition, target.lines))

    if changed_names:
        skip = {(m.path, line) for m, u in edited_units for line in range(u.start, u.end + 1)}
        for module, unit in callers(repo, changed_names, skip):
            add("caller", module.path, unit.name, first_line(unit), signature(unit, module.lines))

    print(json.dumps({"items": items, "signatures_changed": sorted(changed_names), "unreadable": sorted(set(unreadable))}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
