// Round 10: spec/examples/shop.trama's `top` in two Rust spellings, on the cases shop_ties.py wrote.
// Usage: shop_ties CASES > results.tsv
// "sort_by desc": a stable sort, greatest total first. "select_nth_unstable_by": the top-k selection the round-4
// Rust arm wrote for its k-nearest task (docs/review/_records/round-4/work/J2/rs/t15_k_nearest.rs), then a sort.
// Groups keep the order of first appearance, as TRAMA's maps do (an IndexMap would do the same).
use std::io::BufRead;

fn grouped(orders: &[(String, u64, String)]) -> Vec<(String, u64)> {
    let mut g: Vec<(String, u64)> = Vec::new();
    for (c, t, s) in orders {
        if s != "Paid" { continue; }
        match g.iter_mut().find(|p| &p.0 == c) {
            Some(p) => p.1 += t,
            None => g.push((c.clone(), *t)),
        }
    }
    g
}

fn top_sort(mut g: Vec<(String, u64)>, n: usize) -> Vec<(String, u64)> {
    g.sort_by(|a, b| b.1.cmp(&a.1));
    g.truncate(n);
    g
}

fn top_select(mut g: Vec<(String, u64)>, n: usize) -> Vec<(String, u64)> {
    if n == 0 { return Vec::new(); }
    if n < g.len() {
        g.select_nth_unstable_by(n - 1, |a, b| b.1.cmp(&a.1));
        g.truncate(n);
    }
    g.sort_by(|a, b| b.1.cmp(&a.1));
    g
}

fn show(v: &[(String, u64)]) -> String {
    v.iter().map(|(c, t)| format!("{}:{}", c, t)).collect::<Vec<_>>().join(",")
}

fn main() {
    let path = std::env::args().nth(1).expect("cases file");
    let file = std::io::BufReader::new(std::fs::File::open(path).unwrap());
    let spellings: [(&str, fn(Vec<(String, u64)>, usize) -> Vec<(String, u64)>); 2] =
        [("sort_by desc", top_sort), ("select_nth_unstable_by", top_select)];
    for (i, line) in file.lines().enumerate() {
        let line = line.unwrap();
        let (n, rest) = line.split_once(';').unwrap();
        let n: usize = n.parse().unwrap();
        let orders: Vec<(String, u64, String)> = rest.split(',').filter(|s| !s.is_empty()).map(|o| {
            let f: Vec<&str> = o.split(':').collect();
            (f[0].to_string(), f[1].parse().unwrap(), f[2].to_string())
        }).collect();
        let paid: Vec<(String, u64, String)> = orders.iter().filter(|o| o.2 == "Paid").cloned().collect();
        for (name, top) in spellings.iter() {
            println!("{}\t{}\tn\t{}", name, i, show(&top(grouped(&orders), n)));
            println!("{}\t{}\tpaid\t{}", name, i, show(&top(grouped(&paid), n)));
            println!("{}\t{}\tnext\t{}", name, i, show(&top(grouped(&orders), n + 1)));
        }
    }
}
