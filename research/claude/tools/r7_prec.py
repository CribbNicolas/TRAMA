#!/usr/bin/env python3
"""Round 7: does TRAMA group two operators the way Python and JavaScript do?

For every ordered pair of TRAMA's binary operators (and a unary operator before each),
`a OP1 b OP2 c` is parsed three times: by TRAMA's reference parser (via r7_tree.py),
by Python's own `ast` (`&&`, `||` and `!` written `and`, `or` and `not`), and by the
TypeScript compiler's parser, run with node. Each grouping is printed fully
bracketed; a row is a difference when TRAMA parses and its brackets differ from a
donor's. Python chains comparisons (`a < b < c`), so a pair of comparisons is compared
with JavaScript only.

    python3 r7_prec.py > data/round-7/precedence.tsv
"""
from __future__ import annotations

import ast
import itertools
import json
import pathlib
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import r7_tree  # noqa: E402

OPS = ["||", "&&", "==", "!=", "<", "<=", ">", ">=", "+", "-", "*", "/", "%"]
PY = {"||": "or", "&&": "and"}
PY_OP = {ast.Add: "+", ast.Sub: "-", ast.Mult: "*", ast.Div: "/", ast.Mod: "%",
         ast.Eq: "==", ast.NotEq: "!=", ast.Lt: "<", ast.LtE: "<=", ast.Gt: ">", ast.GtE: ">=",
         ast.And: "&&", ast.Or: "||", ast.USub: "-", ast.Not: "!"}

JS = r"""
const ts = require(process.argv[2]);
const exprs = JSON.parse(require('fs').readFileSync(0, 'utf8'));
function show(n) {
  if (ts.isParenthesizedExpression(n)) return show(n.expression);
  if (ts.isBinaryExpression(n)) return '(' + show(n.left) + ' ' + n.operatorToken.getText() + ' ' + show(n.right) + ')';
  if (ts.isPrefixUnaryExpression(n)) return '(' + ts.tokenToString(n.operator) + show(n.operand) + ')';
  return n.getText();
}
console.log(JSON.stringify(exprs.map(e => {
  const sf = ts.createSourceFile('x.ts', e, ts.ScriptTarget.Latest, true);
  return show(sf.statements[0].expression);
})));
"""


def trama(expr: str):
    try:
        stmts = r7_tree.statements(f"fn f(a: Int, b: Int, c: Int) = {expr}\n")
    except r7_tree.SyntaxProblem as problem:
        return "rejected: " + problem.message
    return render(stmts[0][1], expr)


def render(node, expr):
    """Bracket the tree; comparison operators are recovered from the source order."""
    toks = [t.text for t in r7_tree.ce.tokenize(expr) if t.kind != "eof"]
    cmp_ops = iter([t for t in toks if t in r7_tree.ce.COMPARISON])
    # In-order walk visits operators in source order, so comparison operators can be
    # taken from the token stream in that order.
    def walk(n):
        if n[0] == "name":
            return n[1]
        if n[0] == "unary":
            return f"({n[1]}{walk(n[2])})"
        if n[0] == "binary":
            left = walk(n[2])
            return f"({left} {n[1]} {walk(n[3])})"
        if n[0] == "compare":
            left = walk(n[1])
            op = next(cmp_ops)
            return f"({left} {op} {walk(n[2])})"
        raise ValueError(n)
    return walk(node)


def python(expr: str):
    text = expr
    for k, v in PY.items():
        text = text.replace(k, f" {v} ")
    text = text.replace("!", " not ").replace(" not =", "!=")
    tree = ast.parse(text.strip(), mode="eval").body

    def walk(n):
        if isinstance(n, ast.Name):
            return n.id
        if isinstance(n, ast.BinOp):
            return f"({walk(n.left)} {PY_OP[type(n.op)]} {walk(n.right)})"
        if isinstance(n, ast.BoolOp):
            out = walk(n.values[0])
            for v in n.values[1:]:
                out = f"({out} {PY_OP[type(n.op)]} {walk(v)})"
            return out
        if isinstance(n, ast.UnaryOp):
            return f"({PY_OP[type(n.op)]}{walk(n.operand)})"
        if isinstance(n, ast.Compare):
            if len(n.ops) > 1:
                return "chained"
            return f"({walk(n.left)} {PY_OP[type(n.ops[0])]} {walk(n.comparators[0])})"
        raise ValueError(ast.dump(n))
    return walk(tree)


def main():
    exprs = []
    for o1, o2 in itertools.product(OPS, OPS):
        exprs.append(f"a {o1} b {o2} c")
        for u in ("-", "!"):
            exprs.append(f"{u}a {o1} b")
    exprs = list(dict.fromkeys(exprs))
    npm = subprocess.run(["npm", "root", "-g"], capture_output=True, text=True).stdout.strip()
    js = json.loads(subprocess.run(["node", "-e", JS, "x", npm + "/typescript"], input=json.dumps(exprs),
                                   capture_output=True, text=True, check=True).stdout)
    print("expr\ttrama\tpython\tjs\tdiffers")
    for e, j in zip(exprs, js):
        t = trama(e)
        p = python(e)
        differs = []
        if not t.startswith("rejected"):
            if p != "chained" and p != t:
                differs.append("python")
            if j != t:
                differs.append("js")
        print(f"{e}\t{t}\t{p}\t{j}\t{','.join(differs)}")


if __name__ == "__main__":
    main()
