# Generates a Rust test main for one arm from prompts.json. Usage: gen_rust_harness.py prompts.json ARM solutions.rs [shim.rs] > main.rs
# ARM = R (model-written Rust: borrowed params, usize) or T (TRAMA translated by scheme S: owned params, u64).
import json, sys
P = [p for p in json.load(open(sys.argv[1])) if p["pilot"]]
arm = sys.argv[2]
MIN = -2**63
def i(n): return "i64::MIN" if n == MIN else f"({n}i64)"
def s(x): return json.dumps(x, ensure_ascii=False)
def S(x): return s(x) + ".to_string()"
def vec(xs, f): return "vec![" + ", ".join(f(x) for x in xs) + "]"
ix = "usize" if arm == "R" else "u64"
def own(v): return ("&" + v) if arm == "R" else v
def call(t, a, e):
    if t == "sieve_count": return f"sieve_count({a[0]}u64) == {e}{'u64' if arm=='R' else 'i64'}"
    if t == "apply_swaps": return f"apply_swaps({own(vec(a[0], i))}, {own(vec(a[1], lambda p: f'({p[0]}{ix}, {p[1]}{ix})'))}) == {vec(e, i)}"
    if t == "ledger":
        acc = lambda x: f"Account {{ name: {S(x[0])}, cents: {x[1]}u64 }}"
        tr = lambda x: f"Transfer {{ from: {S(x[0])}, to: {S(x[1])}, cents: {x[2]}u64 }}"
        return f"ledger({own(vec(a[0], acc))}, {own(vec(a[1], tr))}) == {vec(e, acc)}"
    if t == "rpn":
        arg = ("&" + vec(a[0], s)) if arm == "R" else vec(a[0], S)
        return f"rpn({arg}).ok() == " + ("None" if e == "error" else f"Some({i(e['ok'])})")
    if t == "caesar": return f"caesar({s(a[0]) if arm=='R' else S(a[0])}, {i(a[1])}) == {s(e)}"
    if t in ("rle",): return f"{t}({s(a[0]) if arm=='R' else S(a[0])}) == {s(e)}"
    if t == "parse_pairs": return f"parse_pairs({s(a[0]) if arm=='R' else S(a[0])}) == {vec(e, lambda p: f'({S(p[0])}, {S(p[1])})')}"
    if t == "truncate": return f"truncate({s(a[0]) if arm=='R' else S(a[0])}, {a[1]}{ix}) == {s(e)}"
    if t == "midpoint": return f"midpoint({i(a[0])}, {i(a[1])}) == {i(e)}"
    if t == "checked_sum":
        exp = "None" if e == "overflow" else f"Some({i(e['ok'])})"
        return f"checked_sum({own(vec(a[0], i))})" + ("" if arm == "R" else ".ok()") + f" == {exp}"
    if t == "isqrt": return f"isqrt({a[0]}u64) == {e}u64"
    if t == "format_cents": return f"format_cents({i(a[0])}) == {s(e)}"
    raise SystemExit(t)
out = ["#![allow(unused)]", "use std::panic::{catch_unwind, AssertUnwindSafe};"]
if arm == "T": out += [open(sys.argv[4]).read(), "mod sol {", open(sys.argv[3]).read(), "}"]
else: out += ["mod sol {", open(sys.argv[3]).read(), "}"]
out += ["use sol::*;", "fn main() {", "  std::panic::set_hook(Box::new(|_| {}));"]
for p in P:
    out.append(f"  {{ let mut ok = 0; let mut bad: Vec<usize> = vec![];")
    for k, c in enumerate(p["cases"]):
        out.append(f"    if catch_unwind(AssertUnwindSafe(|| {call(p['id'], c['args'], c['expect'])})).unwrap_or(false) {{ ok += 1 }} else {{ bad.push({k}) }}")
    out.append(f"    println!(\"{p['id']}\\t{{}}\\t{len(p['cases'])}\\t{{:?}}\", ok, bad); }}")
out.append("}")
print("\n".join(out))
