// A4: the length read inside the index of the place written.
fn boom() -> Result<u64, ()> { Err(()) }
fn a4() -> Result<Vec<u64>, ()> { let mut out: Vec<u64> = vec![]; out[out.len()] = boom()?; Ok(out) }
fn main() { println!("{:?}", a4()); }
