/// Returns the running (prefix) maximum of `xs`.
pub fn running_max(xs: &[i64]) -> Vec<i64> {
    xs.iter()
        .scan(i64::MIN, |best, &x| {
            *best = (*best).max(x);
            Some(*best)
        })
        .collect()
}
