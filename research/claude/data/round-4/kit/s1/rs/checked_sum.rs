use std::fmt;

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub struct Overflow;

impl fmt::Display for Overflow {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        f.write_str("sum does not fit in a 64-bit signed integer")
    }
}

impl std::error::Error for Overflow {}

/// Returns the exact total if it fits in `i64`, even when partial sums do not.
pub fn checked_sum(xs: &[i64]) -> Result<i64, Overflow> {
    // An i128 accumulator cannot overflow for fewer than 2^64 elements.
    let total: i128 = xs.iter().map(|&x| i128::from(x)).sum();
    i64::try_from(total).map_err(|_| Overflow)
}
