#[derive(Debug, Clone, Copy, PartialEq)]
pub struct Point {
    pub x: f64,
    pub y: f64,
}

pub fn nearest(points: &[Point], query: Point, k: usize) -> Vec<Point> {
    let dist = |p: &Point| (p.x - query.x).powi(2) + (p.y - query.y).powi(2);
    let mut v = points.to_vec();
    let k = k.min(v.len());
    if k == 0 {
        return Vec::new();
    }
    if k < v.len() {
        v.select_nth_unstable_by(k - 1, |a, b| dist(a).total_cmp(&dist(b)));
        v.truncate(k);
    }
    v.sort_by(|a, b| dist(a).total_cmp(&dist(b)));
    v
}
