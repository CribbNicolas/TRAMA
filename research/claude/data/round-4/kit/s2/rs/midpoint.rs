/// Average of `a` and `b` rounded towards negative infinity, without overflow.
pub fn midpoint(a: i64, b: i64) -> i64 {
    // Arithmetic shifts floor each half; add back the carry when both are odd.
    (a >> 1) + (b >> 1) + (a & b & 1)
}
