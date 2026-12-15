/// Returns `items` rotated left by `k` places; `k` may exceed the length.
pub fn rotate_left(items: &[i64], k: u64) -> Vec<i64> {
    let mut result = items.to_vec();
    if !result.is_empty() {
        let shift = (k % result.len() as u64) as usize;
        result.rotate_left(shift);
    }
    result
}
