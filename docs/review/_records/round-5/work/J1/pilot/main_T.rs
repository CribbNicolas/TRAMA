#![allow(unused)]
use std::panic::{catch_unwind, AssertUnwindSafe};
#[allow(dead_code)]
pub mod p {
    pub fn len<T>(xs: &[T]) -> u64 { xs.len() as u64 }
    pub fn repeat<T: Clone>(x: T, n: u64) -> Vec<T> { vec![x; n as usize] }
    pub fn range(from: u64, to: u64) -> Vec<u64> { (from..to).collect() } // C2 half-open (not stated in reference)
    pub fn enumerate<T: Clone>(xs: &[T]) -> Vec<(u64, T)> { xs.iter().cloned().enumerate().map(|(i, x)| (i as u64, x)).collect() }
    pub fn push<T>(mut xs: Vec<T>, x: T) -> Vec<T> { xs.push(x); xs }
    pub fn drop_last<T: Clone>(xs: &[T], n: u64) -> Vec<T> { xs[..xs.len().saturating_sub(n as usize)].to_vec() } // C10 saturates
    pub fn take<T: Clone>(xs: &[T], n: u64) -> Vec<T> { xs.iter().take(n as usize).cloned().collect() } // C10
    pub fn filter<T: Clone>(xs: &[T], f: impl Fn(T) -> bool) -> Vec<T> { xs.iter().cloned().filter(|x| f(x.clone())).collect() }
    pub fn map<T, U>(xs: Vec<T>, f: impl Fn(T) -> U) -> Vec<U> { xs.into_iter().map(f).collect() }
    pub fn min<T: Ord>(a: T, b: T) -> T { std::cmp::min(a, b) }
    pub fn to_nat(n: i64) -> u64 { u64::try_from(n).expect("to_nat of a negative") } // C6 open: conversions
    pub fn to_str(n: i64) -> String { n.to_string() } // C7
    pub fn chars(s: &str) -> Vec<String> { s.chars().map(|c| c.to_string()).collect() } // C5 code points, as Str (no Char type)
    pub fn join(xs: &[String], sep: &str) -> String { xs.join(sep) }
    pub fn split(s: &str, sep: &str) -> Vec<String> { s.split(sep).map(|x| x.to_string()).collect() } // C9 keeps empty pieces
    pub fn trim(s: &str) -> String { s.trim_matches(|c| c == ' ' || c == '\t' || c == '\n' || c == '\r').to_string() } // C4 open
    pub fn starts_with(s: &str, p: &str) -> bool { s.starts_with(p) }
    pub fn find(s: &str, sub: &str) -> Option<u64> { s.find(sub).map(|b| s[..b].chars().count() as u64) } // C1 open: code points
    pub fn slice(s: &str, from: u64, to: u64) -> String { s.chars().skip(from as usize).take((to - from) as usize).collect() } // C1, C3 half-open
    pub fn pad_left(s: &str, width: u64, fill: &str) -> String { // C8
        let n = s.chars().count() as u64; let mut out = String::new();
        let mut i = n; while i < width { out.push_str(fill); i += 1; } out.push_str(s); out }
    pub fn parse_int(s: &str) -> Result<i64, ()> { // C3 open: optional '-', ASCII digits only
        let d = s.strip_prefix('-').unwrap_or(s);
        if d.is_empty() || !d.bytes().all(|b| b.is_ascii_digit()) { return Err(()); }
        s.parse::<i64>().map_err(|_| ())
    }
}

mod sol {
use super::p::*;
pub fn sieve_count(n: u64) -> i64 {
    if n < 3 { return 0; }
    let mut composite = repeat(false, n);
    let mut count = 0i64;
    for i in range(2, n) {
        if !composite[i as usize] {
            count += 1;
            let mut j = i * i;
            while j < n {
                composite[j as usize] = true;
                j += i;
            }
        }
    }
    count
}
pub fn apply_swaps(xs: Vec<i64>, swaps: Vec<(u64, u64)>) -> Vec<i64> {
    let mut out = xs;
    for (a, b) in swaps {
        if a < len(&out) && b < len(&out) {
            let tmp = out[a as usize];
            out[a as usize] = out[b as usize];
            out[b as usize] = tmp;
        }
    }
    out
}
#[derive(Clone, PartialEq, Debug)] pub struct Account { pub name: String, pub cents: u64 }
#[derive(Clone, PartialEq, Debug)] pub struct Transfer { pub from: String, pub to: String, pub cents: u64 }
pub fn ledger(accounts: Vec<Account>, transfers: Vec<Transfer>) -> Vec<Account> {
    let mut out = accounts;
    for t in transfers {
        if t.from != t.to {
            match (position(out.clone(), t.from.clone()), position(out.clone(), t.to.clone())) {
                (Some(i), Some(j)) => {
                    if out[i as usize].cents >= t.cents {
                        out[i as usize].cents -= t.cents;
                        out[j as usize].cents += t.cents;
                    }
                }
                _ => (),
            }
        }
    }
    out
}
pub fn position(accounts: Vec<Account>, name: String) -> Option<u64> {
    for (i, a) in enumerate(&accounts) {
        if a.name == name { return Some(i); }
    }
    None
}
#[derive(Clone, PartialEq, Debug)] pub enum RpnError { BadExpression }
pub fn rpn(tokens: Vec<String>) -> Result<i64, RpnError> {
    let mut stack: Vec<i64> = vec![];
    for t in tokens {
        if t == "+" || t == "-" || t == "*" {
            if len(&stack) < 2 { return Err(RpnError::BadExpression); }
            let b = stack[(len(&stack) - 1) as usize];
            let a = stack[(len(&stack) - 2) as usize];
            stack = drop_last(&stack, 2);
            let r = match t.as_str() {
                "+" => a + b,
                "-" => a - b,
                _ => a * b,
            };
            stack = push(stack, r);
        } else {
            let n = match parse_int(&t) { Ok(v) => v, Err(_) => return Err(RpnError::BadExpression) };
            stack = push(stack, n);
        }
    }
    if len(&stack) != 1 { return Err(RpnError::BadExpression); }
    Ok(stack[0])
}
pub fn caesar(s: String, k: i64) -> String {
    let shift = to_nat(((k % 26) + 26) % 26);
    join(&map(chars(&s), |c| shift_letter(c, shift)), "")
}
pub fn shift_letter(c: String, shift: u64) -> String {
    let lower_letters = "abcdefghijklmnopqrstuvwxyz".to_string();
    let upper_letters = "ABCDEFGHIJKLMNOPQRSTUVWXYZ".to_string();
    match find(&lower_letters, &c) {
        Some(i) => slice(&lower_letters, (i + shift) % 26, (i + shift) % 26 + 1),
        None => match find(&upper_letters, &c) {
            Some(i) => slice(&upper_letters, (i + shift) % 26, (i + shift) % 26 + 1),
            None => c,
        },
    }
}
pub fn rle(s: String) -> String {
    let mut out = "".to_string();
    let mut current = "".to_string();
    let mut count = 0i64;
    for c in chars(&s) {
        if c == current {
            count += 1;
        } else {
            if count > 0 { out = format!("{}{}{}", out, current, count); }
            current = c;
            count = 1;
        }
    }
    if count > 0 { out = format!("{}{}{}", out, current, count); }
    out
}
pub fn parse_pairs(s: String) -> Vec<(String, String)> {
    let mut out: Vec<(String, String)> = vec![];
    for entry in split(&s, ";") {
        match find(&entry, "=") {
            Some(i) => {
                let key = trim(&slice(&entry, 0, i));
                let value = trim(&slice(&entry, i + 1, len(&chars(&entry))));
                let mut replaced = false;
                for (j, (k, _)) in enumerate(&out.clone()) {
                    if k == key {
                        out[j as usize] = (key.clone(), value.clone());
                        replaced = true;
                    }
                }
                if !replaced { out = push(out, (key, value)); }
            }
            None => (),
        }
    }
    out
}
pub fn truncate(s: String, n: u64) -> String {
    let cs = chars(&s);
    if len(&cs) <= n { return s; }
    let head = join(&take(&cs, n), "");
    format!("{}...", head)
}
pub fn midpoint(a: i64, b: i64) -> i64 {
    let ha = floor_half(a);
    let hb = floor_half(b);
    ha + hb + ((a - 2 * ha) + (b - 2 * hb)) / 2
}
pub fn floor_half(x: i64) -> i64 {
    let q = x / 2;
    if q * 2 > x { q - 1 } else { q }
}
#[derive(Clone, PartialEq, Debug)] pub enum SumError { Overflow }
pub fn checked_sum(xs: Vec<i64>) -> Result<i64, SumError> {
    let hi = 9223372036854775807i64;
    let lo = -hi - 1;
    let pos = filter(&xs, |x| x >= 0);
    let neg = filter(&xs, |x| x < 0);
    let mut acc = 0i64;
    let mut i = 0u64;
    let mut j = 0u64;
    while i < len(&pos) || j < len(&neg) {
        let take_neg = j < len(&neg) && (acc >= 0 || i >= len(&pos));
        if take_neg {
            if acc < lo - neg[j as usize] { return Err(SumError::Overflow); }
            acc += neg[j as usize];
            j += 1;
        } else {
            if acc > hi - pos[i as usize] { return Err(SumError::Overflow); }
            acc += pos[i as usize];
            i += 1;
        }
    }
    Ok(acc)
}
pub fn isqrt(n: u64) -> u64 {
    if n < 2 { return n; }
    let mut lo = 1u64;
    let mut hi = min(n, 3037000499);
    while lo < hi {
        let mid = lo + (hi - lo + 1) / 2;
        if mid <= n / mid { lo = mid; } else { hi = mid - 1; }
    }
    lo
}
pub fn format_cents(c: i64) -> String {
    let text = to_str(c);
    let negative = starts_with(&text, "-");
    let digits = if negative { slice(&text, 1, len(&chars(&text))) } else { text.clone() };
    let padded = pad_left(&digits, 3, "0");
    let n = len(&chars(&padded));
    let sign = if negative { "-".to_string() } else { "".to_string() };
    format!("{}{}.{}", sign, slice(&padded, 0, n - 2), slice(&padded, n - 2, n))
}

}
use sol::*;
fn main() {
  std::panic::set_hook(Box::new(|_| {}));
  { let mut ok = 0; let mut bad: Vec<usize> = vec![];
    if catch_unwind(AssertUnwindSafe(|| sieve_count(0u64) == 0i64)).unwrap_or(false) { ok += 1 } else { bad.push(0) }
    if catch_unwind(AssertUnwindSafe(|| sieve_count(1u64) == 0i64)).unwrap_or(false) { ok += 1 } else { bad.push(1) }
    if catch_unwind(AssertUnwindSafe(|| sieve_count(2u64) == 0i64)).unwrap_or(false) { ok += 1 } else { bad.push(2) }
    if catch_unwind(AssertUnwindSafe(|| sieve_count(3u64) == 1i64)).unwrap_or(false) { ok += 1 } else { bad.push(3) }
    if catch_unwind(AssertUnwindSafe(|| sieve_count(10u64) == 4i64)).unwrap_or(false) { ok += 1 } else { bad.push(4) }
    if catch_unwind(AssertUnwindSafe(|| sieve_count(97u64) == 24i64)).unwrap_or(false) { ok += 1 } else { bad.push(5) }
    if catch_unwind(AssertUnwindSafe(|| sieve_count(98u64) == 25i64)).unwrap_or(false) { ok += 1 } else { bad.push(6) }
    if catch_unwind(AssertUnwindSafe(|| sieve_count(100u64) == 25i64)).unwrap_or(false) { ok += 1 } else { bad.push(7) }
    if catch_unwind(AssertUnwindSafe(|| sieve_count(1000000u64) == 78498i64)).unwrap_or(false) { ok += 1 } else { bad.push(8) }
    println!("sieve_count\t{}\t9\t{:?}", ok, bad); }
  { let mut ok = 0; let mut bad: Vec<usize> = vec![];
    if catch_unwind(AssertUnwindSafe(|| apply_swaps(vec![(1i64), (2i64), (3i64)], vec![(0u64, 2u64)]) == vec![(3i64), (2i64), (1i64)])).unwrap_or(false) { ok += 1 } else { bad.push(0) }
    if catch_unwind(AssertUnwindSafe(|| apply_swaps(vec![(1i64), (2i64), (3i64)], vec![(0u64, 3u64)]) == vec![(1i64), (2i64), (3i64)])).unwrap_or(false) { ok += 1 } else { bad.push(1) }
    if catch_unwind(AssertUnwindSafe(|| apply_swaps(vec![(1i64), (2i64), (3i64)], vec![(0u64, 1u64), (1u64, 2u64)]) == vec![(2i64), (3i64), (1i64)])).unwrap_or(false) { ok += 1 } else { bad.push(2) }
    if catch_unwind(AssertUnwindSafe(|| apply_swaps(vec![], vec![(0u64, 0u64)]) == vec![])).unwrap_or(false) { ok += 1 } else { bad.push(3) }
    if catch_unwind(AssertUnwindSafe(|| apply_swaps(vec![(5i64), (6i64)], vec![(1u64, 1u64), (0u64, 1u64), (0u64, 1u64), (1u64, 0u64)]) == vec![(6i64), (5i64)])).unwrap_or(false) { ok += 1 } else { bad.push(4) }
    if catch_unwind(AssertUnwindSafe(|| apply_swaps(vec![(1i64), (2i64), (3i64), (4i64)], vec![(3u64, 0u64), (9u64, 1u64), (2u64, 1u64)]) == vec![(4i64), (3i64), (2i64), (1i64)])).unwrap_or(false) { ok += 1 } else { bad.push(5) }
    println!("apply_swaps\t{}\t6\t{:?}", ok, bad); }
  { let mut ok = 0; let mut bad: Vec<usize> = vec![];
    if catch_unwind(AssertUnwindSafe(|| ledger(vec![Account { name: "a".to_string(), cents: 100u64 }, Account { name: "b".to_string(), cents: 50u64 }], vec![Transfer { from: "a".to_string(), to: "b".to_string(), cents: 30u64 }]) == vec![Account { name: "a".to_string(), cents: 70u64 }, Account { name: "b".to_string(), cents: 80u64 }])).unwrap_or(false) { ok += 1 } else { bad.push(0) }
    if catch_unwind(AssertUnwindSafe(|| ledger(vec![Account { name: "a".to_string(), cents: 100u64 }, Account { name: "b".to_string(), cents: 50u64 }], vec![Transfer { from: "a".to_string(), to: "b".to_string(), cents: 101u64 }]) == vec![Account { name: "a".to_string(), cents: 100u64 }, Account { name: "b".to_string(), cents: 50u64 }])).unwrap_or(false) { ok += 1 } else { bad.push(1) }
    if catch_unwind(AssertUnwindSafe(|| ledger(vec![Account { name: "a".to_string(), cents: 100u64 }, Account { name: "b".to_string(), cents: 50u64 }], vec![Transfer { from: "a".to_string(), to: "c".to_string(), cents: 10u64 }]) == vec![Account { name: "a".to_string(), cents: 100u64 }, Account { name: "b".to_string(), cents: 50u64 }])).unwrap_or(false) { ok += 1 } else { bad.push(2) }
    if catch_unwind(AssertUnwindSafe(|| ledger(vec![Account { name: "a".to_string(), cents: 100u64 }, Account { name: "b".to_string(), cents: 50u64 }], vec![Transfer { from: "a".to_string(), to: "a".to_string(), cents: 10u64 }]) == vec![Account { name: "a".to_string(), cents: 100u64 }, Account { name: "b".to_string(), cents: 50u64 }])).unwrap_or(false) { ok += 1 } else { bad.push(3) }
    if catch_unwind(AssertUnwindSafe(|| ledger(vec![Account { name: "a".to_string(), cents: 100u64 }, Account { name: "b".to_string(), cents: 50u64 }], vec![Transfer { from: "a".to_string(), to: "b".to_string(), cents: 100u64 }, Transfer { from: "a".to_string(), to: "b".to_string(), cents: 1u64 }, Transfer { from: "b".to_string(), to: "a".to_string(), cents: 150u64 }]) == vec![Account { name: "a".to_string(), cents: 150u64 }, Account { name: "b".to_string(), cents: 0u64 }])).unwrap_or(false) { ok += 1 } else { bad.push(4) }
    if catch_unwind(AssertUnwindSafe(|| ledger(vec![Account { name: "a".to_string(), cents: 100u64 }, Account { name: "b".to_string(), cents: 50u64 }], vec![Transfer { from: "a".to_string(), to: "b".to_string(), cents: 0u64 }]) == vec![Account { name: "a".to_string(), cents: 100u64 }, Account { name: "b".to_string(), cents: 50u64 }])).unwrap_or(false) { ok += 1 } else { bad.push(5) }
    if catch_unwind(AssertUnwindSafe(|| ledger(vec![], vec![Transfer { from: "a".to_string(), to: "b".to_string(), cents: 1u64 }]) == vec![])).unwrap_or(false) { ok += 1 } else { bad.push(6) }
    println!("ledger\t{}\t7\t{:?}", ok, bad); }
  { let mut ok = 0; let mut bad: Vec<usize> = vec![];
    if catch_unwind(AssertUnwindSafe(|| rpn(vec!["3".to_string(), "4".to_string(), "+".to_string()]).ok() == Some((7i64)))).unwrap_or(false) { ok += 1 } else { bad.push(0) }
    if catch_unwind(AssertUnwindSafe(|| rpn(vec!["2".to_string(), "3".to_string(), "4".to_string(), "*".to_string(), "-".to_string()]).ok() == Some((-10i64)))).unwrap_or(false) { ok += 1 } else { bad.push(1) }
    if catch_unwind(AssertUnwindSafe(|| rpn(vec![]).ok() == None)).unwrap_or(false) { ok += 1 } else { bad.push(2) }
    if catch_unwind(AssertUnwindSafe(|| rpn(vec!["1".to_string(), "2".to_string()]).ok() == None)).unwrap_or(false) { ok += 1 } else { bad.push(3) }
    if catch_unwind(AssertUnwindSafe(|| rpn(vec!["+".to_string()]).ok() == None)).unwrap_or(false) { ok += 1 } else { bad.push(4) }
    if catch_unwind(AssertUnwindSafe(|| rpn(vec!["1".to_string(), "x".to_string(), "+".to_string()]).ok() == None)).unwrap_or(false) { ok += 1 } else { bad.push(5) }
    if catch_unwind(AssertUnwindSafe(|| rpn(vec!["-5".to_string(), "3".to_string(), "*".to_string()]).ok() == Some((-15i64)))).unwrap_or(false) { ok += 1 } else { bad.push(6) }
    if catch_unwind(AssertUnwindSafe(|| rpn(vec!["7".to_string()]).ok() == Some((7i64)))).unwrap_or(false) { ok += 1 } else { bad.push(7) }
    if catch_unwind(AssertUnwindSafe(|| rpn(vec!["5".to_string(), "1".to_string(), "2".to_string(), "+".to_string(), "4".to_string(), "*".to_string(), "+".to_string(), "3".to_string(), "-".to_string()]).ok() == Some((14i64)))).unwrap_or(false) { ok += 1 } else { bad.push(8) }
    println!("rpn\t{}\t9\t{:?}", ok, bad); }
  { let mut ok = 0; let mut bad: Vec<usize> = vec![];
    if catch_unwind(AssertUnwindSafe(|| caesar("abc".to_string(), (1i64)) == "bcd")).unwrap_or(false) { ok += 1 } else { bad.push(0) }
    if catch_unwind(AssertUnwindSafe(|| caesar("xyz".to_string(), (3i64)) == "abc")).unwrap_or(false) { ok += 1 } else { bad.push(1) }
    if catch_unwind(AssertUnwindSafe(|| caesar("Hello, World!".to_string(), (13i64)) == "Uryyb, Jbeyq!")).unwrap_or(false) { ok += 1 } else { bad.push(2) }
    if catch_unwind(AssertUnwindSafe(|| caesar("abc".to_string(), (-1i64)) == "zab")).unwrap_or(false) { ok += 1 } else { bad.push(3) }
    if catch_unwind(AssertUnwindSafe(|| caesar("abc".to_string(), (26i64)) == "abc")).unwrap_or(false) { ok += 1 } else { bad.push(4) }
    if catch_unwind(AssertUnwindSafe(|| caesar("Az".to_string(), (-27i64)) == "Zy")).unwrap_or(false) { ok += 1 } else { bad.push(5) }
    if catch_unwind(AssertUnwindSafe(|| caesar("abc".to_string(), (1000000000i64)) == "mno")).unwrap_or(false) { ok += 1 } else { bad.push(6) }
    if catch_unwind(AssertUnwindSafe(|| caesar("abc".to_string(), (-1000000000i64)) == "opq")).unwrap_or(false) { ok += 1 } else { bad.push(7) }
    if catch_unwind(AssertUnwindSafe(|| caesar("".to_string(), (5i64)) == "")).unwrap_or(false) { ok += 1 } else { bad.push(8) }
    println!("caesar\t{}\t9\t{:?}", ok, bad); }
  { let mut ok = 0; let mut bad: Vec<usize> = vec![];
    if catch_unwind(AssertUnwindSafe(|| rle("".to_string()) == "")).unwrap_or(false) { ok += 1 } else { bad.push(0) }
    if catch_unwind(AssertUnwindSafe(|| rle("a".to_string()) == "a1")).unwrap_or(false) { ok += 1 } else { bad.push(1) }
    if catch_unwind(AssertUnwindSafe(|| rle("aaabcc".to_string()) == "a3b1c2")).unwrap_or(false) { ok += 1 } else { bad.push(2) }
    if catch_unwind(AssertUnwindSafe(|| rle("aaaaaaaaaaaa".to_string()) == "a12")).unwrap_or(false) { ok += 1 } else { bad.push(3) }
    if catch_unwind(AssertUnwindSafe(|| rle("abA".to_string()) == "a1b1A1")).unwrap_or(false) { ok += 1 } else { bad.push(4) }
    if catch_unwind(AssertUnwindSafe(|| rle("aAa".to_string()) == "a1A1a1")).unwrap_or(false) { ok += 1 } else { bad.push(5) }
    println!("rle\t{}\t6\t{:?}", ok, bad); }
  { let mut ok = 0; let mut bad: Vec<usize> = vec![];
    if catch_unwind(AssertUnwindSafe(|| parse_pairs("a=1;b=2".to_string()) == vec![("a".to_string(), "1".to_string()), ("b".to_string(), "2".to_string())])).unwrap_or(false) { ok += 1 } else { bad.push(0) }
    if catch_unwind(AssertUnwindSafe(|| parse_pairs("".to_string()) == vec![])).unwrap_or(false) { ok += 1 } else { bad.push(1) }
    if catch_unwind(AssertUnwindSafe(|| parse_pairs("a=1;;b".to_string()) == vec![("a".to_string(), "1".to_string())])).unwrap_or(false) { ok += 1 } else { bad.push(2) }
    if catch_unwind(AssertUnwindSafe(|| parse_pairs(" a = 1 ; b=x=y ".to_string()) == vec![("a".to_string(), "1".to_string()), ("b".to_string(), "x=y".to_string())])).unwrap_or(false) { ok += 1 } else { bad.push(3) }
    if catch_unwind(AssertUnwindSafe(|| parse_pairs("a=1;b=2;a=3".to_string()) == vec![("a".to_string(), "3".to_string()), ("b".to_string(), "2".to_string())])).unwrap_or(false) { ok += 1 } else { bad.push(4) }
    if catch_unwind(AssertUnwindSafe(|| parse_pairs("=v;k=".to_string()) == vec![("".to_string(), "v".to_string()), ("k".to_string(), "".to_string())])).unwrap_or(false) { ok += 1 } else { bad.push(5) }
    if catch_unwind(AssertUnwindSafe(|| parse_pairs(";;;".to_string()) == vec![])).unwrap_or(false) { ok += 1 } else { bad.push(6) }
    println!("parse_pairs\t{}\t7\t{:?}", ok, bad); }
  { let mut ok = 0; let mut bad: Vec<usize> = vec![];
    if catch_unwind(AssertUnwindSafe(|| truncate("hello".to_string(), 10u64) == "hello")).unwrap_or(false) { ok += 1 } else { bad.push(0) }
    if catch_unwind(AssertUnwindSafe(|| truncate("hello".to_string(), 5u64) == "hello")).unwrap_or(false) { ok += 1 } else { bad.push(1) }
    if catch_unwind(AssertUnwindSafe(|| truncate("hello".to_string(), 2u64) == "he...")).unwrap_or(false) { ok += 1 } else { bad.push(2) }
    if catch_unwind(AssertUnwindSafe(|| truncate("ñandú".to_string(), 3u64) == "ñan...")).unwrap_or(false) { ok += 1 } else { bad.push(3) }
    if catch_unwind(AssertUnwindSafe(|| truncate("日本語".to_string(), 2u64) == "日本...")).unwrap_or(false) { ok += 1 } else { bad.push(4) }
    if catch_unwind(AssertUnwindSafe(|| truncate("".to_string(), 0u64) == "")).unwrap_or(false) { ok += 1 } else { bad.push(5) }
    if catch_unwind(AssertUnwindSafe(|| truncate("a".to_string(), 0u64) == "...")).unwrap_or(false) { ok += 1 } else { bad.push(6) }
    if catch_unwind(AssertUnwindSafe(|| truncate("ñandú".to_string(), 5u64) == "ñandú")).unwrap_or(false) { ok += 1 } else { bad.push(7) }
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
    if catch_unwind(AssertUnwindSafe(|| checked_sum(vec![]).ok() == Some((0i64)))).unwrap_or(false) { ok += 1 } else { bad.push(0) }
    if catch_unwind(AssertUnwindSafe(|| checked_sum(vec![(1i64), (2i64), (3i64)]).ok() == Some((6i64)))).unwrap_or(false) { ok += 1 } else { bad.push(1) }
    if catch_unwind(AssertUnwindSafe(|| checked_sum(vec![(9223372036854775807i64), (1i64)]).ok() == None)).unwrap_or(false) { ok += 1 } else { bad.push(2) }
    if catch_unwind(AssertUnwindSafe(|| checked_sum(vec![(9223372036854775807i64), (1i64), (-1i64)]).ok() == Some((9223372036854775807i64)))).unwrap_or(false) { ok += 1 } else { bad.push(3) }
    if catch_unwind(AssertUnwindSafe(|| checked_sum(vec![i64::MIN, (-1i64)]).ok() == None)).unwrap_or(false) { ok += 1 } else { bad.push(4) }
    if catch_unwind(AssertUnwindSafe(|| checked_sum(vec![(9223372036854775807i64), (9223372036854775807i64), i64::MIN, i64::MIN]).ok() == Some((-2i64)))).unwrap_or(false) { ok += 1 } else { bad.push(5) }
    if catch_unwind(AssertUnwindSafe(|| checked_sum(vec![i64::MIN]).ok() == Some(i64::MIN))).unwrap_or(false) { ok += 1 } else { bad.push(6) }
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
