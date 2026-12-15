//== sieve_count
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
//== apply_swaps
pub fn apply_swaps(xs: &[i64], swaps: &[(usize, usize)]) -> Vec<i64> {
    let mut out = xs.to_vec();
    for &(a, b) in swaps {
        if a < out.len() && b < out.len() {
            out.swap(a, b);
        }
    }
    out
}
//== ledger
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
//== rpn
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
//== caesar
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
//== rle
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
//== parse_pairs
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
//== truncate
pub fn truncate(s: &str, n: usize) -> String {
    if s.chars().count() <= n {
        s.to_string()
    } else {
        let mut out: String = s.chars().take(n).collect();
        out.push_str("...");
        out
    }
}
//== midpoint
pub fn midpoint(a: i64, b: i64) -> i64 {
    (a as i128 + b as i128).div_euclid(2) as i64
}
//== checked_sum
pub fn checked_sum(xs: &[i64]) -> Option<i64> {
    let total: i128 = xs.iter().map(|&x| x as i128).sum();
    i64::try_from(total).ok()
}
//== isqrt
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
//== format_cents
pub fn format_cents(c: i64) -> String {
    let sign = if c < 0 { "-" } else { "" };
    let abs = c.unsigned_abs();
    format!("{}{}.{:02}", sign, abs / 100, abs % 100)
}
