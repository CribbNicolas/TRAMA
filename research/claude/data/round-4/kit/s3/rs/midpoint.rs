/// Returns the average of `a` and `b` rounded towards negative infinity, without overflow.
pub fn midpoint(a: i64, b: i64) -> i64 {
    (a >> 1) + (b >> 1) + (a & b & 1)
}
