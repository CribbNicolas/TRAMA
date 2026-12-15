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
