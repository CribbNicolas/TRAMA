fn factorial(n: u64) -> u64 {
    let mut result = 1;
    let mut x = n;
    while x > 1 {
        result *= x;
        x -= 1;
    }
    result
}
