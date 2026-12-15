/// Average of `a` and `b` rounded towards negative infinity, exact for all inputs.
pub fn midpoint(a: i64, b: i64) -> i64 {
    // Common bits plus half the differing bits; the arithmetic shift rounds down.
    (a & b) + ((a ^ b) >> 1)
}
