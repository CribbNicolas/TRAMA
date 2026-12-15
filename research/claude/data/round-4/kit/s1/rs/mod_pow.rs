/// Returns `base` raised to `exp`, reduced modulo `m` (`m >= 1`).
pub fn mod_pow(base: u64, exp: u64, m: u64) -> u64 {
    assert!(m > 0, "modulus must be at least 1");
    let m = u128::from(m);
    let mut result: u128 = 1 % m;
    let mut b = u128::from(base) % m;
    let mut e = exp;
    while e > 0 {
        if e & 1 == 1 {
            result = result * b % m;
        }
        b = b * b % m;
        e >>= 1;
    }
    result as u64
}
