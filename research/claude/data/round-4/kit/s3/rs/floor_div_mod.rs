/// Returns `(quotient, remainder)` with the quotient rounded towards negative infinity,
/// so the remainder is zero or has the sign of `b`.
///
/// # Panics
/// Panics if `b` is 0 or on `(i64::MIN, -1)`.
pub fn floor_div_mod(a: i64, b: i64) -> (i64, i64) {
    let q = a / b;
    let r = a % b;
    if r != 0 && ((r < 0) != (b < 0)) {
        (q - 1, r + b)
    } else {
        (q, r)
    }
}
