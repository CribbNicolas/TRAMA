#![allow(unused)]
use std::panic::{catch_unwind, AssertUnwindSafe};
mod sol {

pub fn sieve_count(n: u64) -> u64 {
    let n = n as usize;
    if n < 3 {
        return 0;
    }
    let mut composite = vec![false; n];
    let mut count = 0;
    for i in 2..n {
        if !composite[i] {
            count += 1;
            let mut j = i * i;
            while j < n {
                composite[j] = true;
                j += i;
            }
        }
    }
    count
}

pub fn apply_swaps(xs: &[i64], swaps: &[(usize, usize)]) -> Vec<i64> {
    let mut out = xs.to_vec();
    for &(a, b) in swaps {
        if a < out.len() && b < out.len() {
            out.swap(a, b);
        }
    }
    out
}

#[derive(Clone, Debug, PartialEq)]
pub struct Account {
    pub name: String,
    pub cents: u64,
}

pub struct Transfer {
    pub from: String,
    pub to: String,
    pub cents: u64,
}

pub fn ledger(accounts: &[Account], transfers: &[Transfer]) -> Vec<Account> {
    let mut out = accounts.to_vec();
    for t in transfers {
        if t.from == t.to {
            continue;
        }
        let src = out.iter().position(|a| a.name == t.from);
        let dst = out.iter().position(|a| a.name == t.to);
        if let (Some(i), Some(j)) = (src, dst) {
            if out[i].cents >= t.cents {
                out[i].cents -= t.cents;
                out[j].cents += t.cents;
            }
        }
    }
    out
}

pub fn rpn(tokens: &[&str]) -> Result<i64, String> {
    let mut stack: Vec<i64> = Vec::new();
    for &t in tokens {
        match t {
            "+" | "-" | "*" => {
                let b = stack.pop().ok_or("too few values")?;
                let a = stack.pop().ok_or("too few values")?;
                stack.push(match t {
                    "+" => a + b,
                    "-" => a - b,
                    _ => a * b,
                });
            }
            _ => stack.push(t.parse::<i64>().map_err(|e| e.to_string())?),
        }
    }
    if stack.len() == 1 {
        Ok(stack[0])
    } else {
        Err("bad expression".to_string())
    }
}

pub fn caesar(s: &str, k: i64) -> String {
    let shift = k.rem_euclid(26) as u8;
    s.chars()
        .map(|c| {
            if c.is_ascii_lowercase() {
                ((c as u8 - b'a' + shift) % 26 + b'a') as char
            } else if c.is_ascii_uppercase() {
                ((c as u8 - b'A' + shift) % 26 + b'A') as char
            } else {
                c
            }
        })
        .collect()
}

pub fn rle(s: &str) -> String {
    let mut out = String::new();
    let mut chars = s.chars().peekable();
    while let Some(c) = chars.next() {
        let mut count = 1;
        while chars.peek() == Some(&c) {
            chars.next();
            count += 1;
        }
        out.push(c);
        out.push_str(&count.to_string());
    }
    out
}

pub fn parse_pairs(s: &str) -> Vec<(String, String)> {
    let mut out: Vec<(String, String)> = Vec::new();
    for entry in s.split(';') {
        if let Some((k, v)) = entry.split_once('=') {
            let k = k.trim();
            let v = v.trim();
            if let Some(p) = out.iter_mut().find(|(key, _)| key == k) {
                p.1 = v.to_string();
            } else {
                out.push((k.to_string(), v.to_string()));
            }
        }
    }
    out
}

pub fn truncate(s: &str, n: usize) -> String {
    if s.chars().count() <= n {
        s.to_string()
    } else {
        let mut out: String = s.chars().take(n).collect();
        out.push_str("...");
        out
    }
}

pub fn midpoint(a: i64, b: i64) -> i64 {
    (a as i128 + b as i128).div_euclid(2) as i64
}

pub fn checked_sum(xs: &[i64]) -> Option<i64> {
    let total: i128 = xs.iter().map(|&x| x as i128).sum();
    i64::try_from(total).ok()
}

pub fn isqrt(n: u64) -> u64 {
    if n < 2 {
        return n;
    }
    let mut r = (n as f64).sqrt() as u64;
    while r * r > n {
        r -= 1;
    }
    while (r + 1) * (r + 1) <= n {
        r += 1;
    }
    r
}

pub fn format_cents(c: i64) -> String {
    let sign = if c < 0 { "-" } else { "" };
    let abs = c.unsigned_abs();
    format!("{}{}.{:02}", sign, abs / 100, abs % 100)
}

}
use sol::*;
fn main() {
  std::panic::set_hook(Box::new(|_| {}));
  { let mut ok = 0; let mut bad: Vec<usize> = vec![];
    if catch_unwind(AssertUnwindSafe(|| sieve_count(0u64) == 0u64)).unwrap_or(false) { ok += 1 } else { bad.push(0) }
    if catch_unwind(AssertUnwindSafe(|| sieve_count(1u64) == 0u64)).unwrap_or(false) { ok += 1 } else { bad.push(1) }
    if catch_unwind(AssertUnwindSafe(|| sieve_count(2u64) == 0u64)).unwrap_or(false) { ok += 1 } else { bad.push(2) }
    if catch_unwind(AssertUnwindSafe(|| sieve_count(3u64) == 1u64)).unwrap_or(false) { ok += 1 } else { bad.push(3) }
    if catch_unwind(AssertUnwindSafe(|| sieve_count(10u64) == 4u64)).unwrap_or(false) { ok += 1 } else { bad.push(4) }
    if catch_unwind(AssertUnwindSafe(|| sieve_count(97u64) == 24u64)).unwrap_or(false) { ok += 1 } else { bad.push(5) }
    if catch_unwind(AssertUnwindSafe(|| sieve_count(98u64) == 25u64)).unwrap_or(false) { ok += 1 } else { bad.push(6) }
    if catch_unwind(AssertUnwindSafe(|| sieve_count(100u64) == 25u64)).unwrap_or(false) { ok += 1 } else { bad.push(7) }
    if catch_unwind(AssertUnwindSafe(|| sieve_count(1000000u64) == 78498u64)).unwrap_or(false) { ok += 1 } else { bad.push(8) }
    println!("sieve_count\t{}\t9\t{:?}", ok, bad); }
  { let mut ok = 0; let mut bad: Vec<usize> = vec![];
    if catch_unwind(AssertUnwindSafe(|| apply_swaps(&vec![(1i64), (2i64), (3i64)], &vec![(0usize, 2usize)]) == vec![(3i64), (2i64), (1i64)])).unwrap_or(false) { ok += 1 } else { bad.push(0) }
    if catch_unwind(AssertUnwindSafe(|| apply_swaps(&vec![(1i64), (2i64), (3i64)], &vec![(0usize, 3usize)]) == vec![(1i64), (2i64), (3i64)])).unwrap_or(false) { ok += 1 } else { bad.push(1) }
    if catch_unwind(AssertUnwindSafe(|| apply_swaps(&vec![(1i64), (2i64), (3i64)], &vec![(0usize, 1usize), (1usize, 2usize)]) == vec![(2i64), (3i64), (1i64)])).unwrap_or(false) { ok += 1 } else { bad.push(2) }
    if catch_unwind(AssertUnwindSafe(|| apply_swaps(&vec![], &vec![(0usize, 0usize)]) == vec![])).unwrap_or(false) { ok += 1 } else { bad.push(3) }
    if catch_unwind(AssertUnwindSafe(|| apply_swaps(&vec![(5i64), (6i64)], &vec![(1usize, 1usize), (0usize, 1usize), (0usize, 1usize), (1usize, 0usize)]) == vec![(6i64), (5i64)])).unwrap_or(false) { ok += 1 } else { bad.push(4) }
    if catch_unwind(AssertUnwindSafe(|| apply_swaps(&vec![(1i64), (2i64), (3i64), (4i64)], &vec![(3usize, 0usize), (9usize, 1usize), (2usize, 1usize)]) == vec![(4i64), (3i64), (2i64), (1i64)])).unwrap_or(false) { ok += 1 } else { bad.push(5) }
    println!("apply_swaps\t{}\t6\t{:?}", ok, bad); }
  { let mut ok = 0; let mut bad: Vec<usize> = vec![];
    if catch_unwind(AssertUnwindSafe(|| ledger(&vec![Account { name: "a".to_string(), cents: 100u64 }, Account { name: "b".to_string(), cents: 50u64 }], &vec![Transfer { from: "a".to_string(), to: "b".to_string(), cents: 30u64 }]) == vec![Account { name: "a".to_string(), cents: 70u64 }, Account { name: "b".to_string(), cents: 80u64 }])).unwrap_or(false) { ok += 1 } else { bad.push(0) }
    if catch_unwind(AssertUnwindSafe(|| ledger(&vec![Account { name: "a".to_string(), cents: 100u64 }, Account { name: "b".to_string(), cents: 50u64 }], &vec![Transfer { from: "a".to_string(), to: "b".to_string(), cents: 101u64 }]) == vec![Account { name: "a".to_string(), cents: 100u64 }, Account { name: "b".to_string(), cents: 50u64 }])).unwrap_or(false) { ok += 1 } else { bad.push(1) }
    if catch_unwind(AssertUnwindSafe(|| ledger(&vec![Account { name: "a".to_string(), cents: 100u64 }, Account { name: "b".to_string(), cents: 50u64 }], &vec![Transfer { from: "a".to_string(), to: "c".to_string(), cents: 10u64 }]) == vec![Account { name: "a".to_string(), cents: 100u64 }, Account { name: "b".to_string(), cents: 50u64 }])).unwrap_or(false) { ok += 1 } else { bad.push(2) }
    if catch_unwind(AssertUnwindSafe(|| ledger(&vec![Account { name: "a".to_string(), cents: 100u64 }, Account { name: "b".to_string(), cents: 50u64 }], &vec![Transfer { from: "a".to_string(), to: "a".to_string(), cents: 10u64 }]) == vec![Account { name: "a".to_string(), cents: 100u64 }, Account { name: "b".to_string(), cents: 50u64 }])).unwrap_or(false) { ok += 1 } else { bad.push(3) }
    if catch_unwind(AssertUnwindSafe(|| ledger(&vec![Account { name: "a".to_string(), cents: 100u64 }, Account { name: "b".to_string(), cents: 50u64 }], &vec![Transfer { from: "a".to_string(), to: "b".to_string(), cents: 100u64 }, Transfer { from: "a".to_string(), to: "b".to_string(), cents: 1u64 }, Transfer { from: "b".to_string(), to: "a".to_string(), cents: 150u64 }]) == vec![Account { name: "a".to_string(), cents: 150u64 }, Account { name: "b".to_string(), cents: 0u64 }])).unwrap_or(false) { ok += 1 } else { bad.push(4) }
    if catch_unwind(AssertUnwindSafe(|| ledger(&vec![Account { name: "a".to_string(), cents: 100u64 }, Account { name: "b".to_string(), cents: 50u64 }], &vec![Transfer { from: "a".to_string(), to: "b".to_string(), cents: 0u64 }]) == vec![Account { name: "a".to_string(), cents: 100u64 }, Account { name: "b".to_string(), cents: 50u64 }])).unwrap_or(false) { ok += 1 } else { bad.push(5) }
    if catch_unwind(AssertUnwindSafe(|| ledger(&vec![], &vec![Transfer { from: "a".to_string(), to: "b".to_string(), cents: 1u64 }]) == vec![])).unwrap_or(false) { ok += 1 } else { bad.push(6) }
    println!("ledger\t{}\t7\t{:?}", ok, bad); }
  { let mut ok = 0; let mut bad: Vec<usize> = vec![];
    if catch_unwind(AssertUnwindSafe(|| rpn(&vec!["3", "4", "+"]).ok() == Some((7i64)))).unwrap_or(false) { ok += 1 } else { bad.push(0) }
    if catch_unwind(AssertUnwindSafe(|| rpn(&vec!["2", "3", "4", "*", "-"]).ok() == Some((-10i64)))).unwrap_or(false) { ok += 1 } else { bad.push(1) }
    if catch_unwind(AssertUnwindSafe(|| rpn(&vec![]).ok() == None)).unwrap_or(false) { ok += 1 } else { bad.push(2) }
    if catch_unwind(AssertUnwindSafe(|| rpn(&vec!["1", "2"]).ok() == None)).unwrap_or(false) { ok += 1 } else { bad.push(3) }
    if catch_unwind(AssertUnwindSafe(|| rpn(&vec!["+"]).ok() == None)).unwrap_or(false) { ok += 1 } else { bad.push(4) }
    if catch_unwind(AssertUnwindSafe(|| rpn(&vec!["1", "x", "+"]).ok() == None)).unwrap_or(false) { ok += 1 } else { bad.push(5) }
    if catch_unwind(AssertUnwindSafe(|| rpn(&vec!["-5", "3", "*"]).ok() == Some((-15i64)))).unwrap_or(false) { ok += 1 } else { bad.push(6) }
    if catch_unwind(AssertUnwindSafe(|| rpn(&vec!["7"]).ok() == Some((7i64)))).unwrap_or(false) { ok += 1 } else { bad.push(7) }
    if catch_unwind(AssertUnwindSafe(|| rpn(&vec!["5", "1", "2", "+", "4", "*", "+", "3", "-"]).ok() == Some((14i64)))).unwrap_or(false) { ok += 1 } else { bad.push(8) }
    println!("rpn\t{}\t9\t{:?}", ok, bad); }
  { let mut ok = 0; let mut bad: Vec<usize> = vec![];
    if catch_unwind(AssertUnwindSafe(|| caesar("abc", (1i64)) == "bcd")).unwrap_or(false) { ok += 1 } else { bad.push(0) }
    if catch_unwind(AssertUnwindSafe(|| caesar("xyz", (3i64)) == "abc")).unwrap_or(false) { ok += 1 } else { bad.push(1) }
    if catch_unwind(AssertUnwindSafe(|| caesar("Hello, World!", (13i64)) == "Uryyb, Jbeyq!")).unwrap_or(false) { ok += 1 } else { bad.push(2) }
    if catch_unwind(AssertUnwindSafe(|| caesar("abc", (-1i64)) == "zab")).unwrap_or(false) { ok += 1 } else { bad.push(3) }
    if catch_unwind(AssertUnwindSafe(|| caesar("abc", (26i64)) == "abc")).unwrap_or(false) { ok += 1 } else { bad.push(4) }
    if catch_unwind(AssertUnwindSafe(|| caesar("Az", (-27i64)) == "Zy")).unwrap_or(false) { ok += 1 } else { bad.push(5) }
    if catch_unwind(AssertUnwindSafe(|| caesar("abc", (1000000000i64)) == "mno")).unwrap_or(false) { ok += 1 } else { bad.push(6) }
    if catch_unwind(AssertUnwindSafe(|| caesar("abc", (-1000000000i64)) == "opq")).unwrap_or(false) { ok += 1 } else { bad.push(7) }
    if catch_unwind(AssertUnwindSafe(|| caesar("", (5i64)) == "")).unwrap_or(false) { ok += 1 } else { bad.push(8) }
    println!("caesar\t{}\t9\t{:?}", ok, bad); }
  { let mut ok = 0; let mut bad: Vec<usize> = vec![];
    if catch_unwind(AssertUnwindSafe(|| rle("") == "")).unwrap_or(false) { ok += 1 } else { bad.push(0) }
    if catch_unwind(AssertUnwindSafe(|| rle("a") == "a1")).unwrap_or(false) { ok += 1 } else { bad.push(1) }
    if catch_unwind(AssertUnwindSafe(|| rle("aaabcc") == "a3b1c2")).unwrap_or(false) { ok += 1 } else { bad.push(2) }
    if catch_unwind(AssertUnwindSafe(|| rle("aaaaaaaaaaaa") == "a12")).unwrap_or(false) { ok += 1 } else { bad.push(3) }
    if catch_unwind(AssertUnwindSafe(|| rle("abA") == "a1b1A1")).unwrap_or(false) { ok += 1 } else { bad.push(4) }
    if catch_unwind(AssertUnwindSafe(|| rle("aAa") == "a1A1a1")).unwrap_or(false) { ok += 1 } else { bad.push(5) }
    println!("rle\t{}\t6\t{:?}", ok, bad); }
  { let mut ok = 0; let mut bad: Vec<usize> = vec![];
    if catch_unwind(AssertUnwindSafe(|| parse_pairs("a=1;b=2") == vec![("a".to_string(), "1".to_string()), ("b".to_string(), "2".to_string())])).unwrap_or(false) { ok += 1 } else { bad.push(0) }
    if catch_unwind(AssertUnwindSafe(|| parse_pairs("") == vec![])).unwrap_or(false) { ok += 1 } else { bad.push(1) }
    if catch_unwind(AssertUnwindSafe(|| parse_pairs("a=1;;b") == vec![("a".to_string(), "1".to_string())])).unwrap_or(false) { ok += 1 } else { bad.push(2) }
    if catch_unwind(AssertUnwindSafe(|| parse_pairs(" a = 1 ; b=x=y ") == vec![("a".to_string(), "1".to_string()), ("b".to_string(), "x=y".to_string())])).unwrap_or(false) { ok += 1 } else { bad.push(3) }
    if catch_unwind(AssertUnwindSafe(|| parse_pairs("a=1;b=2;a=3") == vec![("a".to_string(), "3".to_string()), ("b".to_string(), "2".to_string())])).unwrap_or(false) { ok += 1 } else { bad.push(4) }
    if catch_unwind(AssertUnwindSafe(|| parse_pairs("=v;k=") == vec![("".to_string(), "v".to_string()), ("k".to_string(), "".to_string())])).unwrap_or(false) { ok += 1 } else { bad.push(5) }
    if catch_unwind(AssertUnwindSafe(|| parse_pairs(";;;") == vec![])).unwrap_or(false) { ok += 1 } else { bad.push(6) }
    println!("parse_pairs\t{}\t7\t{:?}", ok, bad); }
  { let mut ok = 0; let mut bad: Vec<usize> = vec![];
    if catch_unwind(AssertUnwindSafe(|| truncate("hello", 10usize) == "hello")).unwrap_or(false) { ok += 1 } else { bad.push(0) }
    if catch_unwind(AssertUnwindSafe(|| truncate("hello", 5usize) == "hello")).unwrap_or(false) { ok += 1 } else { bad.push(1) }
    if catch_unwind(AssertUnwindSafe(|| truncate("hello", 2usize) == "he...")).unwrap_or(false) { ok += 1 } else { bad.push(2) }
    if catch_unwind(AssertUnwindSafe(|| truncate("ñandú", 3usize) == "ñan...")).unwrap_or(false) { ok += 1 } else { bad.push(3) }
    if catch_unwind(AssertUnwindSafe(|| truncate("日本語", 2usize) == "日本...")).unwrap_or(false) { ok += 1 } else { bad.push(4) }
    if catch_unwind(AssertUnwindSafe(|| truncate("", 0usize) == "")).unwrap_or(false) { ok += 1 } else { bad.push(5) }
    if catch_unwind(AssertUnwindSafe(|| truncate("a", 0usize) == "...")).unwrap_or(false) { ok += 1 } else { bad.push(6) }
    if catch_unwind(AssertUnwindSafe(|| truncate("ñandú", 5usize) == "ñandú")).unwrap_or(false) { ok += 1 } else { bad.push(7) }
    println!("truncate\t{}\t8\t{:?}", ok, bad); }
  { let mut ok = 0; let mut bad: Vec<usize> = vec![];
    if catch_unwind(AssertUnwindSafe(|| midpoint((1i64), (2i64)) == (1i64))).unwrap_or(false) { ok += 1 } else { bad.push(0) }
    if catch_unwind(AssertUnwindSafe(|| midpoint((-1i64), (-2i64)) == (-2i64))).unwrap_or(false) { ok += 1 } else { bad.push(1) }
    if catch_unwind(AssertUnwindSafe(|| midpoint((9223372036854775807i64), (9223372036854775807i64)) == (9223372036854775807i64))).unwrap_or(false) { ok += 1 } else { bad.push(2) }
    if catch_unwind(AssertUnwindSafe(|| midpoint(i64::MIN, i64::MIN) == i64::MIN)).unwrap_or(false) { ok += 1 } else { bad.push(3) }
    if catch_unwind(AssertUnwindSafe(|| midpoint(i64::MIN, (9223372036854775807i64)) == (-1i64))).unwrap_or(false) { ok += 1 } else { bad.push(4) }
    if catch_unwind(AssertUnwindSafe(|| midpoint((9223372036854775807i64), (9223372036854775805i64)) == (9223372036854775806i64))).unwrap_or(false) { ok += 1 } else { bad.push(5) }
    if catch_unwind(AssertUnwindSafe(|| midpoint((-3i64), (0i64)) == (-2i64))).unwrap_or(false) { ok += 1 } else { bad.push(6) }
    if catch_unwind(AssertUnwindSafe(|| midpoint((0i64), (0i64)) == (0i64))).unwrap_or(false) { ok += 1 } else { bad.push(7) }
    if catch_unwind(AssertUnwindSafe(|| midpoint((9223372036854775807i64), (1i64)) == (4611686018427387904i64))).unwrap_or(false) { ok += 1 } else { bad.push(8) }
    if catch_unwind(AssertUnwindSafe(|| midpoint(i64::MIN, (-1i64)) == (-4611686018427387905i64))).unwrap_or(false) { ok += 1 } else { bad.push(9) }
    println!("midpoint\t{}\t10\t{:?}", ok, bad); }
  { let mut ok = 0; let mut bad: Vec<usize> = vec![];
    if catch_unwind(AssertUnwindSafe(|| checked_sum(&vec![]) == Some((0i64)))).unwrap_or(false) { ok += 1 } else { bad.push(0) }
    if catch_unwind(AssertUnwindSafe(|| checked_sum(&vec![(1i64), (2i64), (3i64)]) == Some((6i64)))).unwrap_or(false) { ok += 1 } else { bad.push(1) }
    if catch_unwind(AssertUnwindSafe(|| checked_sum(&vec![(9223372036854775807i64), (1i64)]) == None)).unwrap_or(false) { ok += 1 } else { bad.push(2) }
    if catch_unwind(AssertUnwindSafe(|| checked_sum(&vec![(9223372036854775807i64), (1i64), (-1i64)]) == Some((9223372036854775807i64)))).unwrap_or(false) { ok += 1 } else { bad.push(3) }
    if catch_unwind(AssertUnwindSafe(|| checked_sum(&vec![i64::MIN, (-1i64)]) == None)).unwrap_or(false) { ok += 1 } else { bad.push(4) }
    if catch_unwind(AssertUnwindSafe(|| checked_sum(&vec![(9223372036854775807i64), (9223372036854775807i64), i64::MIN, i64::MIN]) == Some((-2i64)))).unwrap_or(false) { ok += 1 } else { bad.push(5) }
    if catch_unwind(AssertUnwindSafe(|| checked_sum(&vec![i64::MIN]) == Some(i64::MIN))).unwrap_or(false) { ok += 1 } else { bad.push(6) }
    println!("checked_sum\t{}\t7\t{:?}", ok, bad); }
  { let mut ok = 0; let mut bad: Vec<usize> = vec![];
    if catch_unwind(AssertUnwindSafe(|| isqrt(0u64) == 0u64)).unwrap_or(false) { ok += 1 } else { bad.push(0) }
    if catch_unwind(AssertUnwindSafe(|| isqrt(1u64) == 1u64)).unwrap_or(false) { ok += 1 } else { bad.push(1) }
    if catch_unwind(AssertUnwindSafe(|| isqrt(3u64) == 1u64)).unwrap_or(false) { ok += 1 } else { bad.push(2) }
    if catch_unwind(AssertUnwindSafe(|| isqrt(4u64) == 2u64)).unwrap_or(false) { ok += 1 } else { bad.push(3) }
    if catch_unwind(AssertUnwindSafe(|| isqrt(15u64) == 3u64)).unwrap_or(false) { ok += 1 } else { bad.push(4) }
    if catch_unwind(AssertUnwindSafe(|| isqrt(16u64) == 4u64)).unwrap_or(false) { ok += 1 } else { bad.push(5) }
    if catch_unwind(AssertUnwindSafe(|| isqrt(9223372036854775807u64) == 3037000499u64)).unwrap_or(false) { ok += 1 } else { bad.push(6) }
    if catch_unwind(AssertUnwindSafe(|| isqrt(4611686018427387903u64) == 2147483647u64)).unwrap_or(false) { ok += 1 } else { bad.push(7) }
    if catch_unwind(AssertUnwindSafe(|| isqrt(9223372030926249000u64) == 3037000498u64)).unwrap_or(false) { ok += 1 } else { bad.push(8) }
    if catch_unwind(AssertUnwindSafe(|| isqrt(9223372030926249001u64) == 3037000499u64)).unwrap_or(false) { ok += 1 } else { bad.push(9) }
    println!("isqrt\t{}\t10\t{:?}", ok, bad); }
  { let mut ok = 0; let mut bad: Vec<usize> = vec![];
    if catch_unwind(AssertUnwindSafe(|| format_cents((0i64)) == "0.00")).unwrap_or(false) { ok += 1 } else { bad.push(0) }
    if catch_unwind(AssertUnwindSafe(|| format_cents((5i64)) == "0.05")).unwrap_or(false) { ok += 1 } else { bad.push(1) }
    if catch_unwind(AssertUnwindSafe(|| format_cents((-5i64)) == "-0.05")).unwrap_or(false) { ok += 1 } else { bad.push(2) }
    if catch_unwind(AssertUnwindSafe(|| format_cents((1205i64)) == "12.05")).unwrap_or(false) { ok += 1 } else { bad.push(3) }
    if catch_unwind(AssertUnwindSafe(|| format_cents((-1205i64)) == "-12.05")).unwrap_or(false) { ok += 1 } else { bad.push(4) }
    if catch_unwind(AssertUnwindSafe(|| format_cents((123456789i64)) == "1234567.89")).unwrap_or(false) { ok += 1 } else { bad.push(5) }
    if catch_unwind(AssertUnwindSafe(|| format_cents((-100i64)) == "-1.00")).unwrap_or(false) { ok += 1 } else { bad.push(6) }
    if catch_unwind(AssertUnwindSafe(|| format_cents(i64::MIN) == "-92233720368547758.08")).unwrap_or(false) { ok += 1 } else { bad.push(7) }
    if catch_unwind(AssertUnwindSafe(|| format_cents((9223372036854775807i64)) == "92233720368547758.07")).unwrap_or(false) { ok += 1 } else { bad.push(8) }
    if catch_unwind(AssertUnwindSafe(|| format_cents((-99i64)) == "-0.99")).unwrap_or(false) { ok += 1 } else { bad.push(9) }
    println!("format_cents\t{}\t10\t{:?}", ok, bad); }
}
