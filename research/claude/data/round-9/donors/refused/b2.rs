// B2: insert into the map being iterated.
use std::collections::HashMap;
fn main() { let mut m = HashMap::from([(1u64, 1u64)]); for (k, v) in &m { m.insert(k + 1, *v); } println!("{}", m.len()); }
