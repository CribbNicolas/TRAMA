use std::collections::HashMap;

#[derive(Debug, PartialEq)]
pub struct BadLine {
    pub number: usize,
    pub text: String,
}

pub fn parse_pairs(text: &str) -> Result<HashMap<String, String>, BadLine> {
    let mut out = HashMap::new();
    for (i, line) in text.lines().enumerate() {
        if line.trim().is_empty() {
            continue;
        }
        match line.split_once('=') {
            Some((k, v)) if !k.trim().is_empty() => {
                out.insert(k.trim().to_string(), v.trim().to_string());
            }
            _ => {
                return Err(BadLine { number: i + 1, text: line.to_string() });
            }
        }
    }
    Ok(out)
}
