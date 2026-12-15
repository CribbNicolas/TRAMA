/// Formats a duration in seconds as `H:MM:SS` with unpadded hours.
pub fn hms(seconds: u64) -> String {
    let h = seconds / 3600;
    let m = seconds % 3600 / 60;
    let s = seconds % 60;
    format!("{h}:{m:02}:{s:02}")
}
