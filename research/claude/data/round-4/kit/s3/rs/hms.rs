/// Formats a duration in seconds as `H:MM:SS` with unpadded hours.
pub fn hms(seconds: u64) -> String {
    format!("{}:{:02}:{:02}", seconds / 3600, seconds / 60 % 60, seconds % 60)
}
