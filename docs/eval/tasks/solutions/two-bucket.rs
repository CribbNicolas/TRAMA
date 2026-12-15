#[derive(Debug, Clone, PartialEq)]
pub struct Measure {
    pub moves: i64,
    pub goal_bucket: String,
    pub other_bucket: i64,
}

pub fn measure(bucket_one: i64, bucket_two: i64, goal: i64, start_bucket: String) -> Result<Measure, String> {
    use std::collections::{HashSet, VecDeque};
    let first_is_one = start_bucket == "one";
    let start = if first_is_one { (bucket_one, 0) } else { (0, bucket_two) };
    let forbidden = if first_is_one { (0, bucket_two) } else { (bucket_one, 0) };
    let mut queue = VecDeque::from([(start, 1i64)]);
    let mut seen = HashSet::from([start]);
    while let Some(((a, b), moves)) = queue.pop_front() {
        if a == goal {
            return Ok(Measure { moves, goal_bucket: "one".to_string(), other_bucket: b });
        }
        if b == goal {
            return Ok(Measure { moves, goal_bucket: "two".to_string(), other_bucket: a });
        }
        let ab = a.min(bucket_two - b);
        let ba = b.min(bucket_one - a);
        for state in [(bucket_one, b), (a, bucket_two), (0, b), (a, 0), (a - ab, b + ab), (a + ba, b - ba)] {
            if state != forbidden && seen.insert(state) {
                queue.push_back((state, moves + 1));
            }
        }
    }
    Err("impossible".to_string())
}
