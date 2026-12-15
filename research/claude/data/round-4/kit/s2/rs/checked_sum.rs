/// Sums `xs` exactly, returning `None` if the total does not fit in an `i64`.
///
/// Partial sums may leave the `i64` range; only the final total matters.
/// Accumulating in `i128` is exact for any slice shorter than 2^64 elements.
pub fn checked_sum(xs: &[i64]) -> Option<i64> {
    let total: i128 = xs.iter().map(|&x| i128::from(x)).sum();
    i64::try_from(total).ok()
}
