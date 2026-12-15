/// Returns `base^exp mod m` (0 when `m == 1`, including `exp == 0`).
///
/// # Panics
/// Panics if `m` is 0.
pub fn mod_pow(base: u64, mut exp: u64, m: u64) -> u64 {
    assert!(m != 0, "modulus must be positive");
    let m = u128::from(m);
    let mut base = u128::from(base) % m;
    let mut result = 1 % m;
    while exp > 0 {
        if exp & 1 == 1 {
            result = result * base % m;
        }
        base = base * base % m;
        exp >>= 1;
    }
    result as u64
}
