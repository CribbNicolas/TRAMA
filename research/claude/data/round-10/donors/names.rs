// Round 10, Rust: the nearest std spelling of prelude entries whose meaning a habit may carry in another way.
// Built twice by r10_names.sh: with -O (release, no overflow checks) and without (debug).
use std::cmp::Reverse;
use std::collections::{HashMap, HashSet};
use std::hint::black_box as bb;

fn out(id: &str, spelling: &str, v: String) {
    println!("{}\t{}\t{}", id, spelling, v);
}
fn varies<T: PartialEq>(f: impl Fn() -> T) -> bool {
    let a = f();
    (0..50).any(|_| f() != a)
}

fn main() {
    let xs = ["a1", "b1", "a2"];
    let k = |s: &&str| s.as_bytes()[0];
    let runs: Vec<Vec<&str>> = xs.chunk_by(|a, b| k(a) == k(b)).map(|c| c.to_vec()).collect();
    out("L1 group_by", "slice::chunk_by", format!("{:?}", runs));
    let by_map = || {
        let mut m: HashMap<u8, Vec<&str>> = HashMap::new();
        for x in xs.iter() { m.entry(k(x)).or_default().push(x); }
        m.into_iter().map(|(key, v)| (key as char, v)).collect::<Vec<_>>()
    };
    let mut g = by_map();
    g.sort();
    out("L1 group_by", "HashMap entry loop, sorted for printing", format!("{:?}", g));
    out("L1 group_by", "HashMap entry loop: key order varies among 50 fresh maps", format!("{}", varies(by_map)));

    let ys = vec![3u64, 1, 3, 2, 1];
    let mut d = ys.clone();
    d.dedup();
    out("L2 uniq", "Vec::dedup", format!("{:?}", d));
    let mut sd = ys.clone();
    sd.sort();
    sd.dedup();
    out("L2 uniq", "sort, then dedup", format!("{:?}", sd));
    let mut seen = HashSet::new();
    let kept: Vec<u64> = ys.iter().copied().filter(|x| seen.insert(*x)).collect();
    out("L2 uniq", "filter with a seen set", format!("{:?}", kept));
    out("L2 uniq", "collect into a HashSet: order varies among 50 fresh sets",
        format!("{}", varies(|| ys.iter().copied().collect::<HashSet<u64>>().into_iter().collect::<Vec<_>>())));

    let zs = ["ab", "ac", "b"];
    let m: HashMap<u8, &str> = zs.iter().map(|x| (k(x), *x)).collect();
    let mut vals: Vec<&str> = m.values().copied().collect();
    vals.sort();
    out("L3 uniq_by", "collect (key, x) into a HashMap, values sorted for printing", format!("{:?}", vals));
    let mut seen = HashSet::new();
    let kept: Vec<&str> = zs.iter().copied().filter(|x| seen.insert(k(x))).collect();
    out("L3 uniq_by", "filter with a seen set", format!("{:?}", kept));

    let ps = vec![("a", 1u64), ("b", 2), ("c", 1)];
    let names = |v: &Vec<(&'static str, u64)>| v.iter().map(|p| p.0).collect::<Vec<&'static str>>();
    let mut a = ps.clone();
    a.sort_by_key(|p| Reverse(p.1));
    out("L4 sort_desc", "sort_by_key(Reverse)", format!("{:?}", names(&a)));
    let mut b = ps.clone();
    b.sort_by(|x, y| y.1.cmp(&x.1));
    out("L4 sort_desc", "sort_by(|x, y| y.1.cmp(&x.1))", format!("{:?}", names(&b)));
    let mut c = ps.clone();
    c.sort_by_key(|p| p.1);
    c.reverse();
    out("L4 sort_desc", "sort_by_key, then reverse", format!("{:?}", names(&c)));

    let big: Vec<(u64, u64)> = (0..1000u64).map(|i| (i % 2, i)).collect();
    let stable = |v: &Vec<(u64, u64)>| v.windows(2).all(|w| w[0].0 != w[1].0 || w[0].1 < w[1].1);
    let mut s1 = big.clone();
    s1.sort_by_key(|p| p.0);
    out("L5 sort_by stable", "sort_by_key on 1000 pairs", format!("{}", stable(&s1)));
    let mut s2 = big.clone();
    s2.sort_unstable_by_key(|p| p.0);
    out("L5 sort_by stable", "sort_unstable_by_key on 1000 pairs", format!("{}", stable(&s2)));

    let ints = bb(vec![i64::MAX, 1]);
    let r = std::panic::catch_unwind(|| ints.iter().sum::<i64>());
    out("L6 sum, Int", "iter().sum::<i64>()", match r { Ok(v) => v.to_string(), Err(_) => "panic".into() });
    out("L6 sum, Int", "try_fold(checked_add)", format!("{:?}", ints.iter().try_fold(0i64, |a, b| a.checked_add(*b))));

    for (a, b) in [(-7i64, 2i64), (7, -2), (-7, -2)] {
        let (a, b) = (bb(a), bb(b));
        let id = format!("N1 divmod({}, {})", a, b);
        out(&id, "(a / b, a % b)", format!("{:?}", (a / b, a % b)));
        out(&id, "(div_euclid, rem_euclid)", format!("{:?}", (a.div_euclid(b), a.rem_euclid(b))));
    }

    let mut t = vec![char::from_u32(0x1F600).unwrap().to_string(), char::from_u32(0xFF61).unwrap().to_string()];
    t.sort();
    out("T1 sort by code point", "Vec<String>::sort", format!("{:?}",
        t.iter().map(|c| format!("U+{:04X}", c.chars().next().unwrap() as u32)).collect::<Vec<_>>()));
}
