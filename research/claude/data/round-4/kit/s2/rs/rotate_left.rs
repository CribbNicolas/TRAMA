/// Rotates `xs` left by `k` places: the element at index `k` (mod len) becomes first.
pub fn rotate_left(xs: &[i64], k: u64) -> Vec<i64> {
    if xs.is_empty() {
        return Vec::new();
    }
    let k = (k % xs.len() as u64) as usize;
    let mut out = Vec::with_capacity(xs.len());
    out.extend_from_slice(&xs[k..]);
    out.extend_from_slice(&xs[..k]);
    out
}
