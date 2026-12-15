/// Counts occurrences of each value 0..=9; other values are ignored.
pub fn histogram(values: &[i64]) -> [usize; 10] {
    let mut counts = [0usize; 10];
    for &v in values {
        if (0..=9).contains(&v) {
            counts[v as usize] += 1;
        }
    }
    counts
}
