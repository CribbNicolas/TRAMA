// Round 9, Rust: the nearest spelling of J3's adversarial cases that have a run-time answer.
// A failure (TRAMA `fail`) is an `Err` returned with `?`; a panic is caught and printed as "panic".
use std::collections::HashMap;
use std::panic;

#[derive(Debug)]
enum F { Empty, BadA, BadB, Stop, Zero }

fn run<T: std::fmt::Debug>(id: &str, f: impl FnOnce() -> T + panic::UnwindSafe) {
    let r = match panic::catch_unwind(f) { Ok(v) => format!("{:?}", v), Err(_) => "panic".to_string() };
    println!("{}\t{}", id, r);
}

fn head(xs: &[u64]) -> Result<u64, F> { if xs.is_empty() { return Err(F::Empty) } Ok(xs[0]) }
fn a1(xs: &[u64]) -> Result<u64, F> { Ok(xs[0] + head(xs)?) }
fn fa() -> Result<u64, F> { Err(F::BadA) }
fn fb() -> Result<u64, F> { Err(F::BadB) }
fn add(x: u64, y: u64) -> u64 { x + y }
fn a3() -> Result<u64, F> { Ok(add(fa()?, fb()?)) }
fn boom() -> Result<u64, F> { Err(F::Stop) }
fn a4(xs: &[u64]) -> Result<Vec<u64>, F> { let mut out = xs.to_vec(); let n = out.len(); out[n] = boom()?; Ok(out) }
fn a5(xs: &[u64], i: usize, j: usize) -> Vec<u64> { let mut out = xs.to_vec(); (out[i], out[j]) = (out[j], 7); out }
fn b1_clone(xs: &[u64]) -> Vec<u64> { let mut out = xs.to_vec(); for x in out.clone() { out.push(x) } out }
fn b3(xs: &[u64]) -> u64 {
    let mut rest = xs.to_vec(); let mut total = 0;
    for i in 0..rest.len() { rest.pop(); if i < rest.len() { total += rest[i] } }
    total
}
fn b3_count(xs: &[u64]) -> u64 { let mut rest = xs.to_vec(); let mut n = 0; for _i in 0..rest.len() { rest.pop(); n += 1 } n }
fn inv(x: u64) -> Result<u64, F> { if x == 0 { return Err(F::Zero) } Ok(100 / x) }
fn key(x: u64) -> u64 { if x == 0 { panic!("Zero") } x }
fn j2() -> usize {
    let mut t = vec![1];
    let r = (|| -> Result<usize, F> { t.push(2); if t.len() > 1 { return Err(F::Stop) } Ok(0) })().unwrap_or(1);
    t.len() + r
}
fn k1(xs: &[u64]) -> Vec<u64> { let mut out = xs.to_vec(); out.push(out.len() as u64); out.extend(out.clone()); out }

fn main() {
    panic::set_hook(Box::new(|_| {}));
    run("A1 xs[0] + head(xs)? on []", || a1(&[]));
    run("A2 xs.len() > 0 && xs[0] == 1 on []", || { let xs: Vec<u64> = vec![]; !xs.is_empty() && xs[0] == 1 });
    run("A3 add(fa()?, fb()?)", || a3());
    run("A4 let n = out.len(); out[n] = boom()?", || a4(&[]));
    run("A5 (out[i], out[j]) = (out[j], 7) with i = j = 0", || a5(&[1, 2], 0, 0));
    run("B1 for x in out.clone() { out.push(x) }", || b1_clone(&[1, 2]));
    run("B3 for i in 0..rest.len()", || b3(&[1, 2, 3, 4]));
    run("B3b iterations of 0..rest.len() when the body shortens rest", || b3_count(&[1, 2, 3, 4]));
    run("G5 iter().map(inv).take(1).collect::<Result<_, _>>()", || [5u64, 0].iter().map(|&x| inv(x)).take(1).collect::<Result<Vec<_>, _>>());
    run("G5 collect first, then take", || [5u64, 0].iter().map(|&x| inv(x)).collect::<Result<Vec<_>, _>>().map(|v| v.into_iter().take(1).collect::<Vec<_>>()));
    run("G6 sort_by_key(key) on [0]", || { let mut v = vec![0u64]; v.sort_by_key(|&x| key(x)); v });
    run("G6 sort_by_cached_key(key) on [0]", || { let mut v = vec![0u64]; v.sort_by_cached_key(|&x| key(x)); v });
    run("G6 sort_by_key(key) on [0, 1]", || { let mut v = vec![0u64, 1]; v.sort_by_key(|&x| key(x)); v });
    run("G6b key calls when sorting 5 elements: sort_by_key", || { let mut n = 0; let mut v = vec![3u64, 1, 2, 5, 4]; v.sort_by_key(|&x| { n += 1; x }); n });
    run("G6b key calls when sorting 5 elements: sort_by_cached_key", || { let mut n = 0; let mut v = vec![3u64, 1, 2, 5, 4]; v.sort_by_cached_key(|&x| { n += 1; x }); n });
    run("I2 HashMap: more than one key order among 50 fresh maps", || (0..50).map(|_| { let mut m: HashMap<&str, u64> = HashMap::from([("a", 1), ("b", 2)]); m.insert("a", 3); m.keys().copied().collect::<Vec<_>>().concat() }).collect::<std::collections::BTreeSet<_>>().len() > 1);
    run("I3 HashMap::from([(a, 1), (a, 2)]).len()", || HashMap::from([("a", 1), ("a", 2)]).len());
    run("I5 (5..2).len()", || (5..2).len());
    run("J2 updates before a caught failure", || j2());
    run("K1 out.push(out.len()); out.extend(out.clone())", || k1(&[5]));
}
