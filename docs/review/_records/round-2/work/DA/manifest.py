"""Manifest of a closed-world Python-subset script: which catalogued tools it can reach, before it runs.
Rule of the subset: a catalogue namespace may appear only as `ns.tool(...)`; any other use is rejected."""
import ast, sys
CATALOGUE = {("github", "issues"): ("github.read", 0), ("slack", "post"): ("slack.write", 0)}
NAMESPACES = {ns for ns, _ in CATALOGUE}
def manifest(src):
    tree, row, errors, ok_names = ast.parse(src), set(), [], set()
    for n in ast.walk(tree):
        if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and isinstance(n.func.value, ast.Name) \
                and (n.func.value.id, n.func.attr) in CATALOGUE:
            scope, target = CATALOGUE[(n.func.value.id, n.func.attr)]
            arg = n.args[target] if len(n.args) > target else None
            lit = repr(arg.value) if isinstance(arg, ast.Constant) else "*"
            row.add(f"{scope}({lit})"); ok_names.add(id(n.func.value))
        if isinstance(n, (ast.Import, ast.ImportFrom)) or (isinstance(n, ast.Name) and n.id in {"getattr", "eval", "exec", "globals", "vars", "__import__"}):
            errors.append(f"line {n.lineno}: not in the subset")
    for n in ast.walk(tree):
        if isinstance(n, ast.Name) and n.id in NAMESPACES and id(n) not in ok_names:
            errors.append(f"line {n.lineno}: `{n.id}` used other than as a direct call of a catalogued tool")
    return sorted(row), errors
if __name__ == "__main__":
    for path in sys.argv[1:]:
        print(path, *manifest(open(path).read()), sep="\n  ")
