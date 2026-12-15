/// Sums `values` exactly, returning `None` if the total does not fit in an `i64`.
///
/// Intermediate partial sums may leave the `i64` range; only the final total matters.
pub fn checked_sum(values: &[i64]) -> Option<i64> {
    let total: i128 = values.iter().map(|&v| i128::from(v)).sum();
    i64::try_from(total).ok()
}
