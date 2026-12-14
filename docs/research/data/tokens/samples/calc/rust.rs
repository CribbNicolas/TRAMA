fn calc(a: f64, b: f64, op: i64) -> Result<f64, String> {
    match op {
        0 => Ok(a + b),
        1 => Ok(a - b),
        2 => Ok(a * b),
        3 => Ok(a / b),
        _ => Err("unknown".to_string()),
    }
}
