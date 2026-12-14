// Run-time support for TRAMA translated to Rust (spike). std only.
#![allow(dead_code)]
use std::collections::HashMap;
use std::hash::Hash;
use std::rc::Rc;

pub type Int = i64;
pub type Nat = u64;
pub type Time = i64; // nanoseconds; the specification does not fix it
pub type Str = Rc<str>;
pub type List<T> = Rc<Vec<T>>;
pub type Map<K, V> = Rc<OMap<K, V>>;
pub type Pos = &'static str; // "definition line:column" of the TRAMA source

// ---- panics (TRAMA-02 §4.3)
#[cold]
#[inline(never)]
pub fn trama_panic(kind: &'static str, pos: Pos) -> ! {
    panic!("T7002 {} at {}", kind, pos)
}

// ---- checked integers
macro_rules! checked_ops {
    ($t:ty, $add:ident, $sub:ident, $mul:ident, $div:ident, $rem:ident) => {
        #[inline(always)]
        pub fn $add(a: $t, b: $t, p: Pos) -> $t {
            match a.checked_add(b) { Some(v) => v, None => trama_panic("overflow", p) }
        }
        #[inline(always)]
        pub fn $sub(a: $t, b: $t, p: Pos) -> $t {
            match a.checked_sub(b) { Some(v) => v, None => trama_panic("overflow", p) }
        }
        #[inline(always)]
        pub fn $mul(a: $t, b: $t, p: Pos) -> $t {
            match a.checked_mul(b) { Some(v) => v, None => trama_panic("overflow", p) }
        }
        #[inline(always)]
        pub fn $div(a: $t, b: $t, p: Pos) -> $t {
            match a.checked_div(b) { Some(v) => v, None => trama_panic(if b == 0 { "division by zero" } else { "overflow" }, p) }
        }
        #[inline(always)]
        pub fn $rem(a: $t, b: $t, p: Pos) -> $t {
            match a.checked_rem(b) { Some(v) => v, None => trama_panic(if b == 0 { "division by zero" } else { "overflow" }, p) }
        }
    };
}
checked_ops!(Int, add_i, sub_i, mul_i, div_i, rem_i);
checked_ops!(Nat, add_n, sub_n, mul_n, div_n, rem_n);

#[inline(always)]
pub fn to_nat_i(a: Int, p: Pos) -> Nat { if a >= 0 { a as Nat } else { trama_panic("overflow", p) } }
#[inline(always)]
pub fn to_nat_u8(a: u8) -> Nat { a as Nat }
#[inline(always)]
pub fn to_int_n(a: Nat, p: Pos) -> Int { if a <= i64::MAX as u64 { a as Int } else { trama_panic("overflow", p) } }

// ---- lists as values: counted, copied on write when shared
#[inline(always)]
pub fn ix(i: Nat, len: usize, p: Pos) -> usize {
    if (i as usize) < len { i as usize } else { trama_panic("index out of range", p) }
}
pub fn list<T>(v: Vec<T>) -> List<T> { Rc::new(v) }
pub fn repeat<T: Clone>(x: T, n: Nat) -> List<T> { Rc::new(vec![x; n as usize]) }
pub fn len<T>(xs: &List<T>) -> Nat { xs.len() as Nat }
#[inline(always)]
pub fn at<T: Clone>(xs: &List<T>, i: Nat, p: Pos) -> T { xs[ix(i, xs.len(), p)].clone() }
#[inline(always)]
pub fn at_mut<T: Clone>(xs: &mut List<T>, i: Nat, p: Pos) -> &mut T {
    let v = Rc::make_mut(xs); // copies here when the value is shared
    let k = ix(i, v.len(), p);
    &mut v[k]
}
pub fn range(from: Nat, to: Nat) -> List<Nat> { Rc::new((from..to).collect()) }
pub fn enumerate<T: Clone>(xs: &List<T>) -> List<(Nat, T)> {
    Rc::new(xs.iter().enumerate().map(|(i, x)| (i as Nat, x.clone())).collect())
}
pub fn take<T: Clone>(xs: &List<T>, n: Nat) -> List<T> { Rc::new(xs.iter().take(n as usize).cloned().collect()) }
pub fn map<T, U>(xs: &List<T>, mut f: impl FnMut(&T) -> U) -> List<U> { Rc::new(xs.iter().map(|x| f(x)).collect()) }
pub fn try_map<T, U, E>(xs: &List<T>, mut f: impl FnMut(&T) -> Result<U, E>) -> Result<List<U>, E> {
    let mut out = Vec::with_capacity(xs.len());
    for x in xs.iter() { out.push(f(x)?); }
    Ok(Rc::new(out))
}
pub fn filter<T: Clone>(xs: &List<T>, mut f: impl FnMut(&T) -> bool) -> List<T> {
    Rc::new(xs.iter().filter(|x| f(x)).cloned().collect())
}
pub fn sum_f32(xs: &List<f32>) -> f32 { let mut s = 0.0f32; for x in xs.iter() { s += *x; } s }
pub fn sum_i(xs: &List<Int>, p: Pos) -> Int {
    let mut s: i128 = 0; // one check at the end (TRAMA-02 §4.4)
    for x in xs.iter() { s += *x as i128; }
    Int::try_from(s).unwrap_or_else(|_| trama_panic("overflow", p))
}
pub fn sum_n(xs: &List<Nat>, p: Pos) -> Nat {
    let mut s: u128 = 0;
    for x in xs.iter() { s += *x as u128; }
    Nat::try_from(s).unwrap_or_else(|_| trama_panic("overflow", p))
}
pub fn sum_by_i<T>(xs: &List<T>, mut f: impl FnMut(&T) -> Int, p: Pos) -> Int {
    let mut s: i128 = 0;
    for x in xs.iter() { s += f(x) as i128; }
    Int::try_from(s).unwrap_or_else(|_| trama_panic("overflow", p))
}
pub fn sort_by<T: Clone, K: Ord>(xs: &List<T>, mut key: impl FnMut(&T) -> K) -> List<T> {
    let mut v: Vec<T> = (**xs).clone();
    v.sort_by(|a, b| key(a).cmp(&key(b))); // stable
    Rc::new(v)
}
pub fn sort_desc<T: Clone, K: Ord>(xs: &List<T>, mut key: impl FnMut(&T) -> K) -> List<T> {
    let mut v: Vec<T> = (**xs).clone();
    v.sort_by(|a, b| key(b).cmp(&key(a)));
    Rc::new(v)
}

// ---- maps that iterate in insertion order and compare without order
#[derive(Clone, Debug)]
pub struct OMap<K, V> { pub entries: Vec<(K, V)>, pub index: HashMap<K, usize> }
impl<K: Eq + Hash + Clone, V> OMap<K, V> {
    pub fn new() -> Self { OMap { entries: Vec::new(), index: HashMap::new() } }
    pub fn get(&self, k: &K) -> Option<&V> { self.index.get(k).map(|&i| &self.entries[i].1) }
    pub fn put(&mut self, k: K, v: V) {
        match self.index.get(&k) {
            Some(&i) => self.entries[i].1 = v,
            None => { self.index.insert(k.clone(), self.entries.len()); self.entries.push((k, v)); }
        }
    }
}
impl<K: Eq + Hash + Clone, V: PartialEq> PartialEq for OMap<K, V> {
    fn eq(&self, o: &Self) -> bool {
        self.entries.len() == o.entries.len() && self.entries.iter().all(|(k, v)| o.get(k) == Some(v))
    }
}
pub fn map_new<K: Eq + Hash + Clone, V>() -> Map<K, V> { Rc::new(OMap::new()) }
pub fn map_of<K: Eq + Hash + Clone, V, const N: usize>(pairs: [(K, V); N]) -> Map<K, V> {
    let mut m = OMap::new();
    for (k, v) in pairs { m.put(k, v); }
    Rc::new(m)
}
pub fn map_put<K: Eq + Hash + Clone, V: Clone>(m: &mut Map<K, V>, k: K, v: V) { Rc::make_mut(m).put(k, v) }
pub fn map_get<K: Eq + Hash + Clone, V: Clone>(m: &Map<K, V>, k: &K) -> Option<V> { m.get(k).cloned() }
pub fn map_has<K: Eq + Hash + Clone, V>(m: &Map<K, V>, k: &K) -> bool { m.index.contains_key(k) }
pub fn group_by<T: Clone, K: Eq + Hash + Clone>(xs: &List<T>, mut f: impl FnMut(&T) -> K) -> Map<K, List<T>> {
    let mut m: OMap<K, List<T>> = OMap::new();
    for x in xs.iter() {
        let k = f(x);
        match m.index.get(&k) {
            Some(&i) => Rc::make_mut(&mut m.entries[i].1).push(x.clone()),
            None => { m.index.insert(k.clone(), m.entries.len()); m.entries.push((k, Rc::new(vec![x.clone()]))); }
        }
    }
    Rc::new(m)
}
pub fn map_pairs<K, V, U>(m: &Map<K, V>, mut f: impl FnMut(&K, &V) -> U) -> List<U> {
    Rc::new(m.entries.iter().map(|(k, v)| f(k, v)).collect())
}

// ---- text
pub fn s(lit: &str) -> Str { Rc::from(lit) }
pub fn lines(t: &Str) -> List<Str> { Rc::new(t.split('\n').map(Rc::from).collect()) }
pub fn trim(t: &Str) -> Str { Rc::from(t.trim()) }
pub fn starts_with(t: &Str, p: &str) -> bool { t.starts_with(p) }
pub fn split_once(t: &Str, sep: &str) -> Option<(Str, Str)> { t.split_once(sep).map(|(a, b)| (Rc::from(a), Rc::from(b))) }
#[derive(Clone, PartialEq, Debug)]
pub struct ParseError;
pub fn parse_nat(t: &Str) -> Result<Nat, ParseError> {
    if t.is_empty() || !t.bytes().all(|b| b.is_ascii_digit()) { return Err(ParseError); }
    t.parse::<u64>().map_err(|_| ParseError)
}
pub fn to_str_n(n: Nat) -> Str { Rc::from(n.to_string()) }

// ---- laws: a generator over a stream of choices, and a runner that turns a panic into a failed law.
// No shrinking, no cache, no stored counterexamples: those are not written.
pub struct Gen { s: u64 }
impl Gen {
    pub fn new(seed: u64) -> Gen { Gen { s: seed | 1 } }
    pub fn next(&mut self) -> u64 { self.s ^= self.s << 13; self.s ^= self.s >> 7; self.s ^= self.s << 17; self.s }
    pub fn below(&mut self, n: u64) -> u64 { self.next() % n }
    pub fn list<T>(&mut self, max: u64, mut f: impl FnMut(&mut Gen) -> T) -> List<T> {
        let n = self.below(max + 1);
        Rc::new((0..n).map(|_| f(self)).collect())
    }
}
pub fn run_law(name: &str, cases: u32, mut f: impl FnMut(&mut Gen) -> Option<bool>) {
    let mut g = Gen::new(0x9E3779B97F4A7C15 ^ name.len() as u64);
    let (mut ran, mut discarded) = (0, 0);
    for case in 0..cases {
        match std::panic::catch_unwind(std::panic::AssertUnwindSafe(|| f(&mut g))) {
            Ok(Some(true)) => ran += 1,
            Ok(None) => discarded += 1,
            Ok(Some(false)) => { println!("law {name}: FAILS on case {case}"); return; }
            Err(e) => {
                let msg = e.downcast_ref::<String>().cloned().unwrap_or_default();
                println!("law {name}: FAILS on case {case}: {msg}");
                return;
            }
        }
    }
    println!("law {name}: pass, {ran} cases, {discarded} discarded");
}
