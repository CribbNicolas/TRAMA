// K1: extend a list with itself.
fn main() { let mut out = vec![5u64]; out.push(out.len() as u64); out.extend(&out); println!("{:?}", out); }
