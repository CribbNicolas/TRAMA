#!/usr/bin/env python3
"""Differential test of the round-4 state programs: random operation sequences, all six implementations
(3 Python, 3 Rust) per task. Usage: state_diff.py STATE_DIR SEED N. Builds one Rust binary per sample in a temp dir."""
import json, random, subprocess, sys, tempfile, pathlib, importlib.util
D, seed, N = pathlib.Path(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3])
R = random.Random(seed)
MAX = 2**63 - 1
def ival(): return R.choice([0, 1, 2, -1, R.randint(-5, 9), R.randint(0, 100), MAX, -MAX - 1])
def t():
    return "%02d:%02d:%02d" % (R.choice([0, 0, 1, 99, 100, R.randint(0, 200)]), R.randint(0, 59), R.randint(0, 59))
OPS = {
 "simple_linked_list": ["push", "pop", "peek", "count", "to_list", "reverse"],
 "linked_list": ["push", "pop", "unshift", "shift", "delete", "count"],
 "circular_buffer": ["write", "overwrite", "read", "clear"],
 "stopwatch": ["start", "stop", "lap", "reset", "advance", "state", "current_lap", "previous_laps", "total"],
 "bank_account": ["open", "close", "deposit", "withdraw", "balance"],
}
def gen(task):
    ops = []
    for _ in range(R.randint(0, 14)):
        o = R.choice(OPS[task])
        if task == "stopwatch": ops.append([o, t() if o == "advance" else ""])
        elif o in ("push", "unshift", "delete", "write", "overwrite", "deposit", "withdraw"): ops.append([o, ival() if task != "bank_account" else R.choice([0, -1, 1, 5, 50, 100, R.randint(1, 300)])])
        else: ops.append([o, 0])
    if task == "circular_buffer": return [R.choice([1, 1, 2, 3, 5]), ops]
    if task == "simple_linked_list": return [[ival() for _ in range(R.randint(0, 4))], ops]
    return [ops]
cases = {k: [gen(k) for _ in range(N)] for k in OPS}
res = {}
for s in ("s1", "s2", "s3"):
    for k in OPS:
        spec = importlib.util.spec_from_file_location(k, D / s / "py" / f"{k}.py"); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
        out = []
        for a in cases[k]:
            a2 = [x if not (isinstance(x, list) and x and isinstance(x[0], list)) else [tuple(o) for o in x] for x in a]
            try: out.append(m.run(*a2))
            except Exception as e: out.append("EXC:" + type(e).__name__)
        res.setdefault(k, {})["py" + s[1]] = out
def rs(x):
    return '"' + "".join("\\\\" if c == "\\" else '\\"' if c == '"' else c for c in x) + '"'
def ops_lit(ops, text):
    return "&[" + ", ".join(f"({rs(o)}.to_string(), {rs(a) + '.to_string()' if text else f'({a}i64)'})" for o, a in ops) + "]"
tmp = pathlib.Path(tempfile.mkdtemp())
for s in ("s1", "s2", "s3"):
    src = ["#![allow(unused)]"] + [f'#[path = "{(D / s / "rs" / (k + ".rs")).resolve()}"] mod {k};' for k in OPS]
    src.append('fn run<F: FnOnce() -> Vec<String> + std::panic::UnwindSafe>(f: F) -> String { match std::panic::catch_unwind(f) { Ok(v) => format!("[{}]", v.iter().map(|x| format!("{:?}", x)).collect::<Vec<_>>().join(",")), Err(_) => "\\"PANIC\\"".into() } }')
    src.append("fn main() { std::panic::set_hook(Box::new(|_| {})); let mut o: Vec<String> = Vec::new();")
    for k in OPS:
        for a in cases[k]:
            if k == "circular_buffer": call = f"circular_buffer::run({a[0]}usize, {ops_lit(a[1], False)})"
            elif k == "simple_linked_list": call = f"simple_linked_list::run(&[{', '.join(f'({x}i64)' if x != -MAX-1 else 'i64::MIN' for x in a[0])}], {ops_lit(a[1], False)})"
            elif k == "stopwatch": call = f"stopwatch::run({ops_lit(a[0], True)})"
            else: call = f"{k}::run({ops_lit([(o, x if x != -MAX-1 else 'i64::MIN') for o, x in a[0]], False).replace('(i64::MINi64)', 'i64::MIN')})"
            src.append(f"o.push(run(|| {call}));")
    src.append('println!("[{}]", o.join(",")); }')
    (tmp / f"{s}.rs").write_text("\n".join(src))
    r = subprocess.run(["rustc", "--edition", "2021", "-C", "overflow-checks=on", "-o", str(tmp / s), str(tmp / f"{s}.rs")], capture_output=True, text=True)
    if r.returncode: print(r.stderr[:2000]); sys.exit(1)
    allout = json.loads(subprocess.run([str(tmp / s)], capture_output=True, text=True, timeout=120).stdout)
    i = 0
    for k in OPS:
        res[k]["rs" + s[1]] = allout[i:i + N]; i += N
total = 0
for k in OPS:
    names = list(res[k])
    dis = [(cases[k][j], {n: res[k][n][j] for n in names}) for j in range(N) if any(res[k][n][j] != res[k][names[0]][j] for n in names)]
    total += len(dis)
    print(f"{k}: {len(dis)} of {N} sequences disagree")
    for a, rr in dis[:3]:
        print("   in ", json.dumps(a)[:200]); print("   out", json.dumps(rr)[:400])
print("total", total, "of", N * len(OPS))

