#[derive(Debug, Clone, PartialEq)]
pub struct Start {
    pub x: f64,
    pub y: f64,
    pub angle: f64,
}

#[derive(Debug, Clone, PartialEq)]
pub struct Prism {
    pub id: i64,
    pub x: f64,
    pub y: f64,
    pub angle: f64,
}

#[derive(Debug, Clone, PartialEq)]
pub struct Hits {
    pub sequence: Vec<i64>,
}

pub fn find_sequence(start: Start, prisms: Vec<Prism>) -> Hits {
    let (mut x, mut y, mut angle) = (start.x, start.y, start.angle);
    let mut sequence: Vec<i64> = Vec::new();
    let mut current: Option<usize> = None;
    for _ in 0..(10 * prisms.len() + 10) {
        let (dx, dy) = (angle.to_radians().cos(), angle.to_radians().sin());
        let mut best: Option<(f64, usize)> = None;
        for (i, prism) in prisms.iter().enumerate() {
            if Some(i) == current {
                continue;
            }
            let (px, py) = (prism.x - x, prism.y - y);
            let along = px * dx + py * dy;
            let across = px * dy - py * dx;
            if along > 1e-9 && across.abs() <= 1e-3 * along.max(1.0) {
                if best.map_or(true, |(d, _)| along < d) {
                    best = Some((along, i));
                }
            }
        }
        let Some((_, i)) = best else { break };
        current = Some(i);
        sequence.push(prisms[i].id);
        x = prisms[i].x;
        y = prisms[i].y;
        angle += prisms[i].angle;
    }
    Hits { sequence }
}
