pub fn running_median(xs: &[f64], window: usize) -> Vec<f64> {
    if window == 0 {
        return Vec::new();
    }
    let mut sorted: Vec<f64> = Vec::with_capacity(window + 1);
    let mut out = Vec::new();
    for (i, &x) in xs.iter().enumerate() {
        let pos = sorted.partition_point(|&v| v < x);
        sorted.insert(pos, x);
        if i >= window {
            let old = xs[i - window];
            let gone = sorted.partition_point(|&v| v < old);
            sorted.remove(gone);
        }
        if sorted.len() == window {
            let mid = window / 2;
            out.push(if window % 2 == 1 { sorted[mid] } else { (sorted[mid - 1] + sorted[mid]) / 2.0 });
        }
    }
    out
}
