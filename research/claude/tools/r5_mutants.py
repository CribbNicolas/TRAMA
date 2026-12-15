#!/usr/bin/env python3
"""Mutation test of the census kit's hidden vectors. For each prompt, take one sample's Python solution, make every
single-point mutant (comparison operator swapped with its neighbour, an integer constant moved by one, + and - swapped,
and/or swapped), and ask two questions: does the mutant still pass all hidden vectors, and does it still agree with the
original on the extra inputs (generated and hand-picked)? A mutant that passes the vectors and disagrees on the extra
inputs is a wrong program the vectors would call solved.
Usage: r5_mutants.py PROMPTS_JSON SAMPLE_PY_DIR EXTRA_CASES_JSON..."""
import ast, copy, importlib.util, json, sys, types, signal, pathlib
P = {p["id"]: p for p in json.load(open(sys.argv[1]))}
D = pathlib.Path(sys.argv[2])
EXTRA = {}
for f in sys.argv[3:]:
    for k, v in json.load(open(f)).items(): EXTRA.setdefault(k, []).extend(v)
sys.path.insert(0, str(pathlib.Path(__file__).parent))
spec = importlib.util.spec_from_file_location("r5_run_py_lib", pathlib.Path(__file__).parent / "r5_run_py.py")
CMP = {ast.Lt: ast.LtE, ast.LtE: ast.Lt, ast.Gt: ast.GtE, ast.GtE: ast.Gt, ast.Eq: ast.NotEq, ast.NotEq: ast.Eq}
class Sites(ast.NodeVisitor):
    def __init__(s): s.n = []
    def generic_visit(s, node):
        if isinstance(node, ast.Compare):
            for i, op in enumerate(node.ops):
                if type(op) in CMP: s.n.append(("cmp", node, i))
        elif isinstance(node, ast.Constant) and type(node.value) is int and not isinstance(node.value, bool):
            s.n.append(("inc", node, 1)); s.n.append(("inc", node, -1))
        elif isinstance(node, ast.BinOp) and type(node.op) in (ast.Add, ast.Sub):
            s.n.append(("addsub", node, 0))
        elif isinstance(node, ast.BoolOp):
            s.n.append(("andor", node, 0))
        super().generic_visit(node)
def mutants(src):
    tree = ast.parse(src); v = Sites(); v.visit(tree)
    for idx in range(len(v.n)):
        t2 = copy.deepcopy(tree); v2 = Sites(); v2.visit(t2)
        kind, node, arg = v2.n[idx]
        if kind == "cmp": node.ops[arg] = CMP[type(node.ops[arg])]()
        elif kind == "inc": node.value += arg
        elif kind == "addsub": node.op = ast.Sub() if isinstance(node.op, ast.Add) else ast.Add()
        else: node.op = ast.Or() if isinstance(node.op, ast.And) else ast.And()
        yield f"{kind}@{node.lineno}", ast.unparse(t2)
class TO(Exception): pass
def alarm(*_): raise TO()
signal.signal(signal.SIGALRM, alarm)
def load(name, src):
    m = types.ModuleType(name); exec(compile(src, name, "exec"), m.__dict__); return m
def results(m, t, inputs, call):
    out = []
    for a in inputs:
        signal.alarm(2)
        try: out.append(call(m, t, json.loads(json.dumps(a))))
        except TO: out.append("TIMEOUT")
        except Exception as e: out.append("EXC:" + type(e).__name__)
        finally: signal.alarm(0)
    return out
src_run = (pathlib.Path(__file__).parent / "r5_run_py.py").read_text()
call = None
exec(src_run.split("class TO")[0].replace("C = json.load(open(sys.argv[1])); d = pathlib.Path(sys.argv[2])", ""), g := {})
call = g["call"]
summary = {"mutants": 0, "fail_vectors": 0, "pass_vectors_agree": 0, "pass_vectors_disagree": 0}
for t, p in P.items():
    src = (D / f"{t}.py").read_text()
    orig = load(t, src)
    vin = [c["args"] for c in p["cases"]]; vexp = [c["expect"] for c in p["cases"]]
    ex = EXTRA.get(t, [])
    oex = results(orig, t, ex, call)
    for name, msrc in mutants(src):
        summary["mutants"] += 1
        try: m = load(t, msrc)
        except Exception: summary["fail_vectors"] += 1; continue
        got = results(m, t, vin, call)
        if any(json.loads(json.dumps(g)) != e for g, e in zip(got, vexp)):
            summary["fail_vectors"] += 1; continue
        mex = results(m, t, ex, call)
        bad = [(a, o, r) for a, o, r in zip(ex, oex, mex) if json.loads(json.dumps(o)) != json.loads(json.dumps(r))]
        if bad:
            summary["pass_vectors_disagree"] += 1
            a, o, r = bad[0]
            print(f"{t} {name}: passes all {len(vin)} vectors, wrong on {len(bad)} of {len(ex)} extra inputs; e.g. {json.dumps(a, ensure_ascii=False)[:80]} -> {json.dumps(r, ensure_ascii=False)[:40]} (original {json.dumps(o, ensure_ascii=False)[:40]})")
        else:
            summary["pass_vectors_agree"] += 1
print(json.dumps(summary))
