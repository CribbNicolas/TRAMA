/// Returns the quotient rounded towards negative infinity and the matching remainder,
/// which is zero or has the sign of `b`.
pub fn floor_div_mod(a: i64, b: i64) -> (i64, i64) {
    let mut q = a / b;
    let mut r = a % b;
    if r != 0 && ((r < 0) != (b < 0)) {
        q -= 1;
        r += b;
    }
    (q, r)
}
