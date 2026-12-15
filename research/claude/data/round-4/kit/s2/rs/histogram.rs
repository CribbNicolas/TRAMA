/// Counts occurrences of each value 0..=9; other values are ignored.
pub fn histogram(xs: &[i64]) -> [usize; 10] {
    let mut counts = [0usize; 10];
    for &x in xs {
        if (0..=9).contains(&x) {
            counts[x as usize] += 1;
        }
    }
    counts
}
