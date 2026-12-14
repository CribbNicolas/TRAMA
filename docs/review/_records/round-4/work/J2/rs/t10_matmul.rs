pub fn matmul(a: &[f64], b: &[f64], n: usize, m: usize, p: usize) -> Vec<f64> {
    assert!(a.len() == n * m && b.len() == m * p, "bad shape");
    let mut c = vec![0.0; n * p];
    for i in 0..n {
        for k in 0..m {
            let aik = a[i * m + k];
            let row = &b[k * p..(k + 1) * p];
            let out = &mut c[i * p..(i + 1) * p];
            for j in 0..p {
                out[j] += aik * row[j];
            }
        }
    }
    c
}
