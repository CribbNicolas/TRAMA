// B1 in place: push to the list being iterated.
fn main() { let mut out = vec![1u64, 2]; for x in &out { out.push(*x) } println!("{:?}", out); }
