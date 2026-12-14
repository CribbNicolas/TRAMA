enum ConfigError {
    MissingEquals { line: usize },
    EmptyKey { line: usize },
}

fn parse(text: &str) -> Result<IndexMap<String, String>, ConfigError> {
    let mut out = IndexMap::new();
    for (i, raw) in text.lines().enumerate() {
        let line = raw.trim();
        if line.is_empty() || line.starts_with('#') {
            continue;
        }
        let Some((key, value)) = line.split_once('=') else {
            return Err(ConfigError::MissingEquals { line: i + 1 });
        };
        if key.trim().is_empty() {
            return Err(ConfigError::EmptyKey { line: i + 1 });
        }
        out.insert(key.trim().to_string(), value.trim().to_string());
    }
    Ok(out)
}
