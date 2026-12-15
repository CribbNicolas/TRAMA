/// Applies the swaps in order; a swap with a position outside the list is skipped.
pub fn apply_swaps(xs: &[i64], swaps: &[(usize, usize)]) -> Vec<i64> {
    let mut out = xs.to_vec();
    let n = out.len();
    for &(i, j) in swaps {
        if i < n && j < n {
            out.swap(i, j);
        }
    }
    out
}
