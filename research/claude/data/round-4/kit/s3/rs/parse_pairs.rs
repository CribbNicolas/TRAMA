use std::collections::HashMap;

/// Parses `key=value` entries separated by semicolons.
///
/// Entries without `=` are ignored. Later values replace earlier ones while
/// the key keeps the position of its first occurrence.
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
