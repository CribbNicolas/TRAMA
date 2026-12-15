/// Returns the prefix maxima of `values`.
pub fn running_max(values: &[i64]) -> Vec<i64> {
    values
        .iter()
        .scan(i64::MIN, |max, &v| {
            *max = (*max).max(v);
            Some(*max)
        })
        .collect()
}
