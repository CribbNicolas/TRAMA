/// Maps position `i` onto a ring of `n` slots, giving a value in `0..n`.
///
/// # Panics
/// Panics if `n` is 0 or does not fit in an `i64`.
pub fn wrap_index(i: i64, n: u64) -> u64 {
    let n = i64::try_from(n).expect("ring size must fit in i64");
    i.rem_euclid(n) as u64
}
