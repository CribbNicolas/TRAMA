/// Applies position swaps in order, skipping any swap with an out-of-range position.
pub fn apply_swaps(items: &[i64], swaps: &[(usize, usize)]) -> Vec<i64> {
    let mut result = items.to_vec();
    let n = result.len();
    for &(i, j) in swaps {
        if i < n && j < n {
            result.swap(i, j);
        }
    }
    result
}
