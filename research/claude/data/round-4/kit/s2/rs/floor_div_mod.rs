/// Floor division of `a` by `b` with the matching remainder (zero or the sign of `b`).
///
/// # Panics
/// Panics if `b` is 0 or on `(i64::MIN, -1)`.
pub fn floor_div_mod(a: i64, b: i64) -> (i64, i64) {
    let (mut q, mut r) = (a / b, a % b);
    if r != 0 && (r < 0) != (b < 0) {
        q -= 1;
        r += b;
    }
    (q, r)
}
