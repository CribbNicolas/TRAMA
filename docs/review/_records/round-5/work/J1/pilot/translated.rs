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
