use std::fmt;

#[derive(Debug, Clone, PartialEq, Eq)]
pub enum RpnError {
    /// An operator found fewer than two values on the stack.
    StackUnderflow,
    /// A token was neither an integer nor an operator.
    InvalidToken(String),
    /// The expression did not leave exactly one value.
    LeftoverValues(usize),
    /// An intermediate value did not fit in 64 bits.
    Overflow,
}

impl fmt::Display for RpnError {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        match self {
            RpnError::StackUnderflow => write!(f, "operator needs two operands"),
            RpnError::InvalidToken(t) => write!(f, "invalid token {t:?}"),
            RpnError::LeftoverValues(n) => write!(f, "expression leaves {n} values, expected 1"),
            RpnError::Overflow => write!(f, "arithmetic overflow"),
        }
    }
}

impl std::error::Error for RpnError {}

fn parse_integer(token: &str) -> Option<i64> {
    let digits = token.strip_prefix('-').unwrap_or(token);
    if digits.is_empty() || !digits.bytes().all(|b| b.is_ascii_digit()) {
        return None;
    }
    token.parse().ok()
}

/// Evaluates a reverse Polish expression of integers and `+`, `-`, `*`.
pub fn rpn<S: AsRef<str>>(tokens: &[S]) -> Result<i64, RpnError> {
    let mut stack: Vec<i64> = Vec::new();
    for token in tokens {
        let token = token.as_ref();
        let op: Option<fn(i64, i64) -> Option<i64>> = match token {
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
                let value =
                    parse_integer(token).ok_or_else(|| RpnError::InvalidToken(token.to_string()))?;
                stack.push(value);
            }
        }
    }
    match stack.as_slice() {
        [value] => Ok(*value),
        _ => Err(RpnError::LeftoverValues(stack.len())),
    }
}
