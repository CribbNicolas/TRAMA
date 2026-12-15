#!/usr/bin/env python3
"""Find user-defined functions that update a parameter (self included) in place, and say whether they also return a value.
Usage: userdef_py.py [-v] FILE...   An update is: a mutating method called on the parameter or on a path from it,
an assignment to a subscript or attribute rooted at it, or an augmented assignment to such a target.
Prints counts: updates_unit (returns nothing), updates_and_returns (some return has a value), updates_2nd (a parameter
other than the first is updated)."""
import ast, collections, json, sys
MUT = {"append","extend","insert","remove","sort","reverse","clear","update","add","discard","pop","popleft","popitem",
       "setdefault","appendleft","extendleft","rotate","move_to_end"}
HEAP = {"heappush","heappop","heapify","heappushpop","heapreplace"}
verbose = "-v" in sys.argv
c = collections.Counter()
def root(e):
    while isinstance(e, (ast.Attribute, ast.Subscript)):
        e = e.value
    return e.id if isinstance(e, ast.Name) else None
for f in [a for a in sys.argv[1:] if a != "-v"]:
    tree = ast.parse(open(f, encoding="utf-8").read())
    for fn in ast.walk(tree):
        if not isinstance(fn, (ast.FunctionDef, ast.AsyncFunctionDef)):
            continue
        params = [a.arg for a in fn.args.args]
        upd = set()
        for n in ast.walk(fn):
            if isinstance(n, ast.Call):
                if isinstance(n.func, ast.Attribute) and n.func.attr in MUT and root(n.func.value) in params:
                    upd.add(root(n.func.value))
                nm = n.func.id if isinstance(n.func, ast.Name) else (n.func.attr if isinstance(n.func, ast.Attribute) else None)
                if nm in HEAP and n.args and root(n.args[0]) in params:
                    upd.add(root(n.args[0]))
            elif isinstance(n, (ast.Assign, ast.AugAssign)):
                for t in (n.targets if isinstance(n, ast.Assign) else [n.target]):
                    if isinstance(t, (ast.Subscript, ast.Attribute)) and root(t) in params:
                        upd.add(root(t))
        if not upd:
            continue
        if fn.name == "__init__":
            continue
        rets = any(isinstance(n, ast.Return) and n.value is not None and not (isinstance(n.value, ast.Constant) and n.value.value is None)
                   for n in ast.walk(fn))
        kind = "updates_and_returns" if rets else "updates_unit"
        c[kind] += 1
        if any(p != params[0] for p in upd):
            c["updates_2nd"] += 1
        if verbose:
            print(f"{kind:20} {f}:{fn.lineno} {fn.name}({', '.join(params)}) updates {sorted(upd)}")
print(json.dumps(dict(sorted(c.items()))))
