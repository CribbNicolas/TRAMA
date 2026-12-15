/// Returns the largest `r` with `r * r <= n`.
pub fn isqrt(n: u64) -> u64 {
    // Floating-point estimate, then correct the rounding error exactly.
    let mut r = (n as f64).sqrt() as u64;
    while r.checked_mul(r).map_or(true, |sq| sq > n) {
        r -= 1;
    }
    while (r + 1).checked_mul(r + 1).is_some_and(|sq| sq <= n) {
        r += 1;
    }
    r
}
