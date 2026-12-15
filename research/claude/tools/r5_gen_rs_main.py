#!/usr/bin/env python3
"""Write a Rust main that runs one sample's 24 census-kit solutions on generated cases and prints one JSON line
per prompt. Usage: gen_rs_main.py CASES_JSON SAMPLE_RS_DIR > main.rs. Each call runs under catch_unwind; a panic
prints "PANIC". Build with overflow checks on, as the census protocol pins for Rust."""
import json, sys, pathlib
C = json.load(open(sys.argv[1])); d = pathlib.Path(sys.argv[2])
def i(n): return "i64::MIN" if n == -2**63 else f"({n}i64)"
def s(x):
    if not isinstance(x, str): return json.dumps(x, ensure_ascii=False)
    return '"' + "".join("\\\\" if c == "\\" else '\\"' if c == '"' else c if (32 <= ord(c) < 127 or ord(c) > 159) else "\\u{%x}" % ord(c) for c in x) + '"'
def v(xs, f): return "vec![" + ", ".join(f(x) for x in xs) + "]"
def u(n): return f"({n}u64)"
def z(n): return f"({n}usize)"
E = {
 "sieve_count": lambda a: f"J::j(&sieve_count::sieve_count({z(a[0])}))",
 "rotate_left": lambda a: f"J::j(&rotate_left::rotate_left(&{v(a[0], i)}, {u(a[1])}))",
 "apply_swaps": lambda a: f"J::j(&apply_swaps::apply_swaps(&{v(a[0], i)}, &{v(a[1], lambda p: f'({z(p[0])}, {z(p[1])})')}))",
 "histogram": lambda a: f"J::j(&histogram::histogram(&{v(a[0], i)}).to_vec())",
 "ledger": lambda a: "{ use ledger::*; let r = ledger(&" + v(a[0], lambda x: f"Account {{ name: {s(x[0])}.to_string(), cents: {u(x[1])} }}") +
     ", &" + v(a[1], lambda x: f"Transfer {{ from: {s(x[0])}.to_string(), to: {s(x[1])}.to_string(), cents: {u(x[2])} }}") +
     "); J::j(&r.iter().map(|x| (x.name.clone(), x.cents)).collect::<Vec<_>>()) }",
 "life_step": lambda a: f"J::j(&life_step::life_step(&{v(a[0], lambda row: v(row, lambda b: 'true' if b else 'false'))}))",
 "running_max": lambda a: f"J::j(&running_max::running_max(&{v(a[0], i)}))",
 "rpn": lambda a: f"match rpn::rpn(&{v(a[0], s)} as &[&str]) {{ Ok(n) => format!(\"{{{{\\\"ok\\\": {{}}}}}}\", n), Err(_) => \"\\\"error\\\"\".to_string() }}",
 "word_count": lambda a: f"J::j(&word_count::word_count({s(a[0])}))",
 "is_palindrome": lambda a: f"J::j(&is_palindrome::is_palindrome({s(a[0])}))",
 "caesar": lambda a: f"J::j(&caesar::caesar({s(a[0])}, {i(a[1])}))",
 "rle": lambda a: f"J::j(&rle::rle({s(a[0])}))",
 "parse_pairs": lambda a: f"J::j(&parse_pairs::parse_pairs({s(a[0])}))",
 "reverse_words": lambda a: f"J::j(&reverse_words::reverse_words({s(a[0])}))",
 "truncate": lambda a: f"J::j(&truncate::truncate({s(a[0])}, {z(a[1])}))",
 "common_prefix": lambda a: f"J::j(&common_prefix::common_prefix(&{v(a[0], s)} as &[&str]))",
 "wrap_index": lambda a: f"J::j(&wrap_index::wrap_index({i(a[0])}, {u(a[1])}))",
 "midpoint": lambda a: f"J::j(&midpoint::midpoint({i(a[0])}, {i(a[1])}))",
 "checked_sum": lambda a: f"match checked_sum::checked_sum(&{v(a[0], i)}).to_opt() {{ Some(n) => format!(\"{{{{\\\"ok\\\": {{}}}}}}\", n), None => \"\\\"overflow\\\"\".to_string() }}",
 "mod_pow": lambda a: f"J::j(&mod_pow::mod_pow(({a[0]}u64).try_into().unwrap(), {u(a[1])}, {u(a[2])}))",
 "isqrt": lambda a: f"J::j(&isqrt::isqrt({u(a[0])}))",
 "format_cents": lambda a: f"J::j(&format_cents::format_cents({i(a[0])}))",
 "floor_div_mod": lambda a: f"J::j(&floor_div_mod::floor_div_mod({i(a[0])}, {i(a[1])}))",
 "hms": lambda a: f"J::j(&hms::hms({u(a[0])}))",
}
out = ["#![allow(unused)]"]
for t in C:
    out.append(f"#[path = \"{(d / (t + '.rs')).resolve()}\"] mod {t};")
out.append(r'''
trait J { fn j(&self) -> String; }
macro_rules! num { ($($t:ty),*) => { $(impl J for $t { fn j(&self) -> String { self.to_string() } })* } }
num!(i64, u64, usize, u32, i32);
impl J for bool { fn j(&self) -> String { self.to_string() } }
impl J for String { fn j(&self) -> String { let mut o = String::from("\""); for c in self.chars() { match c { '"' => o.push_str("\\\""), '\\' => o.push_str("\\\\"), c if (c as u32) < 0x20 => o.push_str(&format!("\\u{:04x}", c as u32)), c => o.push(c) } } o.push('"'); o } }
impl<T: J> J for Vec<T> { fn j(&self) -> String { format!("[{}]", self.iter().map(|x| x.j()).collect::<Vec<_>>().join(", ")) } }
impl<A: J, B: J> J for (A, B) { fn j(&self) -> String { format!("[{}, {}]", self.0.j(), self.1.j()) } }
trait ToOpt { fn to_opt(self) -> Option<i64>; }
impl ToOpt for Option<i64> { fn to_opt(self) -> Option<i64> { self } }
impl<E> ToOpt for Result<i64, E> { fn to_opt(self) -> Option<i64> { self.ok() } }
fn run<F: FnOnce() -> String + std::panic::UnwindSafe>(f: F) -> String { std::panic::catch_unwind(f).unwrap_or_else(|_| "\"PANIC\"".to_string()) }
fn main() {
    std::panic::set_hook(Box::new(|_| {}));
    let mut first = true;
    print!("{{");''')
for t, cases in C.items():
    out.append(f'    print!("{{}}\\"{t}\\": [", if first {{ "" }} else {{ ", " }}); first = false;')
    for k, a in enumerate(cases):
        out.append(f'    print!("{{}}{{}}", if {k} == 0 {{ "" }} else {{ ", " }}, run(|| {E[t](a)}));')
    out.append('    print!("]");')
out.append('    println!("}}");\n}')
print("\n".join(out))
