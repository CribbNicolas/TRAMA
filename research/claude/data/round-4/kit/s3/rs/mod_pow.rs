/// Returns `base^exp mod m` (0 when `m == 1`). `m` must be in `1..=2^32`.
pub fn mod_pow(base: u32, exp: u64, m: u64) -> u64 {
    assert!((1..=1 << 32).contains(&m), "modulus must be in 1..=2^32");
    // With m <= 2^32, every product of two residues fits in a u64.
    let mut result = 1 % m;
    let mut base = u64::from(base) % m;
    let mut exp = exp;
    while exp > 0 {
        if exp & 1 == 1 {
            result = result * base % m;
        }
        base = base * base % m;
        exp >>= 1;
    }
    result
}
