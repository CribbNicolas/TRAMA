/// Returns the largest `r` such that `r * r <= n`.
pub fn isqrt(n: u64) -> u64 {
    // Floating-point estimate, then exact integer correction.
    let mut r = (n as f64).sqrt() as u64;
    while r.checked_mul(r).map_or(true, |sq| sq > n) {
        r -= 1;
    }
    while (r + 1).checked_mul(r + 1).is_some_and(|sq| sq <= n) {
        r += 1;
    }
    r
}
