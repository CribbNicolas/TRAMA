use std::collections::HashMap;

/// Parses `key=value` entries separated by semicolons.
///
/// Entries without an equals sign (including empty ones) are ignored, spaces around
/// key and value are removed, and a repeated key takes the later value while keeping
/// the position of its first occurrence.
pub fn parse_pairs(text: &str) -> Vec<(String, String)> {
    let mut pairs: Vec<(String, String)> = Vec::new();
    let mut positions: HashMap<String, usize> = HashMap::new();
    for entry in text.split(';') {
        let Some((key, value)) = entry.split_once('=') else {
            continue;
        };
        let key = key.trim_matches(' ');
        let value = value.trim_matches(' ').to_string();
        match positions.get(key) {
            Some(&i) => pairs[i].1 = value,
            None => {
                positions.insert(key.to_string(), pairs.len());
                pairs.push((key.to_string(), value));
            }
        }
    }
    pairs
}
