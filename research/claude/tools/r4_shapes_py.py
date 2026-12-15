#!/usr/bin/env python3
"""Classify in-place updates in Python files (ast). Usage: shapes_py.py FILE...
Prints one JSON object of counts, and with -v every site.
Classes:
  update        a mutating method whose result is discarded, or one that returns None
  update_ret    a mutating method whose result is used (x = s.pop(), heappop(h) used)
  through_ref   a mutation applied to the result of a call that returns an inner object
                (d.setdefault(k, []).append(x), d.get(k).append): a write through a returned reference
  place         an assignment or augmented assignment to a subscript or attribute (d[k] = v, d[k] += 1, o.f = v)
  upsert        the counting/accumulate idiom: d[k] = d.get(k, default) op ..., or setdefault(...) mutation,
                or defaultdict/Counter use (counted separately as library)
"""
import ast, collections, json, sys

MUT_UNIT = {"append", "extend", "insert", "remove", "sort", "reverse", "clear", "update", "add", "discard",
            "appendleft", "extendleft", "rotate", "difference_update", "intersection_update"}
MUT_RET = {"pop", "popleft", "popitem", "setdefault"}
HEAP_RET = {"heappop", "heappushpop", "heapreplace"}
HEAP_UNIT = {"heappush", "heapify"}
verbose = "-v" in sys.argv
files = [f for f in sys.argv[1:] if f != "-v"]
c = collections.Counter()


def site(kind, f, node):
    c[kind] += 1
    if verbose:
        print(f"{kind:12} {f}:{node.lineno} {ast.unparse(node)[:80]}")


for f in files:
    tree = ast.parse(open(f, encoding="utf-8").read())
    parents = {}
    for p in ast.walk(tree):
        for ch in ast.iter_child_nodes(p):
            parents[ch] = p
    for n in ast.walk(tree):
        if isinstance(n, ast.Call):
            fn = n.func
            name = fn.attr if isinstance(fn, ast.Attribute) else (fn.id if isinstance(fn, ast.Name) else None)
            discarded = isinstance(parents.get(n), ast.Expr)
            if isinstance(fn, ast.Attribute) and name in MUT_UNIT | MUT_RET | {"setdefault"}:
                if isinstance(fn.value, ast.Call) and isinstance(fn.value.func, ast.Attribute) and \
                        fn.value.func.attr in {"setdefault", "get"}:
                    site("through_ref", f, n)
                    if fn.value.func.attr == "setdefault":
                        site("upsert", f, n)
                    continue
                if name in MUT_RET and not discarded:
                    if name == "setdefault" and isinstance(parents.get(n), ast.Attribute):
                        continue  # counted as through_ref by its parent call
                    site("update_ret", f, n)
                else:
                    site("update", f, n)
            elif name in HEAP_RET:
                site("update_ret" if not discarded else "update", f, n)
            elif name in HEAP_UNIT:
                site("update", f, n)
            elif name in {"defaultdict", "Counter"}:
                site("library_upsert", f, n)
        elif isinstance(n, (ast.Assign, ast.AugAssign)):
            targets = n.targets if isinstance(n, ast.Assign) else [n.target]
            for t in targets:
                if isinstance(t, (ast.Subscript, ast.Attribute)) and not (
                        isinstance(t, ast.Attribute) and isinstance(t.value, ast.Name) and t.value.id == "self"):
                    site("place", f, n)
                    v = n.value
                    if isinstance(t, ast.Subscript) and any(
                            isinstance(x, ast.Call) and isinstance(x.func, ast.Attribute) and x.func.attr == "get"
                            for x in ast.walk(v)):
                        site("upsert", f, n)
print(json.dumps(dict(sorted(c.items())), sort_keys=True))
