use std::time::{Duration, SystemTime};

pub fn is_stale(updated: SystemTime, at: SystemTime, limit: Duration) -> bool {
    at.duration_since(updated).map_or(false, |d| d > limit)
}

pub fn stale_now(updated: SystemTime) -> bool {
    is_stale(updated, SystemTime::now(), Duration::from_secs(30 * 86400))
}
