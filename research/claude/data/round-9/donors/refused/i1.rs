// I1: the counting loop written with an index.
use std::collections::HashMap;
fn main() { let mut counts: HashMap<&str, u64> = HashMap::new(); for w in ["a"] { counts[w] += 1; } println!("{:?}", counts); }
