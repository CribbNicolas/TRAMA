// Translated (v0 naive, v1 mechanical, v2 with the optimisations named in SCHEME.md) against direct and expert Rust.
#![allow(dead_code, unused_variables)]
mod trama_rt;
use std::collections::HashMap;
use std::hint::black_box;
use std::rc::Rc;
use std::time::Instant;
use trama_rt::*;
const P: Pos = "bench 0:0";

// ---------------- kernel.norm2
fn norm2_v1(xs: &List<f32>) -> f32 { let t1 = map(xs, |x| *x * *x); sum_f32(&t1) }
fn norm2_v2(xs: &List<f32>) -> f32 { let mut s = 0.0f32; for x in xs.iter() { s += *x * *x; } s } // stages fused
fn norm2_direct(xs: &[f32]) -> f32 { xs.iter().map(|x| x * x).sum() }
fn norm2_expert(xs: &[f32]) -> f32 { // reorders the sum: not the value TRAMA defines
    let mut acc = [0.0f32; 16];
    let ch = xs.chunks_exact(16);
    let rem = ch.remainder();
    for c in ch { for k in 0..16 { acc[k] += c[k] * c[k]; } }
    let mut s: f32 = acc.iter().sum();
    for x in rem { s += x * x; }
    s
}

// ---------------- kernel.histogram
fn hist_v1(data: &List<u8>) -> List<Nat> {
    let mut counts = repeat(0u64, 256);
    for byte in data.iter() { let c = at_mut(&mut counts, to_nat_u8(*byte), P); *c = add_n(*c, 1, P); }
    counts
}
fn hist_v2(data: &List<u8>) -> List<Nat> { // uniqueness tested once, outside the loop
    let mut counts = repeat(0u64, 256);
    let c = Rc::make_mut(&mut counts);
    for byte in data.iter() { let k = ix(to_nat_u8(*byte), c.len(), P); c[k] = add_n(c[k], 1, P); }
    counts
}
fn hist_direct(data: &[u8]) -> Vec<u64> { let mut c = vec![0u64; 256]; for &b in data { c[b as usize] += 1; } c }
fn hist_expert(data: &[u8]) -> Vec<u64> {
    let mut t = [[0u64; 256]; 4];
    let ch = data.chunks_exact(4);
    let rem = ch.remainder();
    for c in ch { t[0][c[0] as usize] += 1; t[1][c[1] as usize] += 1; t[2][c[2] as usize] += 1; t[3][c[3] as usize] += 1; }
    for &b in rem { t[0][b as usize] += 1; }
    (0..256).map(|i| t[0][i] + t[1][i] + t[2][i] + t[3][i]).collect()
}

// ---------------- bench.scatter
fn bump_v0(xs: List<Int>, i: Nat, d: Int) -> List<Int> { // every use counts a reference
    let mut ys = xs.clone();
    { let c = at_mut(&mut ys, i, P); *c = add_i(*c, d, P); }
    ys.clone()
}
fn scatter_v0(n: Nat, rounds: Nat) -> Int {
    let mut acc = repeat(0i64, n);
    let mut seed: Int = 12345;
    for r in 0..rounds {
        seed = rem_i(add_i(mul_i(seed, 1103515245, P), 12345, P), 2147483648, P);
        acc = bump_v0(acc.clone(), rem_n(to_nat_i(seed, P), n, P), 1);
        let c = at_mut(&mut acc, rem_n(r, n, P), P); *c = add_i(*c, 2, P);
    }
    sum_i(&acc, P)
}
fn bump_v1(xs: List<Int>, i: Nat, d: Int) -> List<Int> { // the last use of a name moves it
    let mut ys = xs;
    { let c = at_mut(&mut ys, i, P); *c = add_i(*c, d, P); }
    ys
}
fn scatter_v1(n: Nat, rounds: Nat) -> Int {
    let mut acc = repeat(0i64, n);
    let mut seed: Int = 12345;
    for r in 0..rounds {
        seed = rem_i(add_i(mul_i(seed, 1103515245, P), 12345, P), 2147483648, P);
        acc = bump_v1(acc, rem_n(to_nat_i(seed, P), n, P), 1);
        let c = at_mut(&mut acc, rem_n(r, n, P), P); *c = add_i(*c, 2, P);
    }
    sum_i(&acc, P)
}
fn scatter_direct(n: usize, rounds: usize) -> i64 {
    let mut acc = vec![0i64; n];
    let mut seed: i64 = 12345;
    for r in 0..rounds {
        seed = (seed * 1103515245 + 12345) % 2147483648;
        acc[seed as usize % n] += 1;
        acc[r % n] += 2;
    }
    acc.iter().sum()
}

// ---------------- bench.make / bench.report
#[derive(Clone, PartialEq, Debug)]
enum Status { Pending, Paid, Refunded { reason: Str } }
#[derive(Clone, PartialEq, Debug)]
struct Order { id: Nat, customer: Str, total: Int, status: Status }
#[inline(always)]
fn make_one(i: Nat, customers: Nat) -> Order {
    Order {
        id: i,
        customer: Str::from(format!("c{}", rem_n(mul_n(i, 7919, P), customers, P))),
        total: add_i(to_int_n(rem_n(i, 1000, P), P), 1, P),
        status: if rem_n(i, 3, P) == 0 { Status::Pending } else { Status::Paid },
    }
}
fn make_v1(n: Nat, customers: Nat) -> List<Order> { let t0 = range(0, n); map(&t0, |i| make_one(*i, customers)) }
fn report_v1(orders: &List<Order>, k: Nat) -> List<(Str, Int)> {
    let t1 = map(orders, |o| Order { total: div_i(mul_i(o.total, 9, P), 10, P), ..o.clone() });
    let t2 = filter(&t1, |o| o.status == Status::Paid);
    drop(t1);
    let t3 = group_by(&t2, |o| o.customer.clone());
    drop(t2);
    let t4 = map_pairs(&t3, |c, os| (c.clone(), sum_by_i(os, |o| o.total, P)));
    drop(t3);
    let t5 = sort_desc(&t4, |t| t.1);
    drop(t4);
    take(&t5, k)
}
fn make_v2(n: Nat, customers: Nat) -> List<Order> { Rc::new((0..n).map(|i| make_one(i, customers)).collect()) }
fn report_v2(orders: List<Order>, k: Nat) -> List<(Str, Int)> { // owned argument, stages fused, elements moved
    let it = Rc::unwrap_or_clone(orders).into_iter()
        .map(|mut o| { o.total = div_i(mul_i(o.total, 9, P), 10, P); o })
        .filter(|o| o.status == Status::Paid);
    let mut m: OMap<Str, List<Order>> = OMap::new();
    for x in it {
        match m.index.get(&x.customer) {
            Some(&i) => Rc::make_mut(&mut m.entries[i].1).push(x),
            None => { m.index.insert(x.customer.clone(), m.entries.len()); m.entries.push((x.customer.clone(), Rc::new(vec![x]))); }
        }
    }
    let mut t4: Vec<(Str, Int)> = m.entries.iter().map(|(c, os)| (c.clone(), sum_by_i(os, |o| o.total, P))).collect();
    drop(m);
    t4.sort_by(|a, b| b.1.cmp(&a.1));
    t4.truncate(k as usize);
    Rc::new(t4)
}
fn report_v3(orders: List<Order>, k: Nat) -> List<(Str, Int)> { // v2 plus: a group that is only summed is never built
    let it = Rc::unwrap_or_clone(orders).into_iter()
        .map(|mut o| { o.total = div_i(mul_i(o.total, 9, P), 10, P); o })
        .filter(|o| o.status == Status::Paid);
    let mut index: HashMap<Str, usize> = HashMap::new();
    let mut acc: Vec<(Str, i128)> = Vec::new();
    for x in it {
        match index.get(&x.customer) {
            Some(&i) => acc[i].1 += x.total as i128,
            None => { index.insert(x.customer.clone(), acc.len()); acc.push((x.customer, x.total as i128)); }
        }
    }
    let mut t4: Vec<(Str, Int)> = acc.into_iter().map(|(c, t)| (c, Int::try_from(t).unwrap_or_else(|_| trama_panic("overflow", P)))).collect();
    t4.sort_by(|a, b| b.1.cmp(&a.1));
    t4.truncate(k as usize);
    Rc::new(t4)
}
enum StatusD { Pending, Paid, Refunded(String) }
struct OrderD { id: u64, customer: String, total: i64, status: StatusD }
fn make_direct(n: usize, customers: usize) -> Vec<OrderD> {
    (0..n).map(|i| OrderD { id: i as u64, customer: format!("c{}", i * 7919 % customers), total: (i % 1000) as i64 + 1, status: if i % 3 == 0 { StatusD::Pending } else { StatusD::Paid } }).collect()
}
fn report_direct(orders: &[OrderD], k: usize) -> Vec<(String, i64)> {
    let mut index: HashMap<&str, usize> = HashMap::new();
    let mut acc: Vec<(&str, i64)> = Vec::new();
    for o in orders {
        if let StatusD::Paid = o.status {
            let t = o.total * 9 / 10;
            match index.get(o.customer.as_str()) {
                Some(&i) => acc[i].1 += t,
                None => { index.insert(&o.customer, acc.len()); acc.push((&o.customer, t)); }
            }
        }
    }
    acc.sort_by(|a, b| b.1.cmp(&a.1));
    acc.truncate(k);
    acc.into_iter().map(|(c, t)| (c.to_string(), t)).collect()
}

// ---------------- bench.fib
fn fib_v1(n: Nat, depth: u32) -> Nat { // checked arithmetic and the depth limit of TRAMA-02 §4.5
    if depth > 100_000 { trama_panic("depth limit", P) }
    if n < 2 { n } else { add_n(fib_v1(sub_n(n, 1, P), depth + 1), fib_v1(sub_n(n, 2, P), depth + 1), P) }
}
fn fib_v2(n: Nat) -> Nat { if n < 2 { n } else { add_n(fib_v2(sub_n(n, 1, P)), fib_v2(sub_n(n, 2, P)), P) } }
fn fib_direct(n: u64) -> u64 { if n < 2 { n } else { fib_direct(n - 1) + fib_direct(n - 2) } }

fn timed<R>(reps: usize, mut f: impl FnMut() -> R) -> (f64, f64, R) {
    let mut ts = Vec::new();
    let mut last = None;
    for _ in 0..reps { let t = Instant::now(); let r = f(); ts.push(t.elapsed().as_secs_f64() * 1e3); last = Some(r); }
    ts.sort_by(|a, b| a.partial_cmp(b).unwrap());
    (ts[0], ts[ts.len() / 2], last.unwrap())
}
fn out(name: &str, v: &str, t: (f64, f64, String)) { println!("rust {name} {v} min_ms {:.2} med_ms {:.2} check {}", t.0, t.1, t.2); }

fn main() {
    let a: Vec<String> = std::env::args().collect();
    let (b, v) = (a[1].as_str(), a[2].as_str());
    let size: usize = a[3].parse().unwrap();
    let reps = 7;
    match b {
        "norm2" => {
            let raw: Vec<f32> = (0..size).map(|k| ((k * 2654435761usize) % 2001) as f32 / 1000.0 - 1.0).collect();
            let t = match v {
                "v1" => { let xs = list(raw); timed(reps, || format!("{:08x}", norm2_v1(black_box(&xs)).to_bits())) }
                "v2" => { let xs = list(raw); timed(reps, || format!("{:08x}", norm2_v2(black_box(&xs)).to_bits())) }
                "direct" => timed(reps, || format!("{:08x}", norm2_direct(black_box(&raw)).to_bits())),
                _ => timed(reps, || format!("{:08x}", norm2_expert(black_box(&raw)).to_bits())),
            };
            out(b, v, t);
        }
        "hist" => {
            let raw: Vec<u8> = (0..size).map(|k| ((k * 2654435761usize) >> 7) as u8).collect();
            let ck = |h: &[u64]| format!("{}", h.iter().enumerate().map(|(i, c)| (i as u64 + 1) * c).sum::<u64>());
            let t = match v {
                "v1" => { let xs = list(raw); timed(reps, || ck(&hist_v1(black_box(&xs)))) }
                "v2" => { let xs = list(raw); timed(reps, || ck(&hist_v2(black_box(&xs)))) }
                "direct" => timed(reps, || ck(&hist_direct(black_box(&raw)))),
                _ => timed(reps, || ck(&hist_expert(black_box(&raw)))),
            };
            out(b, v, t);
        }
        "scatter" => {
            let n = 100_000u64;
            let t = match v {
                "v0" => timed(3, || scatter_v0(black_box(n), size as u64).to_string()),
                "v1" => timed(reps, || scatter_v1(black_box(n), size as u64).to_string()),
                _ => timed(reps, || scatter_direct(black_box(n as usize), size).to_string()),
            };
            out(b, v, t);
        }
        "report" => {
            let (customers, k) = (50_000u64, 10u64);
            let ck = |r: &[(String, i64)]| r.iter().map(|(c, t)| format!("{c}:{t}")).collect::<Vec<_>>().join(",");
            let own = |r: List<(Str, Int)>| r.iter().map(|(c, t)| (c.to_string(), *t)).collect::<Vec<_>>();
            let mut make_ms = Vec::new();
            let t = timed(5, || {
                let t0 = Instant::now();
                match v {
                    "v1" => { let o = make_v1(size as u64, customers); make_ms.push(t0.elapsed().as_secs_f64() * 1e3); let r = report_v1(&o, k); drop(o); ck(&own(r)) }
                    "v2" => { let o = make_v2(size as u64, customers); make_ms.push(t0.elapsed().as_secs_f64() * 1e3); ck(&own(report_v2(o, k))) }
                    "v3" => { let o = make_v2(size as u64, customers); make_ms.push(t0.elapsed().as_secs_f64() * 1e3); ck(&own(report_v3(o, k))) }
                    _ => { let o = make_direct(size, customers as usize); make_ms.push(t0.elapsed().as_secs_f64() * 1e3); let r = report_direct(&o, k as usize); drop(o); ck(&r) }
                }
            });
            make_ms.sort_by(|a, b| a.partial_cmp(b).unwrap());
            println!("rust report {v} make_min_ms {:.2}", make_ms[0]);
            out(b, v, (t.0, t.1, t.2[..40.min(t.2.len())].to_string()));
        }
        _ => {
            let t = match v {
                "v1" => timed(reps, || fib_v1(black_box(size as u64), 0).to_string()),
                "v2" => timed(reps, || fib_v2(black_box(size as u64)).to_string()),
                _ => timed(reps, || fib_direct(black_box(size as u64)).to_string()),
            };
            out(b, v, t);
        }
    }
}
