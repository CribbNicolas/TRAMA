pub fn is_armstrong_number(number: i64) -> bool {
    let digits: Vec<i64> = number.to_string().chars().map(|c| c.to_digit(10).unwrap() as i64).collect();
    let power = digits.len() as u32;
    let mut total: i128 = 0;
    for d in &digits {
        total += (*d as i128).pow(power);
    }
    total == number as i128
}
