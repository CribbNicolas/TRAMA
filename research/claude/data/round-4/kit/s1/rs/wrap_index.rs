/// Maps position `i` onto a ring of `n` slots (`n >= 1`), returning a value in `0..n`.
pub fn wrap_index(i: i64, n: u64) -> u64 {
    assert!(n > 0, "ring size must be at least 1");
    i128::from(i).rem_euclid(i128::from(n)) as u64
}
