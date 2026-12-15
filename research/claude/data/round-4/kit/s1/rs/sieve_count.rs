/// Returns the number of primes strictly below `n`.
pub fn sieve_count(n: usize) -> usize {
    if n < 3 {
        return 0;
    }
    let mut is_prime = vec![true; n];
    is_prime[0] = false;
    is_prime[1] = false;
    let mut i = 2;
    while i * i < n {
        if is_prime[i] {
            for j in (i * i..n).step_by(i) {
                is_prime[j] = false;
            }
        }
        i += 1;
    }
    is_prime.iter().filter(|&&p| p).count()
}
