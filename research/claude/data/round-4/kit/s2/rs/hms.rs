/// Formats a duration in seconds as `H:MM:SS` with unpadded hours.
pub fn hms(seconds: u64) -> String {
    let (hours, rem) = (seconds / 3600, seconds % 3600);
    format!("{hours}:{:02}:{:02}", rem / 60, rem % 60)
}
