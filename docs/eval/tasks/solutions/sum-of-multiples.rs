pub fn sum(factors: Vec<i64>, limit: i64) -> i64 {
    (1..limit).filter(|n| factors.iter().any(|f| *f > 0 && n % f == 0)).sum()
}
