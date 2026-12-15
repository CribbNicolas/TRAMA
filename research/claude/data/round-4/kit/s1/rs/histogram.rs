/// Counts how often each value 0..=9 occurs; other values are ignored.
pub fn histogram(xs: &[i64]) -> [u64; 10] {
    let mut counts = [0u64; 10];
    for &x in xs {
        if (0..=9).contains(&x) {
            counts[x as usize] += 1;
        }
    }
    counts
}
