#[derive(Debug, PartialEq)]
pub enum RpnError {
    BadToken(String),
    StackUnderflow,
    DivideByZero,
    Leftover(usize),
}

pub fn rpn(tokens: &[&str]) -> Result<f64, RpnError> {
    let mut stack: Vec<f64> = Vec::new();
    for &t in tokens {
        match t {
            "+" | "-" | "*" | "/" => {
                let b = stack.pop().ok_or(RpnError::StackUnderflow)?;
                let a = stack.pop().ok_or(RpnError::StackUnderflow)?;
                let r = match t {
                    "+" => a + b,
                    "-" => a - b,
                    "*" => a * b,
                    _ => {
                        if b == 0.0 {
                            return Err(RpnError::DivideByZero);
                        }
                        a / b
                    }
                };
                stack.push(r);
            }
            _ => {
                let v: f64 = t.parse().map_err(|_| RpnError::BadToken(t.to_string()))?;
                stack.push(v);
            }
        }
    }
    if stack.len() != 1 {
        return Err(RpnError::Leftover(stack.len()));
    }
    Ok(stack[0])
}
