use std::fmt;

#[derive(Debug, Clone, PartialEq, Eq)]
pub enum RpnError {
    /// An operator found fewer than two values on the stack.
    StackUnderflow,
    /// A token is neither an integer nor a supported operator.
    InvalidToken(String),
    /// The expression did not leave exactly one value.
    WrongResultCount(usize),
    /// An intermediate value does not fit in an `i64`.
    Overflow,
}

impl fmt::Display for RpnError {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        match self {
            RpnError::StackUnderflow => write!(f, "operator needs two operands"),
            RpnError::InvalidToken(t) => write!(f, "invalid token {t:?}"),
            RpnError::WrongResultCount(n) => write!(f, "expected one value at the end, found {n}"),
            RpnError::Overflow => write!(f, "arithmetic overflow"),
        }
    }
}

impl std::error::Error for RpnError {}

fn parse_int(tok: &str) -> Option<i64> {
    let digits = tok.strip_prefix('-').unwrap_or(tok);
    if digits.is_empty() || !digits.bytes().all(|b| b.is_ascii_digit()) {
        return None;
    }
    tok.parse().ok()
}

/// Evaluates a reverse Polish expression of decimal integers and `+`, `-`, `*`.
pub fn rpn<S: AsRef<str>>(tokens: &[S]) -> Result<i64, RpnError> {
    let mut stack: Vec<i64> = Vec::new();
    for tok in tokens {
        let tok = tok.as_ref();
        let op: Option<fn(i64, i64) -> Option<i64>> = match tok {
            "+" => Some(i64::checked_add),
            "-" => Some(i64::checked_sub),
            "*" => Some(i64::checked_mul),
            _ => None,
        };
        match op {
            Some(op) => {
                let right = stack.pop().ok_or(RpnError::StackUnderflow)?;
                let left = stack.pop().ok_or(RpnError::StackUnderflow)?;
                stack.push(op(left, right).ok_or(RpnError::Overflow)?);
            }
            None => {
                let value = parse_int(tok).ok_or_else(|| RpnError::InvalidToken(tok.to_owned()))?;
                stack.push(value);
            }
        }
    }
    match stack.as_slice() {
        [value] => Ok(*value),
        _ => Err(RpnError::WrongResultCount(stack.len())),
    }
}
